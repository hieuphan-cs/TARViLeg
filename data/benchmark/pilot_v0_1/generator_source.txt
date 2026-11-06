#!/usr/bin/env python3
"""Prepare a reviewable pilot from local artifacts; no retrieval/API calls.

Automatic labels remain suggestions. This script never exports final qrels.
Uses only the Python standard library and refuses to replace an existing output.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REVIEW_SEED = "20261104"


def clean(value):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(value or ""))).strip()


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def unique_map(rows, key, name):
    result = {}
    for row in rows:
        identity = key(row)
        if identity in result:
            raise ValueError(f"Duplicate identity in {name}: {identity}")
        result[identity] = row
    return result


def parse_iso(value):
    value = clean(value)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def interval_check(target, start, end, status=""):
    """Diagnostic only: [start,end), open end explicit, unknown != valid."""
    t, s, e = parse_iso(target), parse_iso(start), parse_iso(end)
    flags = []
    if "một phần" in clean(status).lower():
        flags.append("partial_validity_requires_provision_review")
    if "ngưng" in clean(status).lower():
        flags.append("suspension_requires_review")
    if t is None:
        return {"status": "unknown", "flags": flags + ["missing_or_invalid_target"]}
    if s is None:
        return {"status": "unknown", "flags": flags + ["missing_or_invalid_start"]}
    if clean(end) and e is None:
        return {"status": "unknown", "flags": flags + ["invalid_end"]}
    if e is not None and e <= s:
        return {"status": "invalid_metadata", "flags": flags + ["nonpositive_interval"]}
    if e is None:
        flags.append("open_end_assumption_unverified")
        if "hết hiệu lực toàn bộ" in clean(status).lower():
            return {"status": "unknown", "flags": flags + ["expired_status_without_end"]}
    if t < s:
        result = "not_yet_effective"
    elif e is not None and t >= e:
        result = "expired"
    else:
        result = "compatible_under_metadata"
    return {"status": result, "flags": flags}


def temporal_mentions(text):
    # Lexical cues only: a year in a law number is not necessarily an event date.
    pattern = r"(?<!\d)(?:\d{1,2}/\d{1,2}/(?:19|20)\d{2}|(?:tháng\s+)?\d{1,2}/(?:19|20)\d{2}|(?:19|20)\d{2})(?!\d)"
    return [{"text": m.group(), "start": m.start(), "end": m.end(),
             "context": text[max(0, m.start() - 45):min(len(text), m.end() + 65)]}
            for m in re.finditer(pattern, text, re.IGNORECASE)]


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")


def review_order(row):
    return hashlib.sha256(f"{REVIEW_SEED}:{row['query_id']}:{row.get('chunk_id', '')}".encode()).hexdigest()


def priority_groups(suggested):
    positives = [r for r in suggested if r["source_auto_topical_label"] > 0]
    provision_flags = {"partial_validity_requires_provision_review", "suspension_requires_review"}
    return {
        "positive_interval": [r for r in positives
                              if r["diagnostic_interval_check"]["status"] != "compatible_under_metadata"],
        "positive_provision": [r for r in positives
                               if provision_flags.intersection(r["diagnostic_interval_check"]["flags"])],
        "positive_any_warning": [r for r in positives if r["diagnostic_interval_check"]["flags"]
                                 or r["diagnostic_interval_check"]["status"] != "compatible_under_metadata"],
        "invalid_intervals": [r for r in suggested
                              if r["diagnostic_interval_check"]["status"] == "invalid_metadata"],
    }


def render_blind_review(queries, pair_reviews, records):
    """Render raw evidence only; never accept suggestions, ranks or source answers."""
    lines = ["# Phiếu đọc cho lượt chấm độc lập", "",
        "Bản này chỉ trình bày câu hỏi, ngày đăng và nội dung/metadata gốc của ứng viên.",
        "Ngày đăng chưa phải thời điểm đích đã duyệt. Các trường metadata chưa được xác nhận.",
        "Ghi quyết định vào review_queries.jsonl và review_pairs.jsonl, không ghi trực tiếp vào bản đọc này.",
        "Nếu đã xem nhãn máy, ghi nhận lượt chấm có hỗ trợ máy; không gọi là chấm mù.", ""]
    by_query = defaultdict(list)
    for row in pair_reviews:
        by_query[row["query_id"]].append(row)
    for query in sorted(queries, key=review_order):
        qid = query["query_id"]
        lines += [f"## Câu {qid}", "", query["text"], "",
                  f"Ngày đăng nguồn: `{query['source_published_at']}`.",
                  "Thời điểm đích: chờ xác định từ nhu cầu hỏi.", ""]
        for index, row in enumerate(sorted(by_query[qid], key=review_order), 1):
            chunk = records[row["chunk_id"]]
            lines += [f"### Ứng viên {index}", "", f"ID: `{chunk['chunk_id']}`", "",
                      str(chunk.get("document_title") or ""), "",
                      " > ".join(chunk.get("hierarchy_path") or []), "",
                      str(chunk["text"]), "",
                      f"Metadata nguồn: bắt đầu `{chunk.get('effect_date')}`; kết thúc `{chunk.get('expire_date')}`; trạng thái `{chunk.get('effect_status')}`.",
                      "Quyết định nội dung và thời gian: chưa chấm.", ""]
    return "\n".join(lines)


def prepare(corpus_path, source_dir, output):
    corpus_path, source_dir, output = [p.resolve() for p in (corpus_path, source_dir, output)]
    if output.exists():
        raise FileExistsError(f"Output already exists; choose a new version: {output}")
    generator_bytes = Path(__file__).read_bytes()
    inputs = {"corpus": corpus_path, **{name: source_dir / name for name in (
        "queries_30.jsonl", "selected_topics.json", "qrels_test.tsv",
        "annotation_300_labeled.csv", "pool_provenance.json", "manifest.json")}}
    hashes = {name: sha256(path) for name, path in inputs.items()}
    source_manifest = json.loads(inputs["manifest.json"].read_text(encoding="utf-8"))
    query_rows = read_jsonl(inputs["queries_30.jsonl"])
    queries = unique_map(query_rows, lambda x: str(x["_id"]), "queries")
    topics = unique_map(json.loads(inputs["selected_topics.json"].read_text(encoding="utf-8")),
                        lambda x: str(x["query_id"]), "topics")
    with inputs["annotation_300_labeled.csv"].open(encoding="utf-8-sig", newline="") as stream:
        annotation = unique_map(csv.DictReader(stream), lambda x: (x["query_id"], x["chunk_id"]), "annotation")
    with inputs["qrels_test.tsv"].open(encoding="utf-8-sig", newline="") as stream:
        qrels = unique_map(csv.DictReader(stream, delimiter="\t"),
                           lambda x: (x["query-id"], x["corpus-id"]), "qrels")
    provenance = unique_map(json.loads(inputs["pool_provenance.json"].read_text(encoding="utf-8")),
                           lambda x: (str(x["query_id"]), x["chunk_id"]), "provenance")
    if set(qrels) != set(annotation) or set(qrels) != set(provenance):
        raise ValueError("Pair identities differ between qrels, annotation and provenance")
    if set(queries) != set(topics) or set(queries) != {q for q, _ in qrels}:
        raise ValueError("Query identities differ between source files")
    needed = {cid for _, cid in qrels}
    corpus = json.loads(corpus_path.read_text(encoding="utf-8"))
    records, all_ids, digest = {}, set(), hashlib.sha256()
    corpus_stats = Counter(documents=len(corpus))
    for doc in corpus:
        corpus_stats["documents_missing_effect_date"] += not clean(doc.get("effect_date"))
        corpus_stats["documents_empty_expire_date"] += not clean(doc.get("expire_date"))
        for chunk in doc.get("chunks", []):
            cid, text = clean(chunk.get("chunk_id")), clean(chunk.get("text") or chunk.get("content"))
            if not text:
                corpus_stats["empty_text_skipped"] += 1
                continue
            if not cid or cid in all_ids:
                raise ValueError(f"Empty or duplicate corpus ID: {cid}")
            all_ids.add(cid)
            digest.update(cid.encode() + b"\0")
            digest.update(text.encode() + b"\n")
            if cid in needed:
                records[cid] = {"chunk_id": cid, "text": chunk.get("text") or chunk.get("content"),
                    "document_id": doc.get("document_id"), "doc_identity": doc.get("doc_identity"),
                    "document_title": doc.get("document_title"), "hierarchy_path": chunk.get("hierarchy_path"),
                    "node_type": chunk.get("node_type"), "issue_date": doc.get("issue_date"),
                    "effect_date": doc.get("effect_date"), "expire_date": doc.get("expire_date"),
                    "effect_status": doc.get("effect_status"), "validity_granularity": "document_inherited"}
    corpus_stats["nonempty_chunks"] = len(all_ids)
    if set(records) != needed:
        raise ValueError(f"Missing corpus IDs: {sorted(needed - set(records))}")
    if digest.hexdigest() != source_manifest.get("corpus_fingerprint_sha256"):
        raise ValueError("Corpus ID/text fingerprint differs from source manifest")
    if len(all_ids) != source_manifest.get("candidate_chunk_count"):
        raise ValueError("Corpus count differs from source manifest")

    suggested, pair_reviews, issues, grouped = [], [], [], defaultdict(list)
    for (qid, cid), qrel in sorted(qrels.items()):
        row, chunk = annotation[qid, cid], records[cid]
        label = int(qrel["score"])
        if label not in (0, 1, 2) or label != int(row["label_0_1_2"]):
            raise ValueError(f"Invalid or inconsistent label: {qid}/{cid}")
        if clean(row["chunk_text"]) != clean(chunk["text"]):
            raise ValueError(f"Corpus/annotation text mismatch: {qid}/{cid}")
        if clean(row["question"]) != clean(queries[qid]["text"]):
            raise ValueError(f"Question text mismatch: {qid}")
        for field in ("effect_date", "expire_date", "effect_status", "doc_identity"):
            if clean(row[field]) != clean(chunk[field]):
                raise ValueError(f"Metadata mismatch: {qid}/{cid}/{field}")
        if clean(provenance[qid, cid].get("document_id")) != clean(chunk["document_id"]):
            raise ValueError(f"Provenance document mismatch: {qid}/{cid}")
        source_time = queries[qid]["metadata"].get("target_date")
        if clean(row["target_time"]) != clean(source_time):
            raise ValueError(f"Source target mismatch: {qid}/{cid}")
        check = interval_check(source_time, chunk["effect_date"], chunk["expire_date"], chunk["effect_status"])
        suggested.append({"query_id": qid, "chunk_id": cid, "source_auto_topical_label": label,
            "source_temporal_suggestion": row["temporal_auto_suggestion"],
            "source_target_date": source_time, "diagnostic_interval_check": check,
            "label_origin": "automated_unverified", "gold_approved": False})
        pair_reviews.append({"query_id": qid, "chunk_id": cid, "topical_label": None,
            "temporal_label": None, "review_status": "pending", "reviewer": None,
            "evidence": [], "notes": None})
        grouped[qid].append(cid)
        if label > 0 and check["status"] != "compatible_under_metadata":
            issues.append({"type": "positive_label_temporal_review", "query_id": qid,
                "chunk_id": cid, "source_auto_label": label, "interval_check": check})
        if check["flags"]:
            issues.append({"type": "metadata_assumption_review", "query_id": qid,
                "chunk_id": cid, "flags": check["flags"]})

    exported_queries, query_reviews, answers = [], [], []
    for qid, query in sorted(queries.items()):
        topic = topics[qid]
        if clean(query["text"]) != clean(topic["question"]):
            raise ValueError(f"Topic/query mismatch: {qid}")
        source_time = query["metadata"].get("target_date")
        publication_day = clean(topic["published_at"])[:10]
        target_origin = ("publication_date_proxy_unreviewed"
                         if parse_iso(publication_day) and source_time == publication_day
                         else "source_provided_unreviewed")
        mentions = temporal_mentions(query["text"])
        exported_queries.append({"query_id": qid, "group_id": f"source_qa:{topic['qa_id']}",
            "text": query["text"], "variant": "original", "category": topic["category"],
            "source_url": topic["url"], "source_qa_index": topic["source_qa_index"],
            "source_published_at": topic["published_at"], "source_target_date": source_time,
            "source_target_origin": target_origin, "split": "pilot_review_only"})
        query_reviews.append({"query_id": qid, "review_status": "pending", "reviewer": None,
            "target_time": {"operator": None, "start": None, "end": None, "precision": None,
                            "source": None, "evidence_quote": None},
            "scope_decision": None, "notes": None})
        answers.append({"query_id": qid, "source_answer": topic["answer"],
            "source_url": topic["url"], "cited_identities": topic["cited_identities"],
            "usage": "annotation_reference_only_not_retriever_input"})
        issues.append({"type": "target_time_unreviewed", "query_id": qid,
            "source_target_date": source_time, "lexical_time_mentions": mentions,
            "note": "Cues may be law-number years or background events; do not auto-select a target."})

    if len(qrels) != source_manifest.get("pair_count") or len(queries) != source_manifest.get("topic_count"):
        raise ValueError("Query/pair counts differ from source manifest")
    expected_pool_size = source_manifest.get("pairs_per_topic")
    if not isinstance(expected_pool_size, int) or expected_pool_size < 1:
        raise ValueError("Source manifest must specify a positive integer pairs_per_topic")
    if any(len(cids) != expected_pool_size for cids in grouped.values()):
        raise ValueError("Per-query pool sizes differ from source manifest")
    # Preserve source observations if another process edits inputs while preparing.
    if hashes != {name: sha256(path) for name, path in inputs.items()}:
        raise ValueError("An input changed during preparation; rerun against a stable source")
    if generator_bytes != Path(__file__).read_bytes():
        raise ValueError("Generator changed during preparation")

    pair_reviews.sort(key=review_order)
    positive_issues = [x for x in issues if x["type"] == "positive_label_temporal_review"]
    priorities = priority_groups(suggested)
    summary = {"queries": len(queries), "judged_pairs_suggested": len(qrels), "candidate_snapshot_chunks": len(records),
        "candidates_per_query": dict(Counter(len(v) for v in grouped.values())),
        "auto_label_distribution": dict(Counter(x["source_auto_topical_label"] for x in suggested)),
        "source_temporal_suggestion_counts": dict(Counter(x["source_temporal_suggestion"] for x in suggested)),
        "diagnostic_interval_counts": dict(Counter(x["diagnostic_interval_check"]["status"] for x in suggested)),
        "positive_pairs_with_interval_issues": len(priorities["positive_interval"]),
        "positive_pairs_with_provision_flags": len(priorities["positive_provision"]),
        "positive_pairs_with_any_temporal_warning": len(priorities["positive_any_warning"]),
        "pairs_with_invalid_intervals": len(priorities["invalid_intervals"]),
        "positive_review_by_status": dict(Counter(x["interval_check"]["status"] for x in positive_issues)),
        "human_approved_queries": 0, "human_approved_pairs": 0, "ready_for_final_evaluation": False}
    output.mkdir(parents=True, exist_ok=False)
    write_jsonl(output / "queries.jsonl", exported_queries)
    write_jsonl(output / "corpus_candidates.jsonl", [records[cid] for cid in sorted(records)])
    write_jsonl(output / "candidate_pools.jsonl", [{"query_id": qid, "chunk_ids": sorted(cids),
        "scope": "fixed_pool_diagnostic_only"} for qid, cids in sorted(grouped.items())])
    write_jsonl(output / "judgments_suggested.jsonl", suggested)
    write_jsonl(output / "review_queries.jsonl", query_reviews)
    write_jsonl(output / "review_pairs.jsonl", pair_reviews)
    write_jsonl(output / "source_answers.jsonl", answers)
    write_jsonl(output / "pool_provenance.jsonl", [provenance[k] for k in sorted(provenance)])
    write_jsonl(output / "audit_issues.jsonl", issues)
    write_json(output / "audit_summary.json", summary)
    (output / "generator_source.txt").write_bytes(generator_bytes)
    (output / "REVIEW_BLIND.md").write_text(render_blind_review(exported_queries, pair_reviews, records), encoding="utf-8")
    manifest = {"schema_version": "tarvileg.pilot-review.v0.2", "status": "draft_needs_adjudication",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "generator_sha256": hashlib.sha256(generator_bytes).hexdigest(), "generator_snapshot": "generator_source.txt",
        "review_order_seed": REVIEW_SEED,
        "inputs": {name: {"path_from_manifest_directory": os.path.relpath(path, output),
                          "sha256_bytes": hashes[name]} for name, path in inputs.items()},
        "corpus": {**dict(corpus_stats), "id_text_fingerprint_sha256": digest.hexdigest(),
            "metadata_integrity": "covered_by_full_file_sha256_bytes", "snapshot_scope": "pooled_candidates_only",
            "candidate_snapshot_count": len(records)},
        "diagnostic_interval_convention": "[effect_date,expire_date); blank end is an unverified open-end assumption",
        "known_provenance_issue": "Source manifest mentions auto-promotion; current source script differs. Historical generation not fully reconstructed.",
        "split_policy": "pilot_review_only; do not use as held-out test after tuning or manual inspection",
        "summary": summary}

    review_lines = ["# Phân tích lỗi và điều phối kiểm định pilot TARViLeg", "",
        "Đây là kết quả kiểm tra dữ liệu tự động, chưa phải gold hay kết luận áp dụng pháp luật.", "",
        "**Có nhãn máy: không đưa file này cho người chấm trước lượt chấm độc lập. Dùng REVIEW_BLIND.md cho lượt đó.**", "",
        "Quyết định chính thức ghi vào `review_queries.jsonl` và `review_pairs.jsonl`; file MD này chỉ để đọc.", "",
        "## Ưu tiên: nhãn liên quan nhưng cần kiểm tra thời gian", "",
        "Ngày dưới đây vẫn là ngày từ nguồn, chưa được thẩm định là thời điểm đích.", "",
        "| Query | Chunk | Nhãn máy | Chẩn đoán khoảng ngày |", "|---|---|---:|---|"]
    for issue in positive_issues:
        review_lines.append(f"| {issue['query_id']} | `{issue['chunk_id']}` | {issue['source_auto_label']} | {issue['interval_check']['status']} |")
    review_lines += ["", "## Nhãn liên quan cần kiểm tra ở cấp quy định", "",
        "Nhóm này có cờ hiệu lực một phần/đình chỉ; tương thích khoảng ngày cấp văn bản chưa xác nhận hiệu lực của đoạn.", "",
        "| Query | Chunk | Nhãn máy | Cờ cần xem |", "|---|---|---:|---|"]
    for row in priorities["positive_provision"]:
        flags = ", ".join(row["diagnostic_interval_check"]["flags"])
        review_lines.append(f"| {row['query_id']} | `{row['chunk_id']}` | {row['source_auto_topical_label']} | {flags} |")
    review_lines += ["", "## Khoảng metadata không dương, gồm cả nhãn 0", "",
        "| Query | Chunk | Bắt đầu | Kết thúc |", "|---|---|---|---|"]
    for row in priorities["invalid_intervals"]:
        chunk = records[row["chunk_id"]]
        review_lines.append(f"| {row['query_id']} | `{row['chunk_id']}` | {chunk['effect_date']} | {chunk['expire_date']} |")
    review_lines += ["", f"Tổng số cặp nhãn liên quan có ít nhất một cảnh báo hoặc giả định thời gian: {len(priorities['positive_any_warning'])}. Các nhóm có thể chồng lấp; không cộng số nhóm thành tổng.",
                     "Mọi câu và cặp đều chờ kiểm định; các bảng trên chỉ giúp điều phối ưu tiên.", ""]
    review_lines += ["", "## Toàn bộ câu hỏi cần xác định thời điểm", ""]
    for q in exported_queries:
        qid = q["query_id"]
        review_lines += [f"### Câu {qid}", "", q["text"], "",
            f"- Ngày đăng: `{q['source_published_at']}`.",
            f"- Ngày đích trong nguồn: `{q['source_target_date']}`; trạng thái: chưa thẩm định.",
            "- Cần ghi: sự kiện được hỏi, mốc/khoảng thời gian, câu làm bằng chứng, quyết định giữ/tách/loại có lý do.", ""]
        for mention in temporal_mentions(q["text"]):
            review_lines.append(f"  - Chuỗi thời gian `{mention['text']}`: {mention['context']}")
        review_lines.append("")
    (output / "REVIEW_QUEUE.md").write_text("\n".join(review_lines), encoding="utf-8")
    readme = f"""# Pilot benchmark TARViLeg — bản chuẩn bị kiểm định

