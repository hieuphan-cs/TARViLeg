import gzip
import json
import os
import sqlite3
import sys
import time
from pathlib import Path

try:
    from pipeline.eval.temporal_resolver import RuleBasedTemporalResolver
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parents[2]))
    from pipeline.eval.temporal_resolver import RuleBasedTemporalResolver

AMEND_PATH = Path("data/provision_amendments.json")
STEP1_PATH = Path("data/QA1_benchmark_step1.json")
DB_PATH = Path("corpus/law_metadata.db")
LAW_JSON_PATH = Path("corpus/Law.json")

OUT_BENCH = Path("data/TARViLeg_benchmark.json")
BUNDLE_DIR = Path("data/colab_bundle")


def is_valid_interval(target_time: str, eff: str | None, exp: str | None, dead_no_exp: bool = False) -> bool:
    if dead_no_exp or not target_time or not eff:
        return False
    if target_time < eff[:10]:
        return False
    if exp and target_time >= exp[:10]:
        return False
    return True


def normalize_doc_dates(ident: str, eff: str | None, exp: str | None, status: str | None):
    if ident == "41/2024/QH15":
        exp = None
        status = "Còn hiệu lực"
    elif status in ("Còn hiệu lực", "Hết hiệu lực một phần"):
        exp = None
    dead_no_exp = (not eff) or (status in ("Hết hiệu lực toàn bộ", "Ngưng hiệu lực", "Không còn phù hợp") and not exp)
    return eff, exp, dead_no_exp


