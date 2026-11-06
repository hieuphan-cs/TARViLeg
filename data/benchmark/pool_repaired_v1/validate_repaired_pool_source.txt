#!/usr/bin/env python3
"""Validate the working version and attach authored AI replacement suggestions.

Does not create human decisions, final qrels, or a benchmark results table.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

from repair_benchmark_pool import BENCH, ROOT, legal_key, read, sha, write
from freeze_benchmark import temporal_judgment


def require(ok, message):
    if not ok:
        raise ValueError(message)


def validate(folder, work):
    folder, work = Path(folder).resolve(), Path(work).resolve()
    preservation = json.loads((folder / "source_preservation.json").read_text())
    require(all(sha(p) == h for p, h in preservation["prior_benchmark_files_sha256"].items()),
            "A previous benchmark file changed")
    require(sha(preservation["full_corpus_path"]) == preservation["full_corpus_sha256"],
            "Full corpus bytes changed")
    inputs = json.loads((folder / "build_inputs.json").read_text())
    require(sha(folder / "repair_benchmark_pool_source.txt") == inputs["repair_script_sha256"],
            "Builder source snapshot differs")
    require(sha(folder / "extract_admission_regulation_source.txt") == inputs["extractor_sha256"],
            "Extractor source snapshot differs")
    require(sha(work / "admission_source_additions.jsonl") == inputs["addition_file_sha256"],
            "Supplemental source changed")
    require(all(sha(work / p) == h for p, h in inputs["evidence_files_sha256"].items()),
            "Downloaded source evidence changed")
    queries = read(folder / "queries.jsonl")
    require(queries == read(BENCH / "query_time_reviewed_v1/queries_reviewed.jsonl"),
            "User-confirmed query scopes were changed")
    chunks = {c["chunk_id"]: c for c in read(folder / "corpus.jsonl")}
    pools = read(folder / "candidate_pools.jsonl")
    cases = read(folder / "cases.jsonl")
    suggestions = read(folder / "suggestions.jsonl")
    human = read(folder / "human_review_template.jsonl")
    replacements = read(folder / "replacement_cases.jsonl")
    reviews = read(work / "replacement_ai_reviews.jsonl")
    require(len(queries) == len(pools) == 30 and len(cases) == len(human) == 300,
            "Wrong package dimensions")
    q_by_id = {q["query_id"]: q for q in queries}
    require(len(q_by_id) == 30 and {p["query_id"] for p in pools} == set(q_by_id), "Query mismatch")
    expected = {(p["query_id"], cid) for p in pools for cid in p["chunk_ids"]}
    require(len(expected) == 300 and all(len(p["chunk_ids"]) == len(set(p["chunk_ids"])) == 10 for p in pools),
            "Pool must have ten unique IDs per query")
    require(set(chunks) == {cid for _, cid in expected}, "Corpus/pool references differ")
    require({(c["query_id"], c["chunk_id"]) for c in cases} == expected, "Case/pool references differ")
    require(len({c["case_id"] for c in cases}) == 300, "Repeated case ID")
    require({(s["query_id"], s["chunk_id"]) for s in suggestions} == expected and len(suggestions) == 300,
            "Suggestions differ from pool")
    for c in cases:
        require(c["query"] == q_by_id[c["query_id"]] and c["passage"] == chunks[c["chunk_id"]],
                "Case contains stale query or passage")
        require(bool(c["original_case_ids"]) != c["new_replacement"], "Case origin flag differs")
    require(replacements == [c for c in cases if c["new_replacement"]], "Replacement cases are stale")
    old_ids = [oid for c in cases for oid in c["original_case_ids"]]
    require(len(old_ids) == len(set(old_ids)) == 300, "Old cases lost or double mapped")
    require(set(old_ids) == {c["case_id"] for c in read(BENCH / "pair_review_v1/cases.jsonl")},
            "Old case lineage incomplete")
    require(all(h["decision_status"] == "pending" and h["topical_label"] is None
                and h["temporal_label"] is None and h["reviewer"] is None
                and h["human_verified"] is False for h in human), "Human labels must remain pending")
    require(len(reviews) == len(replacements) == 13
            and {r["case_id"] for r in reviews} == {c["case_id"] for c in replacements},
            "Missing or extra replacement review")
    by_case = {c["case_id"]: c for c in cases}
    by_review = {r["case_id"]: r for r in reviews}
    previous_reviews = {r["case_id"]: r for r in read(BENCH / "pair_review_v1/ai_topical_review.jsonl")}
    require(len(by_review) == len(reviews), "Repeated replacement review")
    for r in reviews:
        c = by_case[r["case_id"]]
        digest = hashlib.sha256(json.dumps(c, ensure_ascii=False, sort_keys=True,
                                             separators=(",", ":")).encode()).hexdigest()
        require(r["case_sha256"] == digest and r["query_id"] == c["query_id"]
                and r["chunk_id"] == c["chunk_id"], "Review is for a different case/version")
        require(type(r["topical_label_suggested"]) is int and r["topical_label_suggested"] in (0, 1, 2)
                and r["evidence_quote"] in c["passage"]["text"] and bool(r["evidence_quote"]),
                "Invalid replacement label or evidence")
        require(r["reviewer_kind"] == "ai" and r["human_verified"] is False,
                "AI review cannot be relabelled as human")
    for s in suggestions:
        c = by_case.get(s["case_id"])
        require(c is not None and (s["query_id"], s["chunk_id"]) == (c["query_id"], c["chunk_id"])
                and s["original_case_ids"] == c["original_case_ids"], "Suggestion case binding differs")
        if s["case_id"] in by_review:
            r = by_review[s["case_id"]]
            for k in ("topical_label_suggested", "evidence_quote", "rationale"):
                s[k] = r[k]
            s["label_origin"] = "authored_AI_review_of_replacement"
            s["replacement_review_sha256"] = sha(work / "replacement_ai_reviews.jsonl")
        else:
            prior = [previous_reviews[oid] for oid in c["original_case_ids"]]
            require(bool(prior) and all(r["topical_label_suggested"] == s["topical_label_suggested"]
                    for r in prior), "Carried AI label differs from previous review")
            require(s["supplemental_context"] == [r["supplemental_context"] for r in prior
                    if r.get("supplemental_context")], "Supplemental context was lost")
        require(type(s["topical_label_suggested"]) is int and s["topical_label_suggested"] in (0, 1, 2) and s["human_verified"] is False
                and s["evidence_quote"] in chunks[s["chunk_id"]]["text"], "Invalid suggestion")
        temporal, flags = temporal_judgment(chunks[s["chunk_id"]], q_by_id[s["query_id"]]["target_time"])
        require(temporal == s["temporal_label_suggested"] and flags == s["temporal_flags"],
                "Temporal suggestion is stale")
    # One unresolved equal-legal-key group is deliberately preserved. Equal
    # text in two *different* legal positions must remain distinct as before.
    duplicates = []
    for p in pools:
        groups = defaultdict(list)
        for cid in p["chunk_ids"]:
            groups[legal_key(chunks[cid])].append(cid)
        for ids in groups.values():
            if len(ids) > 1:
                require(all(chunks[cid]["doc_identity"] == "50/2026/TT-BTC"
                    and chunks[cid].get("effect_status") is None
                    and "conflicting_source_status_quarantined" in chunks[cid].get("metadata_flags", [])
                    for cid in ids), "Unexpected equivalent passage duplicate")
                duplicates.append({"query_id": p["query_id"], "chunk_ids": ids,
                    "action": "retain_conflicting_source_observations_pending_history_adjudication"})
    require(len(duplicates) == 1, "Expected one explicitly unresolved conflict group")
    summary = []
    for q in queries:
        rows = [s for s in suggestions if s["query_id"] == q["query_id"]]
        summary.append({"query_id": q["query_id"],
            "query_item": next(c["query_item"] for c in cases if c["query_id"] == q["query_id"]),
            "topical_AI_counts": dict(Counter(str(r["topical_label_suggested"]) for r in rows)),
            "temporal_metadata_counts": dict(Counter(r["temporal_label_suggested"] for r in rows)),
            "has_AI_grade2": any(r["topical_label_suggested"] == 2 for r in rows),
            "supports_single_day_protocol": q["supports_single_day_protocol"],
            "all_temporal_known": all(r["temporal_label_suggested"] != "unknown" for r in rows),
            "has_valid_AI_positive": any(r["topical_label_suggested"] > 0
                 and r["temporal_label_suggested"] == "valid" for r in rows),
            "status": "diagnostic_AI_and_metadata_not_final_eligibility"})
    coverage = [s for s in summary if not s["has_AI_grade2"]]
    stats = {"status": "working_pool_repaired_AI_proposed_pending_human", "created_on": "2026-11-06",
        "queries": 30, "pairs": 300, "unique_snapshot_chunks": len(chunks),
        "candidate_count_per_query": 10, "alias_pool_groups_resolved": 13,
        "unique_alias_chunk_ids": 12, "refilled_pairs": 13,
        "topical_AI_counts": dict(Counter(str(s["topical_label_suggested"]) for s in suggestions)),
        "temporal_metadata_counts": dict(Counter(s["temporal_label_suggested"] for s in suggestions)),
        "queries_without_AI_grade2": len(coverage), "query_items_without_AI_grade2": [s["query_item"] for s in coverage],
        "unresolved_metadata_duplicate_groups": len(duplicates),
        "human_verified_pair_labels": 0, "external_model_api_calls": 0, "ranking_experiments": 0,
        "historical_table_reproduced": False, "held_out_test": False}
    write(folder / "suggestions.jsonl", suggestions, True)
    write(folder / "replacement_ai_reviews.jsonl", reviews, True)
    write(folder / "query_review_summary.jsonl", summary, True)
    write(folder / "coverage_queue.jsonl", coverage, True)
    write(folder / "unresolved_metadata.jsonl", duplicates, True)
    write(folder / "statistics.json", stats)
    write(folder / "validation.json", {"passed": True,
        "checks": ["30 user-confirmed scopes byte-equivalent as records", "300 unique query-chunk pairs; ten IDs/query",
            "all 300 previous cases mapped exactly once; thirteen replacement cases",
            "topical evidence substring for all 300 suggestions", "thirteen case-bound authored replacement reviews",
            "temporal labels recomputed against current scopes", "explicitly quarantined metadata conflict only",
            "previous benchmark and full-corpus SHA256 preserved", "human decision template all pending/null",
            "source PDFs/HTML/extractor/builder hashes match"],
        "prior_files_preserved": len(preservation["prior_benchmark_files_sha256"]),
        "legal_applicability_validated": False})
    # Manifest is refreshed only after validation. Reports can be added before
    # calling the validator again; source data may not be silently changed.
    write(folder / "manifest.json", {"status": stats["status"], "version": "pool_repaired_v1",
        "quality": "AI_suggestions_not_human_or_expert_gold", "scope": "pilot_dev_fixed_pool",
        "protocol": "README.md", "not_accepted_by_frozen_silver_evaluator": True,
        "validator_sha256": sha(__file__),
        "artifacts_sha256": {p.name: sha(p) for p in sorted(folder.iterdir())
            if p.is_file() and p.name != "manifest.json"}})
    return stats


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--folder", type=Path, default=BENCH / "pool_repaired_v1")
    p.add_argument("--work", type=Path, default=BENCH / "repair_work_v1")
    a = p.parse_args()
    print(json.dumps(validate(a.folder, a.work), ensure_ascii=False))
