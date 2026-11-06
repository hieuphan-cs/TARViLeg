"""Record authored AI assessments with exact evidence checks; never infer gold."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

parser = argparse.ArgumentParser()
parser.add_argument("notes")
parser.add_argument("batch")
args = parser.parse_args()
review_date = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date().isoformat()
root = Path(__file__).resolve().parent
cases = {r["case_id"]: r for r in map(json.loads, (root / "cases.jsonl").read_text().splitlines())}
notes = Path(args.notes)
batch_dir = root / "ai_review_batches"
batch_dir.mkdir(exist_ok=True)
output = batch_dir / (args.batch + ".jsonl")
if output.exists():
    raise FileExistsError(output)
existing = set()
for path in batch_dir.glob("*.jsonl"):
    for row in map(json.loads, path.read_text().splitlines()):
        existing.add(row["case_id"])
rows = []
seen = set()
for line in notes.read_text().splitlines():
    if not line.strip():
        continue
    case_id, grade, quote, reason, flags = line.split("|", 4)
    if case_id not in cases or case_id in seen or case_id in existing:
        raise ValueError("Unknown or repeated case: " + case_id)
    seen.add(case_id)
    case = cases[case_id]
    if grade not in {"0", "1", "2", "?"} or not reason or not quote or quote not in case["passage"]["text"]:
        raise ValueError("Invalid label/reason/evidence: " + case_id)
    rows.append({"case_id": case_id, "query_id": case["query_id"], "chunk_id": case["chunk_id"],
                 "topical_label_suggested": int(grade) if grade != "?" else None, "evidence_quote": quote, "rationale": reason,
                 "review_flags": [flag for flag in flags.split(",") if flag and flag != "none"],
                 "reviewer_kind": "ai", "reviewer": "assistant_in_current_chat", "model_revision": "not_exposed_in_chat_runtime",
                 "reviewed_on": review_date, "input_includes_prior_labels": False, "source_answers_supplied_in_this_pass": False,
                 "independence_limitations": "Assistant has prior project/chat exposure; not an independent blind annotator.",
                 "review_scope": "passage_information_relevance_not_legal_applicability",
                 "review_status": "ai_proposed_pending_human", "human_verified": False,
                 "source_case_sha256": hashlib.sha256(json.dumps(case, ensure_ascii=False, sort_keys=True).encode()).hexdigest(),
                 "notes_file_sha256": hashlib.sha256(notes.read_bytes()).hexdigest()})
with output.open("x", encoding="utf-8") as stream:
    for row in rows:
        stream.write(json.dumps(row, ensure_ascii=False) + "\n")
all_rows = []
for path in sorted(batch_dir.glob("*.jsonl")):
    batch_rows = list(map(json.loads, path.read_text().splitlines()))
    for row in batch_rows:
        row.pop("source_answers_used", None)
        row["source_answers_supplied_in_this_pass"] = False
        row["independence_limitations"] = "Assistant has prior project/chat exposure; not an independent blind annotator."
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in batch_rows), encoding="utf-8")
    all_rows.extend(batch_rows)
statistics_path = root / "statistics.json"
statistics = json.loads(statistics_path.read_text())
statistics["ai_topical_reviews_completed"] = len(all_rows)
statistics["ai_topical_reviews_remaining"] = len(cases) - len(all_rows)
statistics["ai_topical_label_counts"] = dict(Counter(str(row["topical_label_suggested"]) for row in all_rows))
statistics_path.write_text(json.dumps(statistics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
manifest_path = root / "manifest.json"
manifest = json.loads(manifest_path.read_text())
manifest["statistics"] = statistics
manifest["artifacts"] = {str(path.relative_to(root)): {"sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
                         for path in sorted(root.rglob("*")) if path.is_file() and path != manifest_path}
manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"batch": args.batch, "recorded": len(rows), "total_ai_reviews": len(existing) + len(rows),
                  "evidence_checks": "passed", "human_verified": 0}))
