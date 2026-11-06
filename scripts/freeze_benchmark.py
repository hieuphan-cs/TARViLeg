#!/usr/bin/env python3
"""Freeze a traceable fixed-pool silver release; never claim human gold."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import tempfile
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def write_jsonl(path, rows):
    path.write_text("".join(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n" for row in rows), encoding="utf-8")


def keyed(rows, key):
    result = {}
    for row in rows:
        identity = key(row)
        if identity in result:
            raise ValueError(f"Duplicate record: {identity}")
        result[identity] = row
    return result


def parse_iso(value):
    if not isinstance(value, str):
        return None
    try:
        parsed = date.fromisoformat(value)
        return parsed if parsed.isoformat() == value else None
    except ValueError:
        return None


def temporal_judgment(chunk, target_time):
    """Conservative interval labels; provision-level applicability is separate."""
    status = str(chunk.get("effect_status") or "").lower()
    flags = []
    if "một phần" in status:
        flags.append("partial_validity_not_adjudicated")
    if "ngưng" in status or "đình chỉ" in status:
        flags.append("suspension_not_adjudicated")
    if target_time.get("operator") != "at" or target_time.get("precision") != "day":
        return "unknown", flags + ["target_is_not_supported_point_time"]
    t = parse_iso(target_time.get("start"))
    start, end_raw = parse_iso(chunk.get("effect_date")), chunk.get("expire_date")
    end = parse_iso(end_raw)
    if not t or not start or (end_raw and not end):
        return "unknown", flags + ["missing_or_invalid_date"]
    if end and end <= start:
        return "unknown", flags + ["nonpositive_interval"]
    # Outside a fully specified bound is a fact about interval metadata only.
    if t < start:
        return "invalid", flags + ["before_effect_date"]
    if end and t >= end:
        return "invalid", flags + ["at_or_after_expire_date"]
    if flags:
        return "unknown", flags
    if end is None:
        if status != "còn hiệu lực":
            return "unknown", ["open_end_without_current_status"]
        flags.append("open_end_assumption_under_current_status")
    return "valid", flags


def freeze(pilot, reviews_dir, output):
    pilot, reviews_dir, output = (Path(p).resolve() for p in (pilot, reviews_dir, output))
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite release: {output}")
    pilot_manifest = json.loads((pilot / "manifest.json").read_text(encoding="utf-8"))
    for name, expected in pilot_manifest["prepared_artifacts_sha256"].items():
        if sha256(pilot / name) != expected:
            raise ValueError(f"Pilot artifact changed: {name}; re-version the pilot first")
    for name, info in pilot_manifest["inputs"].items():
        if sha256((pilot / info["path_from_manifest_directory"]).resolve()) != info["sha256_bytes"]:
            raise ValueError(f"Pilot source changed: {name}")
    inputs = {"pilot_manifest": pilot / "manifest.json",
        "query_time_review": reviews_dir / "query_time_ai_review.jsonl",
        "metadata_review": reviews_dir / "metadata_review.json",
        "protocol": ROOT / "docs/BENCHMARK_PROTOCOL_V1.md",
        "freezer": Path(__file__), "evaluator": ROOT / "scripts/evaluate_frozen_benchmark.py"}
    hashes = {name: sha256(path) for name, path in inputs.items()}
    queries = keyed(read_jsonl(pilot / "queries.jsonl"), lambda r: r["query_id"])
    reviews = keyed(read_jsonl(inputs["query_time_review"]), lambda r: r["query_id"])
    pools = keyed(read_jsonl(pilot / "candidate_pools.jsonl"), lambda r: r["query_id"])
    chunks = keyed(read_jsonl(pilot / "corpus_candidates.jsonl"), lambda r: r["chunk_id"])
    source_chunks = [dict(r) for r in chunks.values()]
    suggested = keyed(read_jsonl(pilot / "judgments_suggested.jsonl"),
                       lambda r: (r["query_id"], r["chunk_id"]))
    metadata_review = json.loads(inputs["metadata_review"].read_text(encoding="utf-8"))
    if set(queries) != set(reviews) or set(queries) != set(pools):
        raise ValueError("Query/review/pool identities differ")
    expected_pairs = {(qid, cid) for qid, pool in pools.items() for cid in pool["chunk_ids"]}
    if set(suggested) != expected_pairs:
        raise ValueError("Suggested judgments differ from pools")
    if any(not p["chunk_ids"] or len(p["chunk_ids"]) != len(set(p["chunk_ids"])) for p in pools.values()):
        raise ValueError("Empty pool or repeated pool ID")
    changes_applied = []
    for decision in metadata_review["changes"]:
        if decision["action"] != "correct_snapshot":
            continue
        if not decision.get("source_urls") or decision["field"] not in ("effect_date", "expire_date"):
            raise ValueError("Date correction must have a source and supported field")
        if parse_iso(decision["new_value"]) is None:
            raise ValueError("Invalid corrected date")
        matches = [c for c in chunks.values() if c["document_id"] == decision["document_id"]
                   and c["doc_identity"] == decision["doc_identity"]]
        if not matches:
            raise ValueError(f"Metadata correction does not match a document: {decision['doc_identity']}")
        for chunk in matches:
            if chunk.get(decision["field"]) != decision["old_value"]:
                raise ValueError(f"Old metadata differs: {chunk['chunk_id']}")
            chunk[decision["field"]] = decision["new_value"]
        changes_applied.append({"document_id": decision["document_id"], "field": decision["field"],
            "old_value": decision["old_value"], "new_value": decision["new_value"], "chunks_affected": len(matches)})

    judgments, released_queries, eligibility = [], [], []
    for qid, query in sorted(queries.items()):
        review = reviews[qid]
        quote = review["target_time"].get("evidence_quote")
        if not quote or quote not in query["text"] or review.get("human_verified") is not False:
            raise ValueError(f"Invalid AI query review/evidence: {qid}")
        point = review["point_time_supported"]
        if type(point) is not bool:
            raise ValueError("point_time_supported must be boolean")
        target = review["target_time"]
        if point and (target["operator"] != "at" or target["precision"] != "day"
                      or parse_iso(target["start"]) is None or target.get("end") is not None):
            raise ValueError(f"Unsupported point-time target: {qid}")
        query_judgments = []
        for cid in pools[qid]["chunk_ids"]:
            chunk, source = chunks[cid], suggested[qid, cid]
            label = source["source_auto_topical_label"]
            if type(label) is not int or label not in (0, 1, 2):
                raise ValueError(f"Invalid source grade: {qid}/{cid}")
            temporal, flags = temporal_judgment(chunk, target)
            judgment = {"query_id": qid, "chunk_id": cid, "topical_label": label,
                "temporal_label": temporal, "temporal_scope": "metadata_interval_compatibility_conservative",
                "applicability_status": "not_adjudicated", "reviewer_kind": "automated",
                "label_origin": "source_crossencoder_heuristic", "human_verified": False,
                "evidence": {"topical_reference": "source_suggested.jsonl", "topical_label_preserved": True,
                    "target_time": target, "document_id": chunk["document_id"],
                    "effect_date": chunk["effect_date"], "expire_date": chunk["expire_date"],
                    "effect_status": chunk["effect_status"], "interval_convention": "[start,end)", "flags": flags}}
            judgments.append(judgment)
            query_judgments.append(judgment)
        reasons = []
        if not point:
            reasons.append("unsupported_or_ambiguous_target_time")
        if any(r["temporal_label"] == "unknown" for r in query_judgments):
            reasons.append("unknown_temporal_judgment_in_pool")
        if not any(r["topical_label"] > 0 and r["temporal_label"] == "valid" for r in query_judgments):
            reasons.append("no_known_temporally_valid_positive")
        released_queries.append({**query, "split": "pilot_dev", "target_time": target,
            "temporal_eligible": point, "temporal_primary_eligible": not reasons,
            "time_review_origin": "ai_scope_review_with_explicit_benchmark_assumptions"})
        eligibility.append({"query_id": qid, "point_target_supported": point,
            "temporal_primary_eligible": not reasons, "exclusion_reasons": reasons,
            "temporal_counts": dict(Counter(r["temporal_label"] for r in query_judgments))})
    primary_qids = {r["query_id"] for r in eligibility if r["temporal_primary_eligible"]}
    counts = {"queries": len(queries), "judged_pairs": len(judgments), "pooled_chunks": len(chunks),
        "point_target_queries": sum(r["point_time_supported"] for r in reviews.values()),
        "temporal_primary_queries": len(primary_qids),
        "topical_label_counts": dict(Counter(r["topical_label"] for r in judgments)),
        "temporal_label_counts": dict(Counter(r["temporal_label"] for r in judgments)),
        "human_verified_judgments": 0, "applied_metadata_changes": changes_applied}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".freeze-", dir=output.parent) as temporary:
        staging = Path(temporary) / "release"
        staging.mkdir()
        write_jsonl(staging / "queries.jsonl", released_queries)
        write_jsonl(staging / "judgments.jsonl", judgments)
        write_jsonl(staging / "candidate_pools.jsonl", [pools[qid] for qid in sorted(pools)])
        write_jsonl(staging / "corpus.jsonl", [chunks[cid] for cid in sorted(chunks)])
        write_jsonl(staging / "source_corpus.jsonl", source_chunks)
        write_jsonl(staging / "source_suggested.jsonl", [suggested[key] for key in sorted(suggested)])
        write_jsonl(staging / "eligibility.jsonl", eligibility)
        shutil.copy2(inputs["query_time_review"], staging / "query_time_ai_review.jsonl")
        shutil.copy2(inputs["metadata_review"], staging / "metadata_review.json")
        shutil.copy2(inputs["protocol"], staging / "PROTOCOL.md")
        shutil.copy2(inputs["freezer"], staging / "freezer_source.txt")
        shutil.copy2(inputs["evaluator"], staging / "evaluator_source.txt")
        shutil.copy2(pilot / "pool_provenance.jsonl", staging / "pool_provenance.jsonl")
        write_json(staging / "statistics.json", counts)
        # Unknown/ineligible cases are omitted from the temporal export, never converted to zero.
        for name, included, temporal in (("qrels_topical.tsv", set(queries), False),
                                          ("qrels_temporal.tsv", primary_qids, True)):
            lines = ["query-id\tcorpus-id\tscore"]
            for r in judgments:
                if r["query_id"] in included:
                    grade = r["topical_label"] if not temporal or r["temporal_label"] == "valid" else 0
                    lines.append(f"{r['query_id']}\t{r['chunk_id']}\t{grade}")
            (staging / name).write_text("\n".join(lines) + "\n", encoding="utf-8")
        card = f"""# TARViLeg Pilot Silver v1

