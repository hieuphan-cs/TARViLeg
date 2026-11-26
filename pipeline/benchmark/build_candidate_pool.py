import json
import math
import random
import re
import sqlite3
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

try:
    from pipeline.eval.temporal_resolver import RuleBasedTemporalResolver
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parents[2]))
    from pipeline.eval.temporal_resolver import RuleBasedTemporalResolver

AMEND_PATH = Path("data/provision_amendments.json")
IN_PATH = Path("data/QA1_benchmark_step1.json")
OUT_BENCH = Path("data/TARViLeg_benchmark.json")
OUT_CORPUS = Path("data/retrieval_corpus.json")
CAND_TEXTS_PATH = Path("data/candidate_texts.json")

STOPWORDS = {
    "luật", "bộ", "nghị", "định", "thông", "tư", "quyết", "số", "về", "của", "và",
    "các", "những", "trong", "cho", "đối", "với", "tại", "theo", "ban", "hành",
    "quy", "sửa", "đổi", "bổ", "sung", "một", "điều", "khoản", "điểm", "năm",
    "ngày", "tháng", "chính", "phủ", "quốc", "hội", "thủ", "tướng", "trưởng",
    "hướng", "dẫn", "thi", "chi", "tiết", "trên", "địa", "bàn", "tỉnh", "thành", "phố",
    "việc", "thực", "hiện", "chế", "độ", "sách", "quản", "lý", "nhà", "nước",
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
    if exp and target_time >= exp[:10]:
        return False
    return True


def parse_year(date_str: str | None) -> int | None:
    if not date_str or len(date_str) < 4:
        return None
    try:
        return int(date_str[:4])
    except ValueError:
        return None


def make_chunk_record(row, dm: dict, ov: dict | None, ctype: str | None = None) -> dict:
    cid_val, did, art, cl_val, pt, ntype = row
    eff = (ov.get("effect_date") if ov else None) or dm.get("effect_date")
    exp = (ov.get("expire_date") if ov else None) or dm.get("expire_date")
    rec = {
        "chunk_id": cid_val,
        "doc_id": did,
        "doc_identity": dm.get("doc_identity"),
        "document_title": dm.get("document_title"),
        "document_type": dm.get("document_type"),
        "effect_date": eff,
        "expire_date": exp,
        "doc_effect_date": dm.get("effect_date"),
        "doc_expire_date": dm.get("expire_date"),
        "provision_amended": bool(ov),
        "amend_status": ov.get("amend_status") if ov else None,
        "article": art,
        "clause": cl_val,
        "point": pt,
        "node_type": ntype,
    }
    if ctype is not None:
        rec["candidate_type"] = ctype
    return rec


def get_eff_exp(cid: str, dm: dict, overrides: dict) -> tuple[str | None, str | None]:
    ov = overrides.get(cid)
    eff = (ov.get("effect_date") if ov else None) or dm.get("effect_date")
    exp = (ov.get("expire_date") if ov else None) or dm.get("expire_date")
    return eff, exp


def lexical_sim(q_toks: set[str], doc_toks: set[str], cand_row, dm: dict, token_idf: dict, exact_arts: set[int]) -> float:
    title_toks = set(extract_tokens(dm.get("document_title", "")))
    overlap = q_toks & (title_toks | doc_toks)
    score = sum(token_idf.get(t, 1.0) for t in overlap)
    if cand_row[2] in exact_arts:
        score += 1.5
    return score / math.sqrt(len(title_toks) + 4.0)


def build_candidate_pool():
    t0 = time.time()
    with open(IN_PATH, encoding="utf-8") as f:
        data = json.load(f)
    gold_samples = [x for x in data if x.get("in_corpus") is True and len(x.get("true", [])) > 0]
    print(f"Tổng số mẫu Gold Benchmark: {len(gold_samples)}", flush=True)

    if AMEND_PATH.exists():
        with open(AMEND_PATH, encoding="utf-8") as f:
            amend_data = json.load(f)
        overrides = amend_data.get("provision_overrides", {})
        doc_amend_graph = amend_data.get("doc_amendment_graph", {})
    else:
        overrides = {}
        doc_amend_graph = {}

    conn = sqlite3.connect("corpus/law_metadata.db")
    cur = conn.cursor()
    cur.execute(
        "SELECT doc_id, doc_identity, document_title, document_type, effect_date, expire_date, effect_status FROM documents"
    )
    all_docs = cur.fetchall()

    doc_meta = {}
    doc_tokens = {}
    token_to_docs = defaultdict(list)
    token_df = Counter()
    valid_docs_by_year = defaultdict(list)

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
        tok_list = list(dict.fromkeys(extract_tokens(title)))
        doc_tokens[did] = set(tok_list)
        for t in tok_list[:15]:
            token_to_docs[t].append(did)
            token_df[t] += 1
        y = parse_year(eff)
        if y and dtype in ("Luật", "Bộ luật", "Nghị định", "Thông tư") and not is_dead_without_exp and len(valid_docs_by_year[y]) < 150:
            valid_docs_by_year[y].append(did)

    n_docs = max(len(doc_meta), 1)
    token_idf = {t: math.log(1.0 + n_docs / (df + 1.0)) for t, df in token_df.items()}

    pinned_cids = []
    pinned_rows = {}
    if CAND_TEXTS_PATH.exists():
        with open(CAND_TEXTS_PATH, encoding="utf-8") as f:
            pinned_cids = list(json.load(f).keys())
        for i in range(0, len(pinned_cids), 5000):
            batch = pinned_cids[i : i + 5000]
            ph = ",".join(["?"] * len(batch))
            cur.execute(
                f"SELECT chunk_id, doc_id, article, clause, point, node_type FROM chunks WHERE chunk_id IN ({ph})",
                batch,
            )
            for row in cur.fetchall():
                pinned_rows[row[0]] = row
    pinned_set = set(pinned_cids)

    results = []
    corpus_map = {}
    all_true_cids = set()
    doc_valid_query_times = defaultdict(set)
    q_match_info = []
    role_priority = {
        "governing_provision": 0,
        "temporal_counterpart": 1,
        "intra_statute_neighbor": 2,
        "topical_provision": 3,
    }
    ctype_to_role = {
        "true": "governing_provision",
        "temporal_hard_negative": "temporal_counterpart",
        "lexical_negative": "intra_statute_neighbor",
        "semantic_negative": "topical_provision",
    }
    true_years_all = []
    sem_years_all = []
    temp_years_all = []

    fallback_resolver = RuleBasedTemporalResolver()
    for item in gold_samples:
        qid = item["id"]
        query = item["query"]
        target_time = item["target_time"]
        if item.get("temporal_resolver") and item.get("predicted_target_time"):
            pred_time = item["predicted_target_time"]
            pred_type = item.get("predicted_target_time_type", "query_time")
            resolver_name = item["temporal_resolver"]
        else:
            res_t = fallback_resolver.resolve(query, item.get("published_at"))
            pred_time = res_t["predicted_target_time"]
            pred_type = res_t["predicted_target_time_type"]
            resolver_name = res_t["resolver"]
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
                ov = overrides.get(row[0])
                eff, exp = get_eff_exp(row[0], dm, overrides)
                if not dm["dead_no_exp"] and is_valid_interval(target_time, eff, exp):
                    rec = make_chunk_record(row, dm, ov, "true")
                    true_cands.append(rec)
                    seen_cids.add(row[0])
                    if row[1] not in true_docs:
                        true_docs.append(row[1])
                    if row[2] is not None:
                        true_arts_by_doc[row[1]].add(row[2])
                    y = parse_year(eff)
                    if y:
                        true_years_all.append(y)

        if not true_cands:
            continue

        for c in true_cands:
            all_true_cids.add(c["chunk_id"])
            doc_valid_query_times[c["doc_id"]].add(target_time)

        exact_arts = list(dict.fromkeys(a for d in true_docs for a in true_arts_by_doc[d]))[:8]
        exact_arts_set = set(exact_arts)
        near_arts = list(dict.fromkeys([a + d for a in exact_arts[:4] for d in (-2, -1, 1, 2) if (a + d) > 0 and (a + d) not in exact_arts]))[:8]
        q_toks = set(extract_tokens(query))
        q_doc_toks = set()
        for td in true_docs:
            q_doc_toks |= doc_tokens.get(td, set())
        q_match_info.append((target_time, q_toks, q_doc_toks))

        # 1a. Provision-level Temporal Hard Negatives (superseded base chunks or amending chunks out-of-interval)
        prov_inv_rows = []
        related_docs = list(dict.fromkeys(true_docs + [ad for did in true_docs for ad in doc_amend_graph.get(did, [])]))
        for r_did in related_docs:
            if r_did not in doc_meta or doc_meta[r_did]["dead_no_exp"]:
                continue
            cur.execute(
                "SELECT chunk_id, doc_id, article, clause, point, node_type FROM chunks WHERE doc_id = ? LIMIT 80",
                (r_did,),
            )
            for row in cur.fetchall():
                if row[0] in seen_cids:
                    continue
                eff, exp = get_eff_exp(row[0], doc_meta[r_did], overrides)
                if not is_valid_interval(target_time, eff, exp):
                    if row[0] in overrides or (exact_arts_set and row[2] in exact_arts_set):
                        prov_inv_rows.append(row)

        # 1b. Counterpart Expired/Future Document Temporal Hard Negatives (IDF lexical + hierarchy scoring)
        inv_doc_scores = defaultdict(float)
        for did in true_docs:
            for t in doc_tokens.get(did, set()):
                w = token_idf.get(t, 1.0)
                for cand_did in token_to_docs.get(t, []):
                    cdm = doc_meta[cand_did]
                    if not cdm["dead_no_exp"] and not is_valid_interval(target_time, cdm["effect_date"], cdm["expire_date"]):
                        inv_doc_scores[cand_did] += w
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
            norm = max(math.sqrt(len(doc_tokens.get(cand_did, set())) + 3.0), 1.0)
            mult = 1.8 if cdm["document_type"] in true_types else (1.3 if cdm["document_type"] in CENTRAL_TYPES else 0.6)
            ranked_inv_docs.append((cand_did, (raw_s / norm) * mult))
        ranked_inv_docs.sort(key=lambda x: (x[1], x[0]), reverse=True)

        doc_inv_rows = []
        for old_did, _ in ranked_inv_docs[:20]:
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
            doc_inv_rows.extend(rows)

        inv_combined = []
        temp_seen = set(seen_cids)
        for r in prov_inv_rows:
            if r[0] not in temp_seen:
                temp_seen.add(r[0])
                sc = 10.0 + lexical_sim(q_toks, doc_tokens.get(r[1], set()), r, doc_meta[r[1]], token_idf, exact_arts_set)
                inv_combined.append((sc, r))
        for r in doc_inv_rows:
            if r[0] not in temp_seen:
                temp_seen.add(r[0])
                sc = lexical_sim(q_toks, doc_tokens.get(r[1], set()), r, doc_meta[r[1]], token_idf, exact_arts_set)
                inv_combined.append((sc, r))
        inv_combined.sort(key=lambda x: (x[1][0] in pinned_set, x[0], x[1][0]), reverse=True)

        temp_cands = []
        for _, r in inv_combined[:18]:
            dm = doc_meta[r[1]]
            ov = overrides.get(r[0])
            rec = make_chunk_record(r, dm, ov, "temporal_hard_negative")
            temp_cands.append(rec)
            seen_cids.add(r[0])
            y = parse_year(rec["effect_date"])
            if y:
                temp_years_all.append(y)

        # 2. Intra-Statute Lexical Negatives (same valid governing statute, uncited articles)
        lex_cands = []
        for did in true_docs[:4]:
            dm = doc_meta[did]
            used_arts = true_arts_by_doc[did]
            neighbor_arts = [
                a + d
                for a in sorted(used_arts)[:4]
                for d in (-3, -2, -1, 1, 2, 3, 4, 5)
                if (a + d) > 0 and (a + d) not in used_arts
            ]
            if neighbor_arts:
                ph = ",".join(["?"] * len(neighbor_arts[:10]))
                cur.execute(
                    f"SELECT chunk_id, doc_id, article, clause, point, node_type FROM chunks WHERE doc_id = ? AND article IN ({ph}) LIMIT 30",
                    [did] + neighbor_arts[:10],
                )
                lex_rows = sorted(cur.fetchall(), key=lambda r: (r[0] in pinned_set, r[0]), reverse=True)
                for r in lex_rows:
                    if r[0] not in seen_cids and r[2] not in used_arts:
                        ov = overrides.get(r[0])
                        eff, exp = get_eff_exp(r[0], dm, overrides)
                        if is_valid_interval(target_time, eff, exp):
                            lex_cands.append(make_chunk_record(r, dm, ov, "lexical_negative"))
                            seen_cids.add(r[0])
                            if len(lex_cands) >= 12:
                                break
            if len(lex_cands) >= 12:
                break

        # 3. Year-Stratified Valid Semantic Negatives (eliminates effect_date recency bias)
        q_true_years = [parse_year(c["effect_date"]) for c in true_cands if parse_year(c["effect_date"])]
        target_year = round(sum(q_true_years) / len(q_true_years)) if q_true_years else 2020

        val_doc_scores = defaultdict(float)
        for t in q_toks:
            w = token_idf.get(t, 1.0)
            for cand_did in token_to_docs.get(t, []):
                if cand_did not in true_docs:
                    cdm = doc_meta[cand_did]
                    if not cdm["dead_no_exp"] and is_valid_interval(target_time, cdm["effect_date"], cdm["expire_date"]):
                        val_doc_scores[cand_did] += w

        def year_aligned_score(cand_did: str, base_idf_score: float) -> float:
            cy = parse_year(doc_meta[cand_did]["effect_date"]) or 2000
            ydiff = abs(cy - target_year)
            year_factor = 1.0 / (1.0 + 0.65 * ydiff)
            norm = max(math.sqrt(len(doc_tokens.get(cand_did, set())) + 3.0), 1.0)
            return (base_idf_score / norm) * year_factor

        ranked_val = sorted(val_doc_scores.items(), key=lambda x: (year_aligned_score(x[0], x[1]), x[0]), reverse=True)
        sem_doc_ids = [did for did, _ in ranked_val[:25]]

        # Add year-matched fallback docs around target_year to prevent old-law drift
        for delta in (0, -1, 1, -2, 2, -3, 3):
            if len(sem_doc_ids) >= 30:
                break
            for fd in valid_docs_by_year.get(target_year + delta, []):
                if fd not in true_docs and fd not in sem_doc_ids and is_valid_interval(target_time, doc_meta[fd]["effect_date"], doc_meta[fd]["expire_date"]):
                    sem_doc_ids.append(fd)
                    if len(sem_doc_ids) >= 30:
                        break

        val_pool_rows = []
        for s_did in sem_doc_ids:
            dm = doc_meta[s_did]
            rows = []
            if exact_arts:
                ph = ",".join(["?"] * len(exact_arts))
                cur.execute(
                    f"SELECT chunk_id, doc_id, article, clause, point, node_type FROM chunks WHERE doc_id = ? AND article IN ({ph}) LIMIT 2",
                    [s_did] + exact_arts,
                )
                rows.extend(cur.fetchall())
            if len(rows) < 2:
                cur.execute(
                    "SELECT chunk_id, doc_id, article, clause, point, node_type FROM chunks WHERE doc_id = ? AND article > 1 LIMIT 2",
                    (s_did,),
                )
                rows.extend(cur.fetchall())
            for r in rows:
                if r[0] not in seen_cids:
                    eff, exp = get_eff_exp(r[0], dm, overrides)
                    if is_valid_interval(target_time, eff, exp):
                        sc = lexical_sim(q_toks, doc_tokens.get(r[1], set()), r, dm, token_idf, exact_arts_set)
                        cy = parse_year(eff) or target_year
                        aligned = (sc + 0.5) * math.exp(-0.4 * abs(cy - target_year))
                        val_pool_rows.append((aligned, r))

        val_pool_rows.sort(key=lambda x: (x[1][0] in pinned_set, x[0], x[1][0]), reverse=True)
        needed = 50 - (len(true_cands) + len(temp_cands) + len(lex_cands))
        sem_cands = []
        for _, r in val_pool_rows:
            if len(sem_cands) >= max(needed, 0):
                break
            if r[0] in seen_cids:
                continue
            dm = doc_meta[r[1]]
            ov = overrides.get(r[0])
            rec = make_chunk_record(r, dm, ov, "semantic_negative")
            sem_cands.append(rec)
            seen_cids.add(r[0])
            y = parse_year(rec["effect_date"])
            if y:
                sem_years_all.append(y)

        candidates = (true_cands + temp_cands + lex_cands + sem_cands)[:50]
        rng = random.Random(int(qid) if str(qid).isdigit() else hash(qid))
        rng.shuffle(candidates)

        for c in candidates:
            cid = c["chunk_id"]
            role = ctype_to_role.get(c.get("candidate_type"), "topical_provision")
            if cid not in corpus_map:
                corpus_entry = {k: v for k, v in c.items() if k != "candidate_type"}
                corpus_entry["corpus_role"] = role
                corpus_map[cid] = corpus_entry
            elif role_priority[role] < role_priority[corpus_map[cid]["corpus_role"]]:
                corpus_map[cid]["corpus_role"] = role

        true_provisions = [{k: v for k, v in c.items() if k != "candidate_type"} for c in true_cands]
        results.append({
            "id": qid,
            "query": query,
            "original_question": item.get("original_question", query),
            "published_at": item.get("published_at"),
            "target_time": target_time,
            "predicted_target_time": pred_time,
            "target_time_type": item.get("target_time_type", "query_time"),
            "predicted_target_time_type": pred_type,
            "temporal_resolver": resolver_name,
            "answer": item["answer"],
            "true_count": len(true_cands),
            "true": [c["chunk_id"] for c in true_cands],
            "true_provisions": true_provisions,
        })

    if pinned_cids:
        final_corpus_map = {}
        for cid in pinned_cids:
            if cid in corpus_map:
                final_corpus_map[cid] = corpus_map[cid]
                continue
            row = pinned_rows.get(cid)
            if not row or row[1] not in doc_meta:
                continue
            did = row[1]
            dm = doc_meta[did]
            ov = overrides.get(cid)
            rec = make_chunk_record(row, dm, ov)
            eff, exp = get_eff_exp(cid, dm, overrides)
            if cid in all_true_cids:
                role = "governing_provision"
            elif did in doc_valid_query_times and any(is_valid_interval(qt, eff, exp) for qt in doc_valid_query_times[did]):
                role = "intra_statute_neighbor"
            else:
                dtoks = doc_tokens.get(did, set())
                best_qt = max(
                    q_match_info,
                    key=lambda qi: (len(dtoks & qi[1]) + 0.5 * len(dtoks & qi[2]), qi[0]),
                )[0] if q_match_info else "2026-01-01"
                role = "temporal_counterpart" if not is_valid_interval(best_qt, eff, exp) else "topical_provision"
            rec["corpus_role"] = role
            final_corpus_map[cid] = rec
        corpus_list = list(final_corpus_map.values())
    else:
        corpus_list = list(corpus_map.values())

    tmp_b = OUT_BENCH.with_suffix(".json.tmp")
    with open(tmp_b, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    tmp_b.replace(OUT_BENCH)

    tmp_c = OUT_CORPUS.with_suffix(".json.tmp")
    with open(tmp_c, "w", encoding="utf-8") as f:
        json.dump(corpus_list, f, ensure_ascii=False, indent=2)
    tmp_c.replace(OUT_CORPUS)

    role_counts = {}
    unique_docs = set()
    for c in corpus_list:
        r = c.get("corpus_role", "topical_provision")
        role_counts[r] = role_counts.get(r, 0) + 1
        if c.get("doc_id") is not None:
            unique_docs.add(c["doc_id"])

    mean_ty = sum(true_years_all) / len(true_years_all) if true_years_all else 0.0
    mean_sy = sum(sem_years_all) / len(sem_years_all) if sem_years_all else 0.0
    mean_tny = sum(temp_years_all) / len(temp_years_all) if temp_years_all else 0.0
    print(
        f"Hoàn tất Benchmark & Shared Corpus ({len(results)} queries | {len(corpus_list)} unique chunks | {len(unique_docs)} docs) trong {time.time() - t0:.2f}s\n"
        f"Corpus roles -> {role_counts}\n"
        f"Mean effect_date year -> true: {mean_ty:.2f} | semantic_neg: {mean_sy:.2f} | temp_neg: {mean_tny:.2f}",
        flush=True,
    )


if __name__ == "__main__":
    build_candidate_pool()