Trạng thái: **draft_needs_adjudication**. Có {len(queries)} câu, {len(qrels)} cặp và {len(records)} đoạn duy nhất trong snapshot ứng viên. Corpus đầy đủ được tham chiếu bằng đường dẫn và SHA-256 trong `manifest.json`, không được thay bằng snapshot này khi chạy full-corpus retrieval.

Đã kiểm tra: ID, cặp không trùng, text, metadata giữa annotation/corpus, nhãn giữa TSV/CSV, fingerprint corpus và tính ổn định file nguồn trong lần chuẩn bị.

Chưa kiểm định nhãn/ngày đích bằng người; chưa chạy phương pháp truy hồi, chưa tạo qrels chính thức hoặc số liệu paper.

| File | Mục đích |
|---|---|
| `queries.jsonl` | Câu gốc và nguồn; ngày đang có là proxy chưa thẩm định |
| `corpus_candidates.jsonl` | Nội dung của các đoạn trong pool, giữ metadata gốc |
| `candidate_pools.jsonl` | {expected_pool_size} ứng viên/câu của pilot; không phải corpus đầy đủ |
| `judgments_suggested.jsonl` | Nhãn tự động và phép kiểm tra khoảng ngày, không phải gold |
| `review_queries.jsonl` | Chỗ ghi quyết định thời gian; hiện toàn bộ pending |
| `review_pairs.jsonl` | Chỗ ghi nhãn đã thẩm định; hiện toàn bộ pending; thứ tự xáo cố định |
| `source_answers.jsonl` | Câu trả lời nguồn để tham khảo gán nhãn; không cấp cho retriever |
| `pool_provenance.jsonl` | Nguồn tạo pool lịch sử; không cho người chấm xem trước lượt chấm độc lập |
| `audit_issues.jsonl`, `audit_summary.json` | Chi tiết và thống kê kiểm tra |
| `REVIEW_BLIND.md` | Câu hỏi và đầy đủ đoạn ứng viên cho lượt đọc độc lập, không hiển thị nhãn máy/điểm/hạng/câu trả lời nguồn |
| `REVIEW_QUEUE.md` | Phân tích lỗi có nhãn máy, dành cho điều phối hoặc sau lượt chấm độc lập |
| `generator_source.txt` | Bản script đã dùng để tạo gói, khớp generator_sha256 |

