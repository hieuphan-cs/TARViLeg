#!/usr/bin/env python3
"""Create a separate, traceable working pool; never overwrite a frozen release.

Refill is annotation-pool construction, not a scored retrieval experiment. It
does not inspect labels, source answers, or rankings of the proposed method.
"""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import unicodedata

from freeze_benchmark import temporal_judgment

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "data/benchmark"
EXPECTED_FINGERPRINT = "e1a7cb1e691ac4264dd039b08175df6055abf859cef156b0231d4d40581a1169"
STOP = set(("và của các có được trong để với cho về người khi theo này đó những như tại "
    "thì ở hoặc sau trước do từ nếu bởi lại ra một là tôi xin hỏi nào thế không "
    "sao gì bao nhiêu quy định trường hợp đối việc đã sẽ đang phải thực hiện cơ "
    "quan tổ chức đơn vị nội dung pháp luật điều khoản căn cứ nêu trên dưới vấn đề").split())
META = ("issue_date", "effect_date", "expire_date", "effect_status")


def clean(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(s or ""))).strip()


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read(path):
    return [json.loads(s) for s in Path(path).read_text().splitlines() if s.strip()]


def write(path, value, lines=False):
    text = ("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in value) if lines
            else json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    Path(path).write_text(text, encoding="utf-8")


def legal_key(c):
    # Equal body is insufficient: the entire legal hierarchy must also agree.
    return (clean(c["doc_identity"]).casefold(), clean(c["document_title"]).casefold(),
            tuple(clean(s).casefold() for s in c["hierarchy_path"]),
            c["node_type"], clean(c["text"]))


def equivalent(a, b):
    return legal_key(a) == legal_key(b) and all(a.get(k) == b.get(k) for k in META)


def match_expression(text):
    markers = ("tôi xin hỏi", "xin hỏi", "vậy,", "vậy ", "đề nghị cơ quan",
               "tôi xin đề xuất", "tôi đề nghị", "kiến nghị", "câu hỏi là")
    lower = text.lower()
    pos = max((lower.rfind(m) for m in markers), default=-1)
    focus = text[pos:] if pos >= 0 else text
    tokens = [w for w in re.findall(r"[^\W_]+", clean(focus).lower())
              if len(w) > 1 and w not in STOP]
    tokens = list(dict.fromkeys(tokens))[:40]
    if not tokens:
        raise ValueError("No query terms")
    return " OR ".join('"' + t + '"' for t in tokens)


def search_text(c):
    return clean(f"passage: {c['text']} Context: {' > '.join(c['hierarchy_path'])} "
                 f"Document: {c['document_title']} ({c['doc_identity']})")


def flatten(documents):
    rows, digest = [], hashlib.sha256()
    for d in documents:
        for c in d.get("chunks", []):
            text = clean(c.get("text") or c.get("content"))
            if not text:
                continue
            row = {k: clean(d.get(k)) or None for k in
                   ("document_id", "doc_identity", "document_title", *META)}
            row.update(chunk_id=clean(c.get("chunk_id")), text=text,
                       hierarchy_path=[clean(v) for v in c.get("hierarchy_path", []) if clean(v)],
                       node_type=c.get("node_type"), validity_granularity="document_inherited")
            if not row["chunk_id"]:
                raise ValueError("Missing corpus ID")
            rows.append(row)
            digest.update(row["chunk_id"].encode() + b"\0" + text.encode() + b"\n")
    if len({r["chunk_id"] for r in rows}) != len(rows):
        raise ValueError("Repeated corpus ID")
    return rows, digest.hexdigest()


def check_cache(meta, fingerprint, count):
    if meta.get("fingerprint") != fingerprint or meta.get("chunk_count") != count:
        raise ValueError("FTS cache fingerprint/count mismatch")


def take_distinct(pool, candidates, chunks, wanted):
    """Skip any same-body/identity/location, even with conflicting metadata."""
    seen = {legal_key(chunks[cid]) for cid in pool}
    added = []
    for c, info in candidates:
        key = legal_key(c)
        if c["chunk_id"] in pool or key in seen:
            continue
        pool.append(c["chunk_id"])
        chunks[c["chunk_id"]] = c
        seen.add(key)
        added.append((c, info))
        if len(pool) == wanted:
            break
    if len(pool) != wanted:
        raise ValueError("Not enough distinct refill candidates")
    return added


def repair(output, corpus_path, cache_path, work):
    output, corpus_path, cache_path, work = map(lambda p: Path(p).resolve(),
                                               (output, corpus_path, cache_path, work))
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite {output}")
    old = BENCH / "pair_review_v1"
    silver = BENCH / "tarvileg_pilot_silver_v1"
    time_dir = BENCH / "query_time_reviewed_v1"
    source_files = {str(p.resolve()): sha(p) for p in BENCH.rglob("*")
                    if p.is_file() and work not in p.resolve().parents}
    corpus_sha = sha(corpus_path)
    documents = json.loads(corpus_path.read_text())
    full, fp = flatten(documents)
    if fp != EXPECTED_FINGERPRINT:
        raise ValueError("Source corpus changed; repair policy needs re-versioning")
    cache_meta = json.loads(cache_path.with_suffix(".meta.json").read_text())
    check_cache(cache_meta, fp, len(full))
    db = sqlite3.connect(cache_path.as_uri() + "?mode=ro", uri=True)
    if db.execute("select count(*) from corpus").fetchone()[0] != len(full):
        raise ValueError("FTS row count differs")
    queries = read(time_dir / "queries_reviewed.jsonl")
    if len(queries) != 30 or any(not q.get("time_scope_user_confirmed") for q in queries):
        raise ValueError("Expected all 30 confirmed time scopes")
    chunks = {c["chunk_id"]: c for c in read(silver / "corpus.jsonl")}
    cases = read(old / "cases.jsonl")
    old_reviews = {r["case_id"]: r for r in read(old / "ai_topical_review.jsonl")}
    pools = {p["query_id"]: p["chunk_ids"] for p in read(silver / "candidate_pools.jsonl")}
    changes = []
    cantho_text = clean((work / "sources/cantho_25_2025.txt").read_text())
    if not all(s in cantho_text for s in ("01/7/2025", "56/2017/TT-BYT", "29/12/2017")):
        raise ValueError("Missing saved source evidence for 56/2017")
    sources = json.loads((work / "sources/source_manifest.json").read_text())["sources"]
    source_urls = {s["name"]: s["url"] for s in sources}
    for c in chunks.values():
        before = {k: c.get(k) for k in META}
        if c["doc_identity"] == "56/2017/TT-BYT":
            # Both inherited starts agree. Only issue date and repeal boundary
            # are corrected here; no claim of clause-level amendment history.
            c.update(issue_date="2017-12-29", expire_date="2025-07-01",
                     effect_status="Hết hiệu lực toàn bộ")
            changes.append({"chunk_id": c["chunk_id"], "before": before,
                "after": {k: c.get(k) for k in META},
                "action": "source_supported_metadata_correction",
                "source_url": source_urls["cantho_25_2025"],
                "source_scope": "official_So_Tu_phap_explanation_reproducing_repeal_list_not_original_signed_act",
                "reason": "56/2017 repealed from 01/07/2025; [start,end) ends on repeal day, not previous last-valid day",
                "human_verified": False})
        elif c["doc_identity"] == "50/2026/TT-BTC":
            c["effect_status"] = None
            c["metadata_flags"] = ["conflicting_source_status_quarantined"]
            changes.append({"chunk_id": c["chunk_id"], "before": before,
                "after": {k: c.get(k) for k in META}, "action": "quarantine_status",
                "source_url": source_urls["portal_50_2026"],
                "reason": "Portal confirms issue/start only; subsequent partial-validity history unresolved. Both original observations retained; do not select a status.",
                "human_verified": False})
    case_by_id = {c["case_id"]: c for c in cases}
    aliases = {}
    groups = []
    plan = json.loads((old / "deduplication_plan.json").read_text())["groups"]
    # Also merge the now-normalized 56/2017 pair. The 50/2026 conflict remains
    # distinct pending legal history review; unknown status is not equality proof.
    plan.append({"case_ids": ["P158", "P160"], "reason": "metadata_normalized_using_source"})
    for group in plan:
        members = [case_by_id[cid]["chunk_id"] for cid in group["case_ids"]]
        canonical = min(members)
        if any(not equivalent(chunks[canonical], chunks[cid]) for cid in members):
            raise ValueError(f"Unsafe alias group: {members}")
        for cid in members:
            if cid != canonical:
                aliases[cid] = canonical
        groups.append({"query_id": case_by_id[group["case_ids"][0]]["query_id"],
                       "old_case_ids": group["case_ids"], "canonical_chunk_id": canonical,
                       "alias_chunk_ids": [c for c in members if c != canonical],
                       "rule": "equal_legal_identity_title_full_hierarchy_node_body_and_corrected_metadata"})
    additions = read(work / "admission_source_additions.jsonl")
    annex = sqlite3.connect(":memory:")
    annex.execute("create virtual table corpus using fts5(search_text, tokenize='unicode61 remove_diacritics 0')")
    annex.executemany("insert into corpus(search_text) values(?)", [(search_text(c),) for c in additions])
    provenance, replacement_pairs = [], set()
    for q in queries:
        qid = q["query_id"]
        original = pools[qid]
        current = list(dict.fromkeys(aliases.get(cid, cid) for cid in original))
        if len(current) < 10:
            expression = match_expression(q["text"])
            # General document-expansion rule: an existing issuer-only document
            # with a newly sourced attached regulation uses that regulation for
            # refill. All its clauses participate, without relevance labels.
            identities = {chunks[cid]["doc_identity"] for cid in current}
            use_annex = "06/2026/TT-BGDĐT" in identities and not any(
                chunks[cid].get("legal_component") == "attached_regulation_not_issuer_articles"
                for cid in current)
            selected_db = annex if use_annex else db
            hits = selected_db.execute("select rowid,bm25(corpus),search_text from corpus "
                "where corpus match ? order by bm25(corpus),rowid limit 500", (expression,)).fetchall()
            candidates = []
            for rank, (rowid, score, indexed_text) in enumerate(hits, 1):
                c = deepcopy((additions if use_annex else full)[rowid - 1])
                if clean(indexed_text) != search_text(c):
                    raise ValueError(f"FTS mapping/text differs at row {rowid}")
                # Reuse already corrected snapshot metadata for an existing ID.
                if c["chunk_id"] in chunks:
                    c = chunks[c["chunk_id"]]
                c["chunk_id"] = aliases.get(c["chunk_id"], c["chunk_id"])
                if c["chunk_id"] in chunks:
                    c = chunks[c["chunk_id"]]
                candidates.append((c, {"rank": rank, "fts_rowid": rowid,
                    "bm25_score_higher_is_better": -score, "match_expression": expression,
                    "method": "attached_regulation_BM25_refill" if use_annex else "full_corpus_BM25_refill",
                    "query_only": True, "labels_or_answers_used_for_selection": False}))
            for c, info in take_distinct(current, candidates, chunks, 10):
                replacement_pairs.add((qid, c["chunk_id"]))
                provenance.append({"query_id": qid, "chunk_id": c["chunk_id"], **info})
        if len(current) != 10 or len(set(current)) != 10:
            raise ValueError("Pool size or unique ID error")
        pools[qid] = sorted(current)
    db.close()
    annex.close()
    prior = defaultdict(list)
    for c in cases:
        prior[(c["query_id"], aliases.get(c["chunk_id"], c["chunk_id"]))].append(c)
    new_cases, suggestions, human_template, lineage = [], [], [], []
    used_chunks = {cid for pool in pools.values() for cid in pool}
    for q in queries:
        qid = q["query_id"]
        for cid in pools[qid]:
            old_cases = prior.get((qid, cid), [])
            rec = {"case_id": f"R{len(new_cases)+1:03d}", "query_id": qid,
                "query_item": next(c["query_item"] for c in cases if c["query_id"] == qid),
                "chunk_id": cid, "query": q, "passage": chunks[cid],
                "original_case_ids": [c["case_id"] for c in old_cases],
                "new_replacement": (qid, cid) in replacement_pairs}
            new_cases.append(rec)
            lineage.append({k: rec[k] for k in ("case_id", "query_id", "chunk_id", "original_case_ids", "new_replacement")})
            label, quote, rationale = None, None, None
            if old_cases:
                reviews = [old_reviews[c["case_id"]] for c in old_cases]
                if len({r["topical_label_suggested"] for r in reviews}) != 1:
                    raise ValueError("Alias topical labels disagree; needs adjudication")
                label, quote, rationale = (reviews[0][k] for k in
                    ("topical_label_suggested", "evidence_quote", "rationale"))
            temporal, flags = temporal_judgment(chunks[cid], q["target_time"])
            suggestions.append({"case_id": rec["case_id"], "query_id": qid, "chunk_id": cid,
                "topical_label_suggested": label, "evidence_quote": quote, "rationale": rationale,
                "label_origin": "carried_forward_AI_review" if old_cases else "pending_AI_review_of_replacement",
                "original_case_ids": rec["original_case_ids"],
                "supplemental_context": [old_reviews[c["case_id"]]["supplemental_context"]
                    for c in old_cases if old_reviews[c["case_id"]].get("supplemental_context")],
                "temporal_label_suggested": temporal, "temporal_flags": flags,
                "review_status": "ai_proposed_pending_human", "human_verified": False,
                "applicability_status": "not_adjudicated"})
            human_template.append({"case_id": rec["case_id"], "query_id": qid, "chunk_id": cid,
                "topical_label": None, "temporal_label": None, "reviewer": None,
                "decision_status": "pending", "human_verified": False})
    # Do not create output until all dependent validation and selection succeed.
    if sha(corpus_path) != corpus_sha or any(sha(p) != h for p, h in source_files.items()):
        raise ValueError("A source changed during repair")
    output.mkdir(parents=True)
    (output / "repair_benchmark_pool_source.txt").write_bytes(Path(__file__).read_bytes())
    (output / "extract_admission_regulation_source.txt").write_bytes(
        (ROOT / "scripts/extract_admission_regulation.py").read_bytes())
    write(output / "queries.jsonl", queries, True)
    write(output / "corpus.jsonl", [chunks[cid] for cid in sorted(used_chunks)], True)
    write(output / "candidate_pools.jsonl", [{"query_id": q["query_id"], "chunk_ids": pools[q["query_id"]],
        "scope": "working_fixed_pool_pilot_dev"} for q in queries], True)
    for name, rows in (("cases.jsonl", new_cases), ("suggestions.jsonl", suggestions),
                       ("human_review_template.jsonl", human_template), ("lineage.jsonl", lineage),
                       ("refill_provenance.jsonl", provenance), ("alias_groups.jsonl", groups),
                       ("metadata_changes.jsonl", changes)):
        write(output / name, rows, True)
    write(output / "replacement_cases.jsonl", [c for c in new_cases if c["new_replacement"]], True)
    write(output / "source_preservation.json", {"prior_benchmark_files_sha256": source_files,
        "full_corpus_path": str(corpus_path), "full_corpus_sha256": corpus_sha,
        "source_corpus_fingerprint": fp, "source_chunk_count": len(full),
        "cache_path": str(cache_path), "cache_meta": cache_meta})
    write(output / "build_inputs.json", {"repair_script_sha256": sha(__file__),
        "extractor_sha256": sha(ROOT / "scripts/extract_admission_regulation.py"),
        "addition_file_sha256": sha(work / "admission_source_additions.jsonl"),
        "evidence_files_sha256": {str(p.relative_to(work)): sha(p)
            for p in (work / "sources").iterdir() if p.is_file()},
        "external_model_api_calls": 0, "ranking_experiments": 0,
        "selection_policy": "Remove verified aliases; refill to ten. Issuer-only documents with newly sourced regulation use BM25 over all its clauses; other holes use original full-corpus BM25. Query-only last request marker, first 40 distinct non-stopword tokens, OR, ascending bm25/rowid, top500; skip repeated legal key. No answer, labels, temporal filter or proposed-model scores in refill.",
        "unresolved": ["50/2026/TT-BTC source status conflict retained as two observations, both unknown",
            "AI labels pending human/expert adjudication", "repaired pool is not historical experiment pool",
            "new admission source has inherited start, subsequent validity history unknown"]})
    return {"queries": len(queries), "pairs": len(new_cases), "chunks": len(used_chunks),
            "alias_pool_groups": len(groups), "unique_alias_ids": len(aliases),
            "replacement_pairs": len(replacement_pairs), "metadata_changed_chunks": len(changes)}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, default=BENCH / "pool_repaired_v1")
    p.add_argument("--corpus", type=Path, default=ROOT.parent / "CitationChunks.json")
    p.add_argument("--cache", type=Path, default=ROOT.parent / ".codex_tmp/huy250_full_corpus/citation_chunks_fts.sqlite")
    p.add_argument("--work", type=Path, default=BENCH / "repair_work_v1")
    a = p.parse_args()
    print(json.dumps(repair(a.output, a.corpus, a.cache, a.work)))
