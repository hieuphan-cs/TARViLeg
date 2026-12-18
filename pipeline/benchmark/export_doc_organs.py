"""Export each document's issuing bodies to data/colab_bundle/doc_organs.json.gz.

The Colab bundle has no issuing body, but local acts reuse numbers across
provinces (29 provinces issued a "09/2021/NQ-HĐND"). The amendment graph uses
the issuing body to tell them apart. The only source with it is the
TDTU-ViLegalREB corpus.json (field organ_names); only that field is read.

Run once with python -m pipeline.benchmark.export_doc_organs [--corpus FILE] [--out FILE].
"""
import argparse
import gzip
import json
import re
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
CORPUS_PATH = Path(__file__).resolve().parents[2] / "corpus" / "corpus.json"
OUT_PATH = DATA_DIR / "colab_bundle" / "doc_organs.json.gz"
LINE_RE = re.compile(r'"doc_id": "([^"]+)".*?"organ_names": (\[[^\]]*\]|"[^"]*")')


def export(corpus=CORPUS_PATH, out=OUT_PATH):
    organs, last = {}, None
    with open(corpus, encoding="utf-8") as f:
        for line in f:
            i = line.find('"doc_id": "')
            if i < 0 or (last and line.startswith(last + '"', i + 11)):
                continue
            m = LINE_RE.search(line)
            if not m:
                continue
            last = m[1]
            if last in organs:
                continue
            value = json.loads(m[2])
            if isinstance(value, str):
                value = re.findall(r"'([^']+)'", value) or [value]
            organs[last] = [v for v in value if v]
    out = Path(out)
    tmp = out.with_suffix(".tmp")
    with gzip.open(tmp, "wt", encoding="utf-8") as f:
        json.dump(organs, f, ensure_ascii=False)
    tmp.replace(out)
    print(f"{len(organs):,} documents, {sum(1 for v in organs.values() if v):,} with an issuing body -> {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--corpus", type=Path, default=CORPUS_PATH)
    ap.add_argument("--out", type=Path, default=OUT_PATH)
    args = ap.parse_args()
    export(args.corpus, args.out)
