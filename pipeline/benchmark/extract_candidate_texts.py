import json
import time
from pathlib import Path

BENCH_PATH = Path("data/TARViLeg_benchmark.json")
CORPUS_PATH = Path("data/retrieval_corpus.json")
OUT_PATH = Path("data/candidate_texts.json")
LAW_JSON_PATH = Path("corpus/Law.json")


def extract_candidate_texts():
    with open(BENCH_PATH, "r", encoding="utf-8") as f:
        bench = json.load(f)

    needed_cids = {c["chunk_id"] for q in bench for c in q.get("candidates", [])} | {
        cid for q in bench for cid in q["true"]
    }
    if CORPUS_PATH.exists():
        with open(CORPUS_PATH, "r", encoding="utf-8") as f:
            corpus = json.load(f)
        needed_cids |= {c["chunk_id"] for c in corpus}

    extracted_texts = {}
    if OUT_PATH.exists():
        try:
            with open(OUT_PATH, "r", encoding="utf-8") as f:
                existing = json.load(f)
            extracted_texts = {cid: existing[cid] for cid in needed_cids if cid in existing}
        except Exception:
            extracted_texts = {}

    missing_cids = needed_cids - set(extracted_texts.keys())
    print(f"Needed: {len(needed_cids)} | Reused: {len(extracted_texts)} | Missing: {len(missing_cids)}", flush=True)

    if missing_cids:
        t0 = time.time()
        with open(LAW_JSON_PATH, "r", encoding="utf-8") as f:
            in_target_chunk = False
            target_cid = None
            buf = []
            brace_depth = 0

            for line in f:
                if not in_target_chunk and '"chunk_id":' in line:
                    cid = line.split('"chunk_id":')[1].strip().strip('",')
                    if cid in missing_cids:
                        in_target_chunk = True
                        target_cid = cid
                        buf = ["{\n", line]
                        brace_depth = 1 + line.count("{") - line.count("}")
                    continue

                if in_target_chunk:
                    buf.append(line)
                    brace_depth += line.count("{") - line.count("}")
                    if brace_depth <= 0:
                        raw_str = "".join(buf).rstrip(",\n")
                        try:
                            chunk_obj = json.loads(raw_str)
                            extracted_texts[target_cid] = {
                                "text": chunk_obj.get("text", "").strip(),
                                "hierarchy_path": chunk_obj.get("hierarchy_path", []),
                            }
                        except Exception:
                            pass
                        in_target_chunk = False
                        target_cid = None
                        buf = []
                        brace_depth = 0

                        if len(extracted_texts) == len(needed_cids):
                            break

        print(f"Extracted {len(extracted_texts)} / {len(needed_cids)} in {time.time() - t0:.2f}s", flush=True)

    tmp = OUT_PATH.with_suffix(".json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(extracted_texts, f, ensure_ascii=False, indent=2)
    tmp.replace(OUT_PATH)


if __name__ == "__main__":
    extract_candidate_texts()