def build_full_corpus_bundle():
    t0 = time.time()
    BUNDLE_DIR.mkdir(parents=True, exist_ok=True)

    with open(STEP1_PATH, "r", encoding="utf-8") as f:
        step1_data = json.load(f)

    if AMEND_PATH.exists():
        with open(AMEND_PATH, "r", encoding="utf-8") as f:
            amend_json = json.load(f)
        overrides = amend_json.get("provision_overrides", {})
        amended_doc_ids = set(amend_json.get("doc_amendment_graph", {}).keys())
        for edge_list in amend_json.get("doc_amendment_graph", {}).values():
            amended_doc_ids.update(edge_list)
        for ov_info in overrides.values():
            for am_info in ov_info.get("amended_by", []):
                if am_info.get("doc_id"):
                    amended_doc_ids.add(am_info["doc_id"])
    else:
        overrides = {}
        amended_doc_ids = set()

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "SELECT doc_id, doc_identity, document_title, document_type, effect_date, expire_date, effect_status FROM documents"
    )
    docs_list = []
    doc_by_id = {}
    doc_idx_map = {}
    for did, ident, title, dtype, eff, exp, status in cur.fetchall():
        eff, exp, dead_no_exp = normalize_doc_dates(ident or "", eff, exp, status)
        idx = len(docs_list)
        doc_idx_map[did] = idx
        d_obj = {
            "doc_id": did,
            "doc_identity": ident or "",
            "document_title": title or "",
            "document_type": dtype or "",
            "effect_date": eff,
            "expire_date": exp,
            "dead_no_exp": dead_no_exp,
        }
        doc_by_id[did] = d_obj
        docs_list.append([
            did,
            ident or "",
            title or "",
            dtype or "",
            eff,
            exp,
            1 if dead_no_exp else 0,
        ])

    print(f"Loaded {len(docs_list)} documents from SQLite in {time.time() - t0:.2f}s.", flush=True)

    cur.execute("SELECT chunk_id, doc_id, article, clause, point, node_type FROM chunks")
    chunk_meta_db = {}
    for cid, did, art, cl, pt, ntype in cur.fetchall():
        chunk_meta_db[cid] = (did, art, cl, pt, ntype)
        if cid in overrides:
            amended_doc_ids.add(did)
    print(f"Loaded {len(chunk_meta_db)} chunk rows from SQLite in {time.time() - t0:.2f}s.", flush=True)
    conn.close()

    # Build clean TARViLeg_benchmark.json with ALL valid ground-truth provisions (no [:15] cap)
    bench_records = []
    all_true_cids = set()
    fallback_resolver = RuleBasedTemporalResolver()
    for item in step1_data:
        if not item.get("in_corpus") or not item.get("true"):
            continue
        target_time = item["target_time"]
        true_ids = []
        true_provs = []
        for cid in item["true"]:
            meta = chunk_meta_db.get(cid)
            if not meta:
                continue
            did, art, cl, pt, ntype = meta
            dm = doc_by_id.get(did)
            if not dm:
                continue
            ov = overrides.get(cid)
            eff = (ov.get("effect_date") if ov else None) or dm["effect_date"]
            exp = (ov.get("expire_date") if ov else None) or dm["expire_date"]
            if not is_valid_interval(target_time, eff, exp, dm["dead_no_exp"]):
                continue
            true_ids.append(cid)
            all_true_cids.add(cid)
            true_provs.append({
                "chunk_id": cid,
                "doc_id": did,
                "doc_identity": dm["doc_identity"],
                "document_title": dm["document_title"],
                "document_type": dm["document_type"],
                "effect_date": eff,
                "expire_date": exp,
                "doc_effect_date": dm["effect_date"],
                "doc_expire_date": dm["expire_date"],
                "dead_no_exp": dm["dead_no_exp"],
                "provision_amended": bool(ov),
                "amend_status": ov.get("amend_status") if ov else None,
                "article": art,
                "clause": cl,
                "point": pt,
                "node_type": ntype,
            })
        if not true_ids:
            continue
        is_amend_sens = any(
            (p["doc_id"] in amended_doc_ids) or p["provision_amended"] for p in true_provs
        )
        if item.get("temporal_resolver") and item.get("predicted_target_time"):
            pred_t = item["predicted_target_time"]
            pred_type = item.get("predicted_target_time_type", "query_time")
            resolver_name = item["temporal_resolver"]
        else:
            res_t = fallback_resolver.resolve(item["query"], item.get("published_at"))
            pred_t = res_t["predicted_target_time"]
            pred_type = res_t["predicted_target_time_type"]
            resolver_name = res_t["resolver"]

        bench_records.append({
            "id": str(item["id"]),
            "query": item["query"],
            "original_question": item.get("original_question", item["query"]),
            "domain": item.get("domain", "Lĩnh vực khác"),
            "published_at": item.get("published_at"),
            "target_time": target_time,
            "predicted_target_time": pred_t,
            "target_time_type": item.get("target_time_type", "query_time"),
            "predicted_target_time_type": pred_type,
            "temporal_resolver": resolver_name,
            "stage1_construction_time": item.get("stage1_construction_time") or item.get("stage1_predicted_time"),
            "stage1_construction_type": item.get("stage1_construction_type") or item.get("stage1_predicted_type"),
            "event_fallback_to_pub": bool(item.get("event_fallback_to_pub", False)),
            "leak_level": item.get("leak_level", "unknown"),
            "has_iso_artifact": bool(item.get("has_iso_artifact", False)),
            "amendment_sensitive": is_amend_sens,
            "answer": item["answer"],
            "true_count": len(true_ids),
            "true": true_ids,
            "true_provisions": true_provs,
        })

    for out_p in (OUT_BENCH, BUNDLE_DIR / "TARViLeg_benchmark.json"):
        tmp = out_p.with_suffix(".json.tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(bench_records, f, ensure_ascii=False, indent=2)
        tmp.replace(out_p)

    n_qt = sum(1 for x in bench_records if x["target_time_type"] != "event_time")
    n_et = sum(1 for x in bench_records if x["target_time_type"] == "event_time")
    n_am = sum(1 for x in bench_records if x["amendment_sensitive"])
    n_cf = sum(1 for x in bench_records if x["leak_level"] in ("strict_free", "no_docnum_no_art"))
    print(
        f"Saved TARViLeg_benchmark.json: {len(bench_records)} queries "
        f"(query_time={n_qt}, event_time={n_et}, amendment_sensitive={n_am}, no_docnum_no_art={n_cf}), "
        f"{len(all_true_cids)} unique true chunks.",
        flush=True,
    )

    docs_out = BUNDLE_DIR / "docs_meta.json.gz"
    chunks_out = BUNDLE_DIR / "chunks_3M.jsonl.gz"
    if os.environ.get("TARVILEG_BENCH_ONLY") == "1" and docs_out.exists() and chunks_out.exists():
        print("TARVILEG_BENCH_ONLY=1: skipped rebuilding existing docs_meta.json.gz and chunks_3M.jsonl.gz.", flush=True)
        return

    docs_out = BUNDLE_DIR / "docs_meta.json.gz"
    docs_tmp = BUNDLE_DIR / "docs_meta.json.gz.tmp"
    with gzip.open(docs_tmp, "wt", encoding="utf-8", compresslevel=6) as f:
        json.dump(docs_list, f, ensure_ascii=False)
    docs_tmp.replace(docs_out)

    # Stream corpus/Law.json and export all 3.12M chunks compactly
    chunks_out = BUNDLE_DIR / "chunks_3M.jsonl.gz"
    chunks_tmp = BUNDLE_DIR / "chunks_3M.jsonl.gz.tmp"

    exported_chunks = 0
    exported_docs = 0
    found_true = set()
    in_obj = False
    buf = []

    with open(LAW_JSON_PATH, "r", encoding="utf-8") as fin, gzip.open(
        chunks_tmp, "wt", encoding="utf-8", compresslevel=3
    ) as fout:
        for line in fin:
            if not in_obj:
                if line.rstrip("\r\n") == "  {":
                    in_obj = True
                    buf = [line]
            else:
                buf.append(line)
                if line.rstrip("\r\n") in ("  },", "  }"):
                    raw = "".join(buf).rstrip(",\r\n ")
                    in_obj = False
                    buf = []
                    doc_obj = json.loads(raw)
                    did = doc_obj["document_id"]
                    didx = doc_idx_map.get(did)
                    if didx is None:
                        continue
                    dm = doc_by_id[did]
                    exported_docs += 1
                    for ch in doc_obj.get("chunks", []):
                        cid = ch["chunk_id"]
                        meta = chunk_meta_db.get(cid)
                        art, cl, pt = (meta[1], meta[2], meta[3]) if meta else (None, None, None)
                        ov = overrides.get(cid)
                        eff = (ov.get("effect_date") if ov else None) or dm["effect_date"]
                        exp = (ov.get("expire_date") if ov else None) or dm["expire_date"]
                        loc_parts = []
                        if art is not None:
                            loc_parts.append(f"Điều {art}")
                        if cl is not None:
                            loc_parts.append(f"khoản {cl}")
                        if pt:
                            loc_parts.append(f"điểm {pt}")
                        loc = " ".join(loc_parts)
                        h_path = " ".join(ch.get("hierarchy_path", [])[1:])
                        body = ch.get("text", "")
                        tail = f"{loc} {h_path} {body}".strip()
                        fout.write(json.dumps([cid, didx, eff, exp, tail], ensure_ascii=False) + "\n")
                        exported_chunks += 1
                        if cid in all_true_cids:
                            found_true.add(cid)
                    if exported_docs % 20000 == 0:
                        print(f"  Streamed {exported_docs} docs | {exported_chunks} chunks ({time.time() - t0:.1f}s)...", flush=True)

    chunks_tmp.replace(chunks_out)
    missing_true = all_true_cids - found_true
    print(
        f"Exported Full Corpus Bundle in {time.time() - t0:.2f}s:\n"
        f"  Docs: {exported_docs} | Chunks: {exported_chunks} | Ground-truth coverage: {len(found_true)}/{len(all_true_cids)} "
        f"(missing: {len(missing_true)})\n"
        f"  Sizes: benchmark={(BUNDLE_DIR / 'TARViLeg_benchmark.json').stat().st_size / 1e6:.2f} MB | "
        f"docs={docs_out.stat().st_size / 1e6:.2f} MB | chunks_3M={chunks_out.stat().st_size / 1e6:.2f} MB",
        flush=True,
    )


if __name__ == "__main__":
    build_full_corpus_bundle()
