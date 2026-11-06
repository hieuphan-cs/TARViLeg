#!/usr/bin/env python3
"""Evaluate rankings against a frozen, explicitly automated silver pool release.

Standard library only. Does not retrieve documents, call models or claim human gold.
Every query needs one ranking; an empty ranking is an explicit abstention.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path

METRICS = ("Hit@1", "Hit@3", "Recall@3", "MRR@5", "NDCG@5")
REQUIRED_ARTIFACTS = {"queries.jsonl", "judgments.jsonl", "candidate_pools.jsonl"}
TEMPORAL_LABELS = {"valid", "invalid", "unknown"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    result = []
    with path.open(encoding="utf-8") as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"Invalid JSON in {path.name}:{number}") from error
            if not isinstance(row, dict):
                raise ValueError(f"Expected object in {path.name}:{number}")
            result.append(row)
    return result


def identifier(value, context: str) -> str:
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"Expected nonempty, unpadded string ID: {context}")
    return value


def keyed(rows: list[dict], field: str, context: str) -> dict[str, dict]:
    result = {}
    for row in rows:
        key = identifier(row.get(field), context)
        if key in result:
            raise ValueError(f"Duplicate {context}: {key}")
        result[key] = row
    return result


def validate_manifest(root: Path) -> tuple[dict, dict[str, str]]:
    """Verify every listed artifact before reading evaluation data."""
    root = root.resolve()
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("status") not in {"frozen_silver", "frozen_gold"}:
        raise ValueError("Expected manifest status frozen_silver or frozen_gold")
    if manifest.get("scope") != "fixed_candidate_pool":
        raise ValueError("This evaluator only supports fixed_candidate_pool")
    hashes = manifest.get("artifacts_sha256")
    if not isinstance(hashes, dict) or not REQUIRED_ARTIFACTS.issubset(hashes):
        raise ValueError("Manifest must hash all required evaluation artifacts")
    checked = {}
    for name, expected in hashes.items():
        if not isinstance(name, str) or not isinstance(expected, str):
            raise ValueError("Artifact names and SHA-256 values must be strings")
        relative = Path(name)
        if relative.is_absolute() or ".." in relative.parts or name == "manifest.json":
            raise ValueError(f"Invalid release artifact path: {name}")
        path = (root / relative).resolve()
        if root not in path.parents or not path.is_file():
            raise ValueError(f"Artifact missing or outside release: {name}")
        actual = sha256(path)
        if actual != expected:
            raise ValueError(f"Artifact checksum mismatch: {name}")
        checked[name] = actual
    return manifest, checked


def load_release(root: Path):
    manifest, checked = validate_manifest(root)
    is_silver = manifest.get("status") == "frozen_silver"
    queries = keyed(read_jsonl(root / "queries.jsonl"), "query_id", "query ID")
    pools = keyed(read_jsonl(root / "candidate_pools.jsonl"), "query_id", "pool query ID")
    if not queries or set(queries) != set(pools):
        raise ValueError("Queries must be nonempty and match candidate-pool query IDs")
    judgments = {qid: {} for qid in queries}
    for qid, query in queries.items():
        if not isinstance(query.get("text"), str) or not query["text"].strip():
            raise ValueError(f"Missing query text: {qid}")
        if type(query.get("temporal_eligible")) is not bool:
            raise ValueError(f"temporal_eligible must be boolean: {qid}")
        if not isinstance(query.get("target_time"), dict):
            raise ValueError(f"target_time must be an object: {qid}")
        if query["temporal_eligible"]:
            target = query["target_time"]
            try:
                start = date.fromisoformat(target.get("start", ""))
            except (ValueError, TypeError):
                raise ValueError(f"Eligible target must have an ISO date: {qid}") from None
            if (target.get("operator") != "at" or target.get("precision") != "day"
                    or target.get("end") is not None or start.isoformat() != target.get("start")):
                raise ValueError(f"Eligible target must be an exact single day: {qid}")
        chunk_ids = pools[qid].get("chunk_ids")
        if not isinstance(chunk_ids, list) or not chunk_ids:
            raise ValueError(f"Candidate pool must be a nonempty list: {qid}")
        for cid in chunk_ids:
            identifier(cid, f"pool {qid}")
        if len(chunk_ids) != len(set(chunk_ids)):
            raise ValueError(f"Duplicate candidate ID in pool: {qid}")
    for row in read_jsonl(root / "judgments.jsonl"):
        qid = identifier(row.get("query_id"), "judgment query ID")
        cid = identifier(row.get("chunk_id"), "judgment chunk ID")
        if qid not in queries or cid not in pools[qid]["chunk_ids"]:
            raise ValueError(f"Judgment outside candidate pool: {qid}/{cid}")
        if cid in judgments[qid]:
            raise ValueError(f"Duplicate judgment: {qid}/{cid}")
        if type(row.get("topical_label")) is not int or row["topical_label"] not in (0, 1, 2):
            raise ValueError(f"Invalid topical label: {qid}/{cid}")
        if row.get("temporal_label") not in TEMPORAL_LABELS:
            raise ValueError(f"Invalid temporal label: {qid}/{cid}")
        if is_silver and (row.get("reviewer_kind") not in ("ai", "automated") or row.get("human_verified") is not False):
            raise ValueError(f"Expected explicitly non-human silver judgment: {qid}/{cid}")
        if not isinstance(row.get("evidence"), (str, list, dict)) or not row["evidence"]:
            raise ValueError(f"Missing judgment evidence: {qid}/{cid}")
        judgments[qid][cid] = row
    for qid, pool in pools.items():
        if set(pool["chunk_ids"]) != set(judgments[qid]):
            raise ValueError(f"Missing judgments for candidate pool: {qid}")
    return manifest, checked, queries, pools, judgments


def validate_rankings(path: Path, queries: dict, pools: dict) -> dict[str, list[str]]:
    rows = keyed(read_jsonl(path), "query_id", "ranking query ID")
    if set(rows) != set(queries):
        missing, extra = sorted(set(queries) - set(rows)), sorted(set(rows) - set(queries))
        raise ValueError(f"Ranking query IDs differ; missing={missing}, unknown={extra}")
    rankings = {}
    for qid, row in rows.items():
        ranking = row.get("ranking")
        if not isinstance(ranking, list):
            raise ValueError(f"Ranking must be a list: {qid}")
        for cid in ranking:
            identifier(cid, f"ranking {qid}")
        if len(ranking) != len(set(ranking)):
            raise ValueError(f"Duplicate ranked chunk ID: {qid}")
        if not set(ranking).issubset(pools[qid]["chunk_ids"]):
            raise ValueError(f"Ranked chunk outside candidate pool: {qid}")
        rankings[qid] = ranking
    return rankings


def ranking_metrics(ranking: list[str], grades: dict[str, int]) -> dict[str, float | None]:
    relevant = {cid for cid, grade in grades.items() if grade >= 1}
    dcg = sum((2 ** grades[cid] - 1) / math.log2(rank + 1)
              for rank, cid in enumerate(ranking[:5], 1))
    ideal = sorted(grades.values(), reverse=True)[:5]
    idcg = sum((2 ** grade - 1) / math.log2(rank + 1) for rank, grade in enumerate(ideal, 1))
    return {
        "Hit@1": float(bool(set(ranking[:1]) & relevant)),
        "Hit@3": float(bool(set(ranking[:3]) & relevant)),
        "Recall@3": len(set(ranking[:3]) & relevant) / len(relevant) if relevant else None,
        "MRR@5": next((1.0 / rank for rank, cid in enumerate(ranking[:5], 1) if cid in relevant), 0.0),
        "NDCG@5": dcg / idcg if idcg > 0 else None,
    }


def aggregate(rows: list[dict], section: str, metrics: tuple[str, ...]) -> dict:
    result = {}
    for metric in metrics:
        values = [row[section][metric] for row in rows if row[section][metric] is not None]
        result[metric] = {"mean": sum(values) / len(values) if values else None,
                          "n": len(values), "excluded": len(rows) - len(values)}
    return result


def evaluate_release(release_dir: Path | str, rankings_path: Path | str) -> dict:
    root, rankings_path = Path(release_dir).resolve(), Path(rankings_path).resolve()
    manifest_hash, rankings_hash = sha256(root / "manifest.json"), sha256(rankings_path)
    manifest, checked, queries, pools, judgments = load_release(root)
    rankings = validate_rankings(rankings_path, queries, pools)
    per_query, exclusion_counts = [], Counter()
    for qid in sorted(queries):
        query, labels, ranking = queries[qid], judgments[qid], rankings[qid]
        topical_grades = {cid: row["topical_label"] for cid, row in labels.items()}
        temporal_grades = {cid: row["topical_label"] if row["temporal_label"] == "valid" else 0
                           for cid, row in labels.items()}
        reasons = []
        if not query["temporal_eligible"]:
            reasons.append("query_time_not_eligible")
        if any(row["temporal_label"] == "unknown" for row in labels.values()):
            reasons.append("unknown_temporal_judgment_in_pool")
        if not any(temporal_grades.values()):
            reasons.append("no_known_temporally_valid_positive")
        exclusion_counts.update(reasons)
        top3 = ranking[:3]
        diagnostic = {
            "ConfirmedTemporal@3": sum(labels[cid]["temporal_label"] == "valid" for cid in top3) / 3
                                   if query["temporal_eligible"] else None,
            "Unknown@3": sum(labels[cid]["temporal_label"] == "unknown" for cid in top3) / 3
                         if query["temporal_eligible"] else None,
            "ReturnedCoverage@3": len(top3) / 3,
        }
        per_query.append({"query_id": qid, "returned_count": len(ranking),
            "topical_positive_count": sum(grade >= 1 for grade in topical_grades.values()),
            "known_temporal_positive_count": sum(grade >= 1 for grade in temporal_grades.values()),
            "topical": ranking_metrics(ranking, topical_grades),
            "temporal": ranking_metrics(ranking, temporal_grades) if not reasons else dict.fromkeys(METRICS),
            "temporal_exclusion_reasons": reasons, "diagnostics": diagnostic})
    # Check again before returning: evidence cannot silently change during a run.
    if sha256(root / "manifest.json") != manifest_hash or sha256(rankings_path) != rankings_hash:
        raise ValueError("Manifest or rankings changed during evaluation")
    if any(sha256(root / name) != expected for name, expected in checked.items()):
        raise ValueError("Release artifact changed during evaluation")
    return {"schema_version": "tarvileg.fixed-pool-evaluation.v1", "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "benchmark_status": manifest["status"], "scope": manifest["scope"],
        "judgment_origin": "automated_silver_not_human_gold", "metric_scale": "fraction_0_to_1",
        "temporal_scope": "metadata_interval_compatibility_conservative",
        "manifest_sha256": manifest_hash, "rankings_sha256": rankings_hash,
        "evaluator_sha256": sha256(Path(__file__)), "query_count": len(queries),
        "topical": aggregate(per_query, "topical", METRICS),
        "temporal": aggregate(per_query, "temporal", METRICS),
        "diagnostics": aggregate(per_query, "diagnostics", ("ConfirmedTemporal@3", "Unknown@3", "ReturnedCoverage@3")),
        "temporal_excluded_query_count": sum(bool(row["temporal_exclusion_reasons"]) for row in per_query),
        "temporal_exclusion_reason_counts": dict(exclusion_counts),
        "notes": ["Macro mean over non-null values; each metric exposes its denominator.",
                  "Temporal exclusion reason counts overlap and must not be summed as query counts.",
                  "Unknown is not an invalid label. Temporal ranking scores require all pool temporal labels known.",
                  "ConfirmedTemporal@3 and Unknown@3 use denominator 3, excluding queries with ineligible target time.",
                  "ReturnedCoverage@3 uses all queries; empty rankings have zero coverage and no temporal reward.",
                  "Metrics describe the fixed candidate pool and automated silver labels, not full-corpus or human-gold performance."],
        "per_query": per_query}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--rankings", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output exists; choose a new path")
    result = evaluate_release(args.benchmark, args.rankings)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"output": str(args.output.resolve()), "query_count": result["query_count"],
                      "temporal_excluded_query_count": result["temporal_excluded_query_count"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
