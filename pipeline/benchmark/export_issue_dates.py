"""Export each document's issue date to data/colab_bundle/doc_issue_dates.json.gz.

Amending acts usually cite their base act with its date ("Quyết định số 18/2012/QĐ-UBND
ngày 13 tháng 6 năm 2012"). When several provinces reused the number, that date picks
the right act. The Colab bundle has only effect dates; the issue date comes from
law_metadata.db (table documents, column issue_date).

Run once with python -m pipeline.benchmark.export_issue_dates [--db FILE] [--out FILE].
"""
import argparse
import gzip
import json
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "corpus" / "law_metadata.db"
OUT_PATH = ROOT / "data" / "colab_bundle" / "doc_issue_dates.json.gz"


def export(db=DB_PATH, out=OUT_PATH):
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    dates = {did: d for did, d in con.execute("select doc_id, issue_date from documents")
             if d and re.fullmatch(r"\d{4}-\d{2}-\d{2}", d)}
    out = Path(out)
    tmp = out.with_suffix(".tmp")
    with gzip.open(tmp, "wt", encoding="utf-8") as f:
        json.dump(dates, f)
    tmp.replace(out)
    print(f"{len(dates):,} documents with an issue date -> {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", type=Path, default=DB_PATH)
    ap.add_argument("--out", type=Path, default=OUT_PATH)
    args = ap.parse_args()
    export(args.db, args.out)
