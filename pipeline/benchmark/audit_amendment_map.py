"""Check graph endpoints and compare new intervals with frozen Colab labels."""
import argparse
import gzip
import json
import random
from collections import Counter
from pathlib import Path

from .build_amendment_map import BUNDLE_DIR, OUT_PATH


def review_sample(old, current, seed=42):
    """Sample distinct targets. No label is inferred from agreement."""
    rng = random.Random(seed)
    common = old.keys() & current.keys()
    different = {k for k in common if old[k]["expire_date"] != current[k]["expire_date"]}
    strata = [
        ("same_date", common - different, 50),
        ("only_previous", old.keys() - current.keys(), 100),
        ("only_current", current.keys() - old.keys(), 100),
        ("changed_date", different, 50),
    ]
    items = []
    for group, candidates, n in strata:
        for cid in rng.sample(sorted(candidates), min(n, len(candidates))):
            item = {"chunk_id": cid, "stratum": group}
            for name, mapping in (("previous", old), ("current", current)):
                if cid in mapping:
                    row = mapping[cid]
                    item[name] = {
                        "expire_date": row["expire_date"],
                        "sources": [a["chunk_id"] for a in row["amended_by"]
                                    if a["effect_date"] == row["expire_date"]],
                    }
            items.append(item)
    rng.shuffle(items)
    return items


def audit(bundle, graph_path, previous=None):
    graph = json.loads(graph_path.read_text(encoding="utf-8"))
    ov = graph["provision_overrides"]
    with gzip.open(bundle / "docs_meta.json.gz", "rt", encoding="utf-8") as f:
        rows = json.load(f)
    docs = {row[0]: row for row in rows}
    queries = json.loads((bundle / "TARViLeg_benchmark.json").read_text(encoding="utf-8"))
    gold = {cid for q in queries for cid in q["true"]}
    starts = graph.get("individual_starts", {})

    def effective(cid, doc):
        return starts.get(cid, {}).get("effect_date", doc[4])

    needed = gold | set(ov) | set(starts)
    needed.update(v["evidence"] for v in starts.values())
    notes = graph.get("non_expiring_annotations", [])
    needed.update(n["chunk_id"] for n in notes)
    for override in ov.values():
        needed.update(link["chunk_id"] for link in override["amended_by"])
    for links in graph["article_amendment_chains"].values():
        needed.update(link["amending_chunk_id"] for link in links)

    counts, owners = Counter(), {}
    with gzip.open(bundle / "chunks_3M.jsonl.gz", "rt", encoding="utf-8") as f:
        for cid, idx, eff, exp, _ in map(json.loads, f):
            doc = rows[idx]
            counts["chunks"] += 1
            if cid in needed:
                owners[cid] = doc[0]
            new_exp = ov[cid]["expire_date"] if cid in ov else doc[5]
            if (eff, exp) != (doc[4], doc[5]):
                counts["original_non_document_intervals"] += 1
            if (effective(cid, doc), new_exp) != (eff, exp):
                counts["changed_chunk_intervals"] += 1
    if needed - owners.keys():
        raise ValueError(f"Missing source, target or gold chunk: {next(iter(needed - owners.keys()))}")

    for cid, info in starts.items():
        if owners[cid] != owners[info["evidence"]]:
            raise ValueError(f"Wrong commencement source: {cid}")
    for n in notes:
        if n["base_doc_id"] not in docs or n["doc_id"] != owners[n["chunk_id"]] or n["amend_type"] not in ("PHRASE","CORRECT","ANNEX"):
            raise ValueError(f"Bad annotation: {n}")
    for cid, override in ov.items():
        base = docs[owners[cid]]
        date = override["expire_date"]
        if not base[4] or date < effective(cid, base) or (base[5] and date >= base[5]):
            raise ValueError(f"Override outside base document interval: {cid}")
        if date != min(link["effect_date"] for link in override["amended_by"]):
            raise ValueError(f"Incorrect first amendment date: {cid}")
        for link in override["amended_by"]:
            source = docs[link["doc_id"]]
            if (source[0] == base[0] or owners[link["chunk_id"]] != source[0]
                    or effective(link["chunk_id"], source) != link["effect_date"] or source[1] != link["doc_identity"]):
                raise ValueError(f"Invalid amendment source: {cid}")
    for key, edges in graph["article_amendment_chains"].items():
        if key.rsplit(":", 1)[0] not in docs:
            raise ValueError(f"Unknown base: {key}")
        for edge in edges:
            src = owners[edge["amending_chunk_id"]]
            if src != edge["amending_doc_id"] or effective(edge["amending_chunk_id"], docs[src]) != edge["effect_date"]:
                raise ValueError(f"Bad chain source: {edge}")

    flagged = []
    for q in queries:
        invalid = []
        for cid in q["true"]:
            doc = docs[owners[cid]]
            counts["gold_pairs"] += 1
            exp = ov[cid]["expire_date"] if cid in ov else doc[5]
            if doc[6] or not doc[4] or q["target_time"] < effective(cid, doc) or (exp and q["target_time"] >= exp):
                invalid.append({
                    "chunk_id": cid, "base": doc[1], "expire_date": exp,
                    "first_amendment": ov[cid]["amended_by"][0] if cid in ov else None,
                })
        if invalid:
            counts["flagged_pairs"] += len(invalid)
            flagged.append({"id": q["id"], "target_time": q["target_time"], "original_pairs": len(q["true"]),
                            "flagged_pairs": invalid})
    result = {
        "documents": len(docs), "queries": len(queries), "unique_gold_chunks": len(gold),
        **counts, "flagged_queries": len(flagged),
        "queries_with_all_pairs_flagged": [q["id"] for q in flagged if len(q["flagged_pairs"]) == q["original_pairs"]],
    }
    report = {"summary": result, "review": flagged}
    if previous:
        old = json.loads(previous.read_text(encoding="utf-8"))["provision_overrides"]
        result["vs_previous_graph"] = {
            "original": len(old), "current": len(ov), "removed": len(old.keys() - ov.keys()),
            "added": len(ov.keys() - old.keys()),
            "changed_expiry": sum(old[k]["expire_date"] != ov[k]["expire_date"] for k in old.keys() & ov.keys()),
        }
        report["graph_review_sample"] = review_sample(old, ov)
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--bundle", type=Path, default=BUNDLE_DIR)
    ap.add_argument("--graph", type=Path, default=OUT_PATH)
    ap.add_argument("--previous", type=Path)
    ap.add_argument("--out", type=Path, default=Path("results/amendment_audit.json"))
    args = ap.parse_args()
    report = audit(args.bundle, args.graph, args.previous)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
