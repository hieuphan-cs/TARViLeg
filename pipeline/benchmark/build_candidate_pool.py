import json
import math
import os
import random
import re
import sqlite3
import time
from collections import Counter, defaultdict
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import numpy as np
import torch
from sentence_transformers import SentenceTransformer

LOCAL_MODEL_PATH = r"D:\TARViLeg\corpus\.cache\huggingface\hub\models--BAAI--bge-m3\snapshots\5617a9f61b028005a4858fdac845db406aefb181"

STOPWORDS = {
    "luật", "bộ", "nghị", "định", "thông", "tư", "quyết", "số", "về", "của", "và",
    "các", "những", "trong", "cho", "đối", "với", "tại", "theo", "ban", "hành",
    "quy", "sửa", "đổi", "bổ", "sung", "một", "điều", "khoản", "điểm", "năm",
    "ngày", "tháng", "chính", "phủ", "quốc", "hội", "thủ", "tướng", "trưởng",
    "hướng", "dẫn", "thi", "chi", "tiết", "trên", "địa", "bàn", "tỉnh", "thành", "phố",
    "việc", "Thực", "hiện", "chế", "độ", "chính", "sách", "quản", "lý", "nhà", "nước"
}

CENTRAL_TYPES = {"Luật", "Bộ luật", "Nghị định", "Thông tư", "Pháp lệnh", "Thông tư liên tịch"}


def extract_tokens(text: str) -> list[str]:
    if not text:
        return []
    words = re.findall(r"\w+", text.lower())
    return [w for w in words if len(w) > 2 and not w.isdigit() and w not in STOPWORDS]


def is_valid_interval(target_time: str, eff: str | None, exp: str | None) -> bool:
    if not target_time or not eff:
        return False
    if target_time < eff[:10]:
        return False
    if exp and target_time > exp[:10]:
        return False
    return True


def init_bge_model():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = SentenceTransformer(LOCAL_MODEL_PATH, device=device)
    if device == "cuda":
        model = model.half()
    return model


def make_cand_dict(row, dm: dict, ctype: str) -> dict:
    cid_val, did, art, cl_val, pt, ntype = row
    return {
        "chunk_id": cid_val,
        "doc_identity": dm.get("doc_identity"),
        "document_title": dm.get("document_title"),
        "effect_date": dm.get("effect_date"),
        "expire_date": dm.get("expire_date"),
        "article": art,
        "clause": cl_val,
        "point": pt,
        "node_type": ntype,
        "candidate_type": ctype,
    }


