import csv
import json
import random
from collections import Counter
from pathlib import Path

BENCH_PATH = Path("data/TARViLeg_benchmark.json")
OUT_JSON = Path("data/human_audit_100.json")
OUT_CSV = Path("data/human_audit_100.csv")

SEED = 42
TARGET_N = 100


def _format_loc(p: dict) -> str:
    parts = [p.get("doc_identity") or ""]
    if p.get("article") is not None:
        parts.append(f"Điều {p['article']}")
    if p.get("clause") is not None:
        parts.append(f"khoản {p['clause']}")
    if p.get("point"):
        parts.append(f"điểm {p['point']}")
    return " ".join(x for x in parts if x).strip()


def export_human_audit(n_target: int = TARGET_N):
    with open(BENCH_PATH, "r", encoding="utf-8") as f:
        bench = json.load(f)

    rng = random.Random(SEED)
    strata = {}
    for q in bench:
        key = (
            q.get("target_time_type", "query_time"),
            bool(q.get("amendment_sensitive", False)),
        )
        strata.setdefault(key, []).append(q)

    selected = []
    total = max(len(bench), 1)
    leftovers = []
    for key in sorted(strata.keys()):
        items = list(strata[key])
        rng.shuffle(items)
        quota = max(1, round(n_target * len(items) / total))
        take = min(len(items), quota)
        selected.extend(items[:take])
        leftovers.extend(items[take:])

    if len(selected) < n_target and leftovers:
        rng.shuffle(leftovers)
        selected.extend(leftovers[: n_target - len(selected)])
    elif len(selected) > n_target:
        rng.shuffle(selected)
        selected = selected[:n_target]

    rows = []
    for idx, q in enumerate(selected, 1):
        prov_summary = " | ".join(_format_loc(p) for p in q.get("true_provisions", [])[:6])
        rows.append({
            "audit_idx": idx,
            "id": q["id"],
            "domain": q.get("domain", ""),
            "published_at": q.get("published_at", ""),
            "target_time_type": q.get("target_time_type", ""),
            "target_time": q.get("target_time", ""),
            "stage1_predicted_type": q.get("stage1_construction_type") or q.get("stage1_predicted_type", ""),
            "stage1_predicted_time": q.get("stage1_construction_time") or q.get("stage1_predicted_time", ""),
            "predicted_target_time_type": q.get("predicted_target_time_type", ""),
            "predicted_target_time": q.get("predicted_target_time", ""),
            "amendment_sensitive": bool(q.get("amendment_sensitive", False)),
            "leak_level": q.get("leak_level", ""),
            "has_iso_artifact": bool(q.get("has_iso_artifact", False)),
            "query": q.get("query", ""),
            "original_question": q.get("original_question", ""),
            "answer": q.get("answer", ""),
            "true_count": q.get("true_count", 0),
            "true_provisions_preview": prov_summary,
            "ann1_stage1_valid": None,
            "ann1_gold_target_time": None,
            "ann1_gold_target_time_type": None,
            "ann1_groundtruth_valid": None,
            "ann1_query_natural": None,
            "ann2_stage1_valid": None,
            "ann2_gold_target_time": None,
            "ann2_gold_target_time_type": None,
            "ann2_groundtruth_valid": None,
            "ann2_query_natural": None,
            "adjudicated_gold_target_time": None,
            "adjudicated_gold_target_time_type": None,
            "notes": "",
        })

    tmp = OUT_JSON.with_suffix(".json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
    tmp.replace(OUT_JSON)

    fieldnames = [
        "audit_idx", "id", "domain", "published_at", "target_time_type", "target_time",
        "stage1_predicted_type", "stage1_predicted_time", "amendment_sensitive",
        "leak_level", "has_iso_artifact", "query", "original_question",
        "true_count", "true_provisions_preview",
        "ann1_stage1_valid", "ann1_gold_target_time", "ann1_gold_target_time_type",
        "ann1_groundtruth_valid", "ann1_query_natural",
        "ann2_stage1_valid", "ann2_gold_target_time", "ann2_gold_target_time_type",
        "ann2_groundtruth_valid", "ann2_query_natural",
        "adjudicated_gold_target_time", "adjudicated_gold_target_time_type", "notes",
    ]
    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow({k: r[k] for k in fieldnames})

    print(
        f"Exported {len(rows)} stratified audit items -> {OUT_JSON} & {OUT_CSV}\n"
        f"  Type split: {dict(Counter(r['target_time_type'] for r in rows))}\n"
        f"  Amendment-sensitive: {sum(1 for r in rows if r['amendment_sensitive'])}",
        flush=True,
    )


def cohen_kappa(labels_a: list[int], labels_b: list[int]) -> float | None:
    if not labels_a or len(labels_a) != len(labels_b):
        return None
    n = len(labels_a)
    po = sum(1 for a, b in zip(labels_a, labels_b) if a == b) / n
    cats = set(labels_a) | set(labels_b)
    pe = sum((labels_a.count(c) / n) * (labels_b.count(c) / n) for c in cats)
    if pe >= 1.0:
        return 1.0 if po == 1.0 else 0.0
    return (po - pe) / (1.0 - pe)


def evaluate_human_audit(audit_path: Path = OUT_JSON) -> dict:
    with open(audit_path, "r", encoding="utf-8") as f:
        rows = json.load(f)

    summary = {"total_rows": len(rows)}
    for field_prefix in ("stage1_valid", "groundtruth_valid", "query_natural"):
        a1, a2 = [], []
        for r in rows:
            v1 = r.get(f"ann1_{field_prefix}")
            v2 = r.get(f"ann2_{field_prefix}")
            if v1 in (0, 1, True, False) and v2 in (0, 1, True, False):
                a1.append(int(bool(v1)))
                a2.append(int(bool(v2)))
        n_ann = len(a1)
        if n_ann == 0:
            summary[field_prefix] = {"annotated_pairs": 0, "ann1_rate": None, "ann2_rate": None, "kappa": None}
        else:
            kap = cohen_kappa(a1, a2)
            summary[field_prefix] = {
                "annotated_pairs": n_ann,
                "ann1_rate": round(sum(a1) / n_ann, 4),
                "ann2_rate": round(sum(a2) / n_ann, 4),
                "agree_rate": round(sum(1 for x, y in zip(a1, a2) if x == y) / n_ann, 4),
                "kappa": round(kap, 4) if kap is not None else None,
            }

    gold_rows = []
    for r in rows:
        gt = (r.get("adjudicated_gold_target_time") or r.get("ann1_gold_target_time") or "").strip()
        if gt:
            gold_rows.append((gt, r))
    if gold_rows:
        exact_day = sum(
            1 for gt, r in gold_rows
            if gt[:10] == str(r.get("stage1_predicted_time") or "")[:10]
        )
        gold_types = [
            (r.get("adjudicated_gold_target_time_type") or r.get("ann1_gold_target_time_type") or r.get("target_time_type"),
             r.get("stage1_predicted_type"))
            for _, r in gold_rows
        ]
        summary["independent_gold_stage1"] = {
            "annotated_count": len(gold_rows),
            "exact_day": round(exact_day / len(gold_rows), 4),
            "regime_acc": round(sum(1 for g, p in gold_types if g and g == p) / len(gold_rows), 4),
        }
    return summary


if __name__ == "__main__":
    export_human_audit()