**Đã đóng phiên bản để chạy đánh giá trong pool cố định. Chất lượng nhãn: silver tự động, chưa có người/chuyên gia xác nhận.**

- {counts['queries']} câu, {counts['judged_pairs']} cặp, {counts['pooled_chunks']} đoạn duy nhất; 10 ứng viên/câu.
- Topical: đủ {counts['queries']} câu, nhãn 0/1/2 bảo toàn từ cross-encoder + heuristic nguồn.
- {counts['point_target_queries']} câu có target at một ngày theo giả định as-of ngày đăng.
- Temporal ranking chính: **{len(primary_qids)} câu** đáp ứng target/pool/gold đã định nghĩa. Các câu khác vẫn còn trong dữ liệu, lý do ở eligibility.jsonl. Không xem subset này là đủ để tuyên bố tổng quát hóa.
- Temporal valid/invalid/unknown: {dict(Counter(r['temporal_label'] for r in judgments))}.
- Split: pilot_dev cho mọi câu; không có held-out test hoặc Q2 trong version này.

Đọc PROTOCOL.md trước khi chạy. corpus.jsonl chỉ chứa ứng viên, không phải corpus đầy đủ 172.400 đoạn. Nhãn temporal đo tương thích metadata; quy định hiệu lực một phần chưa được thẩm định ở cấp đoạn giữ unknown. Không diễn giải kết quả là tư vấn áp dụng pháp luật.