Có {len(positive_issues)} cặp nhãn liên quan với vấn đề khoảng ngày; {len(priorities['positive_provision'])} cặp nhãn liên quan có cờ hiệu lực một phần/đình chỉ; {len(priorities['invalid_intervals'])} cặp có khoảng metadata không dương. Có {len(priorities['positive_any_warning'])} cặp nhãn liên quan với ít nhất một cảnh báo/giả định thời gian. Các nhóm có thể chồng lấp; toàn bộ câu/cặp vẫn cần kiểm định. Giữ riêng topical label (0/1/2) và temporal label (valid/invalid/unknown); không đổi nhãn nội dung thành 0 chỉ vì hết hiệu lực.

Người chấm bắt đầu ở REVIEW_BLIND.md. File này chỉ loại gợi ý tự động khỏi bản đọc, không bảo đảm một người đã xem gợi ý trước đó còn chấm mù. Ghi đúng mức hỗ trợ trong quy trình annotation.

File quyết định JSONL là nơi lưu quyết định; đánh dấu trong MD không tự cập nhật chúng. Chỉ đặt `review_status=approved` khi đã có reviewer, bằng chứng và giá trị nhãn/thời gian hợp lệ. Chưa có exporter hoặc evaluator cho quyết định cuối cùng trong bản chuẩn bị này.
"""
    (output / "README.md").write_text(readme, encoding="utf-8")
    manifest["prepared_artifacts_sha256"] = {p.name: sha256(p) for p in sorted(output.iterdir()) if p.is_file()}
    manifest["review_edit_policy"] = "Hashes describe preparation state. Keep review revisions separately and re-manifest at release."
    write_json(output / "manifest.json", manifest)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=ROOT.parent / "CitationChunks.json")
    parser.add_argument("--source-dir", type=Path, default=ROOT.parent / "outputs/qrels_300_20260917")
    parser.add_argument("--output", type=Path, default=ROOT / "data/benchmark/pilot_v0_1")
    args = parser.parse_args()
    summary = prepare(args.corpus, args.source_dir, args.output)
    print(json.dumps({"output": str(args.output.resolve()), **summary}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