def build_candidate_pool():
    in_path = Path("data/QA1_benchmark_step1.json")
    out_path = Path("data/TARViLeg_benchmark.json")

    with open(in_path, encoding="utf-8") as f:
        data = json.load(f)
    gold_samples = [x for x in data if x.get("in_corpus") is True and len(x.get("true", [])) > 0]
    print(f"Tổng số mẫu Gold Benchmark: {len(gold_samples)}", flush=True)

    conn = sqlite3.connect("corpus/law_metadata.db")
    cur = conn.cursor()
    t0 = time.time()

    cur.execute(
        "SELECT doc_id, doc_identity, document_title, document_type, effect_date, expire_date, effect_status FROM documents"
    )
    all_docs = cur.fetchall()

    doc_meta = {}
    doc_tokens = {}
    token_to_docs = defaultdict(list)
    token_df = Counter()
    fallback_valid_docs = []

    for did, ident, title, dtype, eff, exp, status in all_docs:
        if status in ("Còn hiệu lực", "Hết hiệu lực một phần") or ident == "41/2024/QH15":
            exp = None
            if ident == "41/2024/QH15":
                status = "Còn hiệu lực"
        if not eff:
            continue
        is_dead_without_exp = status in ("Hết hiệu lực toàn bộ", "Ngưng hiệu lực", "Không còn phù hợp") and not exp
        d_obj = {
            "doc_id": did,
            "doc_identity": ident,
            "document_title": title or "",
            "document_type": dtype or "",
            "effect_date": eff,
            "expire_date": exp,
            "effect_status": status,
            "dead_no_exp": is_dead_without_exp,
        }
        doc_meta[did] = d_obj
        toks = set(extract_tokens(title))
        doc_tokens[did] = toks
        for t in list(toks)[:15]:
            token_to_docs[t].append(did)
            token_df[t] += 1
        if dtype in ("Luật", "Bộ luật", "Nghị định") and exp is None and not is_dead_without_exp and len(fallback_valid_docs) < 200:
            fallback_valid_docs.append(did)

    n_docs = max(len(doc_meta), 1)
    token_idf = {t: math.log(1.0 + n_docs / (df + 1.0)) for t, df in token_df.items()}

    prepared = []
    unique_queries = set()
    unique_desc = {}

    for item in gold_samples:
        qid = item["id"]
        query = item["query"]
        target_time = item["target_time"]
        raw_true_ids = item["true"]

        true_cands = []
        seen_cids = set()
        true_docs = []
        true_arts_by_doc = defaultdict(set)

        for cid in raw_true_ids[:15]:
            cur.execute(
                "SELECT chunk_id, doc_id, article, clause, point, node_type FROM chunks WHERE chunk_id = ?",
                (cid,),
            )
            row = cur.fetchone()
            if row and row[1] in doc_meta:
                dm = doc_meta[row[1]]
                if not dm["dead_no_exp"] and is_valid_interval(target_time, dm["effect_date"], dm["expire_date"]):
                    true_cands.append(make_cand_dict(row, dm, "true"))
                    seen_cids.add(row[0])
                    if row[1] not in true_docs:
                        true_docs.append(row[1])
                    if row[2] is not None:
                        true_arts_by_doc[row[1]].add(row[2])

        if not true_cands:
            continue

        # 1. Gather Temporal Hard Negative candidate pool (expired or not-yet-effective counterpart laws)
        inv_doc_scores = defaultdict(float)
        target_arts = []
        for did in true_docs:
            dm = doc_meta[did]
            d_toks = doc_tokens.get(did, set())
            target_arts.extend(list(true_arts_by_doc[did]))
            for t in d_toks:
                w = token_idf.get(t, 1.0)
                for cand_did in token_to_docs.get(t, []):
                    cdm = doc_meta[cand_did]
                    if not cdm["dead_no_exp"] and not is_valid_interval(target_time, cdm["effect_date"], cdm["expire_date"]):
                        inv_doc_scores[cand_did] += w

        q_toks = set(extract_tokens(query))
        for t in q_toks:
            w = 0.6 * token_idf.get(t, 1.0)
            for cand_did in token_to_docs.get(t, []):
                cdm = doc_meta[cand_did]
                if not cdm["dead_no_exp"] and not is_valid_interval(target_time, cdm["effect_date"], cdm["expire_date"]):
                    inv_doc_scores[cand_did] += w

        true_types = {doc_meta[d]["document_type"] for d in true_docs}
        ranked_inv_docs = []
        for cand_did, raw_s in inv_doc_scores.items():
            cdm = doc_meta[cand_did]
            c_toks = doc_tokens.get(cand_did, set())
            norm = max(math.sqrt(len(c_toks) + 3.0), 1.0)
            mult = 1.8 if cdm["document_type"] in true_types else (1.3 if cdm["document_type"] in CENTRAL_TYPES else 0.6)
            ranked_inv_docs.append((cand_did, (raw_s / norm) * mult))

        ranked_inv_docs.sort(key=lambda x: x[1], reverse=True)
        top_inv_docs = [did for did, _ in ranked_inv_docs[:20]]

        exact_arts = list(dict.fromkeys(target_arts))[:8]
        near_arts = list(dict.fromkeys([a + d for a in exact_arts[:4] for d in (-2, -1, 1, 2) if (a + d) > 0 and (a + d) not in exact_arts]))[:8]

        inv_pool_rows = []
        for old_did in top_inv_docs:
            rows = []
            if exact_arts:
                ph = ",".join(["?"] * len(exact_arts))
                cur.execute(
                    f"SELECT chunk_id, doc_id, article, clause, point, node_type FROM chunks WHERE doc_id = ? AND article IN ({ph}) LIMIT 6",
                    [old_did] + exact_arts,
                )
                rows.extend(cur.fetchall())
            if len(rows) < 4 and near_arts:
                ph = ",".join(["?"] * len(near_arts))
                cur.execute(
                    f"SELECT chunk_id, doc_id, article, clause, point, node_type FROM chunks WHERE doc_id = ? AND article IN ({ph}) LIMIT 4",
                    [old_did] + near_arts,
                )
                rows.extend(cur.fetchall())
            if not rows:
                cur.execute(
                    "SELECT chunk_id, doc_id, article, clause, point, node_type FROM chunks WHERE doc_id = ? AND article > 2 LIMIT 4",
                    (old_did,),
                )
                rows.extend(cur.fetchall())
            for r in rows:
                if r[0] not in seen_cids:
                    inv_pool_rows.append(r)
                    seen_cids.add(r[0])

        # 2. Gather Lexical Negative candidates (same valid document, different articles)
        lex_cands = []
        for did in true_docs[:4]:
            dm = doc_meta[did]
            used_arts = true_arts_by_doc[did]
            neighbor_arts = [
                a + d
                for a in list(used_arts)[:4]
                for d in (-3, -2, -1, 1, 2, 3, 4, 5)
                if (a + d) > 0 and (a + d) not in used_arts
            ]
            if neighbor_arts:
                ph = ",".join(["?"] * len(neighbor_arts[:10]))
                cur.execute(
                    f"SELECT chunk_id, doc_id, article, clause, point, node_type FROM chunks WHERE doc_id = ? AND article IN ({ph}) LIMIT 10",
                    [did] + neighbor_arts[:10],
                )
                for r in cur.fetchall():
                    if r[0] not in seen_cids and r[2] not in used_arts:
                        lex_cands.append(make_cand_dict(r, dm, "lexical_negative"))
                        seen_cids.add(r[0])
                        if len(lex_cands) >= 12:
                            break
            if len(lex_cands) >= 12:
                break

        # 3. Gather Semantic Negative candidate pool (temporally valid other documents)
        val_doc_scores = defaultdict(float)
        for t in q_toks:
            w = token_idf.get(t, 1.0)
            for cand_did in token_to_docs.get(t, []):
                if cand_did not in true_docs:
                    cdm = doc_meta[cand_did]
                    if not cdm["dead_no_exp"] and is_valid_interval(target_time, cdm["effect_date"], cdm["expire_date"]):
                        val_doc_scores[cand_did] += w

        ranked_val_docs = sorted(val_doc_scores.items(), key=lambda x: x[1], reverse=True)
        sem_doc_ids = [did for did, _ in ranked_val_docs[:20]]
        if len(sem_doc_ids) < 10:
            for fd in fallback_valid_docs:
                if fd not in true_docs and is_valid_interval(target_time, doc_meta[fd]["effect_date"], doc_meta[fd]["expire_date"]):
                    sem_doc_ids.append(fd)
                    if len(sem_doc_ids) >= 20:
                        break

        val_pool_rows = []
        for s_did in sem_doc_ids[:20]:
            rows = []
            if exact_arts:
                ph = ",".join(["?"] * len(exact_arts))
                cur.execute(
                    f"SELECT chunk_id, doc_id, article, clause, point, node_type FROM chunks WHERE doc_id = ? AND article IN ({ph}) LIMIT 3",
                    [s_did] + exact_arts,
                )
                rows.extend(cur.fetchall())
            if len(rows) < 4:
                cur.execute(
                    "SELECT chunk_id, doc_id, article, clause, point, node_type FROM chunks WHERE doc_id = ? AND article > 1 LIMIT 4",
                    (s_did,),
                )
                rows.extend(cur.fetchall())
            for r in rows:
                if r[0] not in seen_cids:
                    val_pool_rows.append(r)
                    seen_cids.add(r[0])

        unique_queries.add(query)
        for r in inv_pool_rows + val_pool_rows:
            cid_val = r[0]
            if cid_val not in unique_desc:
                unique_desc[cid_val] = f"{doc_meta[r[1]]['document_title']} Điều {r[2] or ''} Khoản {r[3] or ''}".strip()

        prepared.append({
            "item": item,
            "true_cands": true_cands,
            "lex_cands": lex_cands,
            "inv_pool_rows": inv_pool_rows,
            "val_pool_rows": val_pool_rows,
            "exact_arts": set(exact_arts),
        })

    print(f"SQLite candidate gathering xong trong {time.time() - t0:.2f}s. Đang mã hóa BGE-M3...", flush=True)
    model = init_bge_model()

    q_list = list(unique_queries)
    with torch.inference_mode():
        q_embs = model.encode(q_list, batch_size=32, normalize_embeddings=True, show_progress_bar=False)
    q_emb_map = {q: emb for q, emb in zip(q_list, q_embs)}

    cid_list = list(unique_desc.keys())
    desc_list = [unique_desc[cid] for cid in cid_list]
    with torch.inference_mode():
        c_embs = model.encode(desc_list, batch_size=64, normalize_embeddings=True, show_progress_bar=False)
    c_emb_map = {cid: emb for cid, emb in zip(cid_list, c_embs)}

    results = []
    for p in prepared:
        item = p["item"]
        qid = item["id"]
        query = item["query"]
        target_time = item["target_time"]
        q_emb = q_emb_map[query]
        exact_arts = p["exact_arts"]

        candidates = list(p["true_cands"])
        true_ids = [c["chunk_id"] for c in candidates]

        # Select top 18 hardest Temporal Hard Negatives
        inv_rows = p["inv_pool_rows"]
        if inv_rows:
            inv_mat = np.array([c_emb_map[r[0]] for r in inv_rows])
            sims = inv_mat @ q_emb
            for i, r in enumerate(inv_rows):
                if r[2] in exact_arts:
                    sims[i] += 0.08
            top_idx = np.argsort(-sims)[:18]
            for i in top_idx:
                r = inv_rows[int(i)]
                candidates.append(make_cand_dict(r, doc_meta[r[1]], "temporal_hard_negative"))

        # Add Lexical Negatives (up to 12)
        candidates.extend(p["lex_cands"][:12])

        # Fill remaining up to 50 with top Semantic Negatives
        needed = 50 - len(candidates)
        val_rows = p["val_pool_rows"]
        if needed > 0 and val_rows:
            val_mat = np.array([c_emb_map[r[0]] for r in val_rows])
            sims = val_mat @ q_emb
            top_idx = np.argsort(-sims)[:needed]
            for i in top_idx:
                r = val_rows[int(i)]
                candidates.append(make_cand_dict(r, doc_meta[r[1]], "semantic_negative"))

        candidates = candidates[:50]
        rng = random.Random(int(qid) if str(qid).isdigit() else hash(qid))
        rng.shuffle(candidates)

        results.append({
            "id": qid,
            "query": query,
            "original_question": item.get("original_question", query),
            "target_time": target_time,
            "predicted_target_time": item.get("predicted_target_time", target_time),
            "answer": item["answer"],
            "candidates_count": len(candidates),
            "candidates": candidates,
            "true": true_ids,
        })

    tmp_path = out_path.with_suffix(".json.tmp")
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    tmp_path.replace(out_path)
    print(f"Hoàn tất xây dựng Candidate Pool: {len(results)} mẫu tại {out_path} trong {time.time() - t0:.2f}s", flush=True)


if __name__ == "__main__":
    build_candidate_pool()