## Sử dụng

```bash
python3 scripts/evaluate_frozen_benchmark.py --benchmark data/benchmark/tarvileg_pilot_silver_v1 --rankings path/to/rankings.jsonl --output path/to/scores.json
```

Rankings JSONL cần đủ một dòng/câu: query_id và ranking là danh sách chunk_id theo thứ tự. Tất cả ID phải nằm trong pool tương ứng. Có thể gửi ranking rỗng; không được bỏ dòng câu khó. Lệnh chạy từ TARViLeg, output phải là đường dẫn mới.

qrels_topical.tsv dùng đủ 300 cặp. qrels_temporal.tsv chỉ xuất các câu đủ điều kiện chính; unknown không bị đổi thành zero. Dùng evaluator kèm theo để giữ đúng denominators và exclusions.

## Truy vết và giới hạn

manifest.json hash mọi artifact và liên kết hash corpus/nguồn. source_corpus.jsonl giữ metadata trước hiệu chỉnh; metadata_review.json ghi bằng chứng sửa. Nhãn nội dung tự động chưa được thẩm định lại toàn bộ. Không có chỉ số đồng thuận người gán nhãn. Đã biết khác biệt giữa mô tả nguồn auto-promotion và script lịch sử. Không dùng bảng paper cũ làm số liệu của version này.

Freeze là khóa nội dung/phép đo, không biến nhãn silver thành gold. Khi có annotation người, xuất version mới kèm bằng chứng và người duyệt, không sửa version này tại chỗ.
"""
        (staging / "README.md").write_text(card, encoding="utf-8")
        if hashes != {name: sha256(path) for name, path in inputs.items()}:
            raise ValueError("Input changed during freeze")
        manifest = {"schema_version": "tarvileg.frozen-silver.v1", "status": "frozen_silver",
            "scope": "fixed_candidate_pool", "quality_tier": "automated_silver_not_human_gold",
            "release_date": "2026-11-04", "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "statistics": counts, "split_policy": "pilot_dev_only", "protocol": "PROTOCOL.md",
            "inputs": {name: {"path_from_manifest_directory": os.path.relpath(path, output), "sha256": hashes[name]}
                       for name, path in inputs.items()},
            "source_corpus_sha256": pilot_manifest["inputs"]["corpus"]["sha256_bytes"],
            "source_pilot_manifest": pilot_manifest,
            "artifacts_sha256": {p.name: sha256(p) for p in sorted(staging.iterdir()) if p.is_file()}}
        write_json(staging / "manifest.json", manifest)
        # mkdir reserves the final path without replacing any existing version.
        output.mkdir(exist_ok=False)
        try:
            for path in staging.iterdir():
                shutil.move(str(path), output / path.name)
        except Exception:
            shutil.rmtree(output)
            raise
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=Path, default=ROOT / "data/benchmark/pilot_v0_1")
    parser.add_argument("--reviews-dir", type=Path, default=ROOT / "data/benchmark/review_work")
    parser.add_argument("--output", type=Path, default=ROOT / "data/benchmark/tarvileg_pilot_silver_v1")
    args = parser.parse_args()
    print(json.dumps(freeze(args.pilot, args.reviews_dir, args.output), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
