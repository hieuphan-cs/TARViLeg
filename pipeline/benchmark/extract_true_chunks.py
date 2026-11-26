import json
import os
import re
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

try:
    from pipeline.eval.temporal_resolver import RuleBasedTemporalResolver
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parents[2]))
    from pipeline.eval.temporal_resolver import RuleBasedTemporalResolver

AMEND_PATH = Path("data/provision_amendments.json")

conn = sqlite3.connect("corpus/law_metadata.db")
cur = conn.cursor()

cur.execute(
    "SELECT doc_id, doc_identity, document_title, document_type, issue_date, effect_date, expire_date, effect_status FROM documents"
)
all_docs = cur.fetchall()

docs_by_id = {}
identity_map = defaultdict(list)
laws_by_type = defaultdict(list)

for r in all_docs:
    did, ident, title, dtype, iss, eff, exp, status = r
    if status in ("Còn hiệu lực", "Hết hiệu lực một phần") or ident == "41/2024/QH15":
        exp = None
        if ident == "41/2024/QH15":
            status = "Còn hiệu lực"
    doc_obj = {
        "doc_id": did,
        "doc_identity": ident,
        "document_title": title,
        "document_type": dtype,
        "issue_date": iss,
        "effect_date": eff,
        "expire_date": exp,
        "effect_status": status,
    }
    docs_by_id[did] = doc_obj
    if ident:
        norm_ident = ident.strip().lower()
        identity_map[norm_ident].append(doc_obj)
        clean_ident = re.sub(
            r"^(?:(?:bộ\s+luật|luật|nghị\s+định|thông\s+tư(?:\s+liên\s+tịch)?|quyết\s+định|nghị\s+quyết|chỉ\s+thị|pháp\s+lệnh)\s+)?(?:số[:\s]+)?",
            "",
            norm_ident,
        ).strip()
        if clean_ident and clean_ident != norm_ident:
            identity_map[clean_ident].append(doc_obj)
    if dtype:
        laws_by_type[dtype].append(doc_obj)

if AMEND_PATH.exists():
    with open(AMEND_PATH, encoding="utf-8") as f:
        AMEND_DATA = json.load(f)
    PROVISION_OVERRIDES = AMEND_DATA.get("provision_overrides", {})
    ARTICLE_CHAINS = AMEND_DATA.get("article_amendment_chains", {})
else:
    PROVISION_OVERRIDES = {}
    ARTICLE_CHAINS = {}

ABBR_MAP = {
    r"\bBHXH\b": "Bảo hiểm xã hội",
    r"\bBHYT\b": "Bảo hiểm y tế",
    r"\bBHTN\b": "Bảo hiểm thất nghiệp",
    r"\bBHTNLĐ\b": "Bảo hiểm tai nạn lao động",
    r"\bVBQPPL\b": "Văn bản quy phạm pháp luật",
    r"\bGTGT\b": "giá trị gia tăng",
    r"\bTNCN\b": "thu nhập cá nhân",
    r"\bTNDN\b": "thu nhập doanh nghiệp",
}

STOP_WORDS = [
    "quy định", "đã quy định", "sửa đổi", "bổ sung", "ngày", "thì", "được", "có",
    "hiệu lực", "hướng dẫn", "áp dụng", "về", "của", "này", "thuộc", "cho",
    "trên", "đối với", "tại", "theo", "như sau", "do", "ban hành",
]


def preprocess_text(text: str) -> str:
    if not text:
        return ""
    res = re.sub(r"\s+", " ", text).strip()
    for pattern, repl in ABBR_MAP.items():
        res = re.sub(pattern, repl, res, flags=re.IGNORECASE)
    return res


def normalize_date_str(raw_date: str | None, fallback_iso: str) -> str:
    if not raw_date:
        return fallback_iso
    s = str(raw_date).strip()
    m_iso = re.match(r"^(\d{4}-\d{2}-\d{2})", s)
    if m_iso:
        return m_iso.group(1)
    m_dmy = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", s)
    if m_dmy:
        d, m, y = int(m_dmy.group(1)), int(m_dmy.group(2)), int(m_dmy.group(3))
        return f"{y:04d}-{m:02d}-{d:02d}"
    m_my = re.match(r"^(\d{1,2})/(\d{4})$", s)
    if m_my:
        m, y = int(m_my.group(1)), int(m_my.group(2))
        ym = f"{y:04d}-{m:02d}"
        return fallback_iso if fallback_iso.startswith(ym) else f"{ym}-15"
    m_y = re.match(r"^(\d{4})$", s)
    if m_y:
        y = m_y.group(1)
        return fallback_iso if fallback_iso.startswith(y) else f"{y}-07-01"
    return fallback_iso


def resolve_dates(item: dict) -> tuple[str, str, str]:
    pub_raw = item.get("published_at") or ""
    pub_iso = pub_raw[:10] if re.match(r"^\d{4}-\d{2}-\d{2}", pub_raw) else "2026-08-01"
    ext = item.get("extraction", {})
    ttype = ext.get("target_time_type") or "query_time"
    rtt = item.get("resolved_target_time") or ext.get("target_time") or item.get("target_time")
    pred_iso = normalize_date_str(rtt, pub_iso)
    return pred_iso, pub_iso, ttype


def clean_law_name(raw_name: str) -> str:
    name = raw_name.strip()
    m_year = re.search(r"^(.*?(?:\s+năm\s+\d{4}|\s+\d{4}))", name, re.IGNORECASE)
    if m_year:
        name = m_year.group(1).strip()
    else:
        name = re.sub(
            r"\s+và\s+(?:luật|bộ\s+luật|nghị\s+định|nghị\s+quyết|thông\s+tư|quyết\s+định|chỉ\s+thị|khoản|điều|chương|các|những|quy\s+định|trình\s+tự|thủ\s+tục|tiền|bhxh|bhyt|bhtn)\b.*$",
            "",
            name,
            flags=re.IGNORECASE,
        ).strip()
        for sw in STOP_WORDS:
            idx = name.lower().find(f" {sw} ")
            if idx != -1:
                name = name[:idx].strip()
            if name.lower().endswith(f" {sw}"):
                name = name[: -len(sw) - 1].strip()
    return name.strip(" ,.;:()")


def extract_citations(text: str) -> list[dict]:
    flat = preprocess_text(text)
    id_pattern = re.compile(r"\b(?:\d+[\.\d]*/\d{4}/[A-ZĐ0-9a-z_-]+|\d+-\w+/\w+|\d+/\d{4}/[A-Za-z]+)\b")
    law_pattern = re.compile(
        r"\b(Bộ\s+luật|Luật)\s+([A-ZÀ-Ỹ][a-zà-ỹ,]+(?:\s+[a-zà-ỹA-ZÀ-Ỹ0-9,]+){0,8}(?:\s+năm\s+\d{4}|\s+\d{4})?)\b"
    )

    anchors = []
    for m in id_pattern.finditer(flat):
        val = m.group(0)
        if not re.match(r"^\d{1,2}/\d{1,2}/\d{4}$", val):
            anchors.append({"type": "identity", "val": val, "start": m.start(), "end": m.end()})

    for m in law_pattern.finditer(flat):
        doc_type = re.sub(r"\s+", " ", m.group(1)).strip()
        cleaned_sub = clean_law_name(m.group(2))
        if len(cleaned_sub) >= 3:
            post_slice = flat[m.end() : m.end() + 35]
            if re.match(r"^\s*(?:số\s+)?\d+/\d{4}/", post_slice, re.IGNORECASE):
                continue
            anchors.append({"type": "law_title", "val": f"{doc_type} {cleaned_sub}", "start": m.start(), "end": m.end()})

    anchors.sort(key=lambda x: (x["start"], -x["end"]))
    filtered_anchors = []
    for a in anchors:
        if filtered_anchors and a["start"] < filtered_anchors[-1]["end"]:
            continue
        filtered_anchors.append(a)

    citations = []
    for idx, anc in enumerate(filtered_anchors):
        prev_end = filtered_anchors[idx - 1]["end"] if idx > 0 else 0
        next_start = filtered_anchors[idx + 1]["start"] if idx + 1 < len(filtered_anchors) else len(flat)

        start_win = max(prev_end, anc["start"] - 220)
        pre_text = flat[start_win : anc["start"]]
        last_dot = max(pre_text.rfind(". "), pre_text.rfind("; "))
        if last_dot != -1:
            pre_text = pre_text[last_dot + 2 :]

        art_matches = list(re.finditer(r"Điều\s+(\d+)", pre_text, re.IGNORECASE))
        target_side = "pre"

        if not art_matches:
            safe_end = next_start
            if idx + 1 < len(filtered_anchors):
                next_slice = flat[anc["end"] : next_start]
                last_sep = max(next_slice.rfind(". "), next_slice.rfind("; "), next_slice.rfind(", "), next_slice.rfind(" và "))
                safe_end = anc["end"] + last_sep if last_sep != -1 else anc["end"]
            end_win = min(safe_end, anc["end"] + 500)
            post_text = flat[anc["end"] : end_win]
            art_matches = list(re.finditer(r"Điều\s+(\d+)", post_text, re.IGNORECASE))
            target_side = "post"

        if art_matches:
            for m_idx, am in enumerate(art_matches):
                art_num = int(am.group(1))
                if target_side == "pre":
                    seg_start = art_matches[m_idx - 1].end() if m_idx > 0 else 0
                    sub = pre_text[seg_start : am.start()]
                else:
                    seg_start = art_matches[m_idx - 1].end() if m_idx > 0 else max(0, am.start() - 80)
                    before = post_text[seg_start : am.start()]
                    b_cut = max(before.rfind(". "), before.rfind("; "), before.rfind("\n"))
                    if b_cut != -1:
                        before = before[b_cut + 2 :]
                    raw_after_end = art_matches[m_idx + 1].start() if m_idx + 1 < len(art_matches) else min(len(post_text), am.end() + 80)
                    after = post_text[am.end() : raw_after_end]
                    m_stop = re.search(
                        r"[\.;\n]|\b(?:vào\s+(?:sau|trước)|bổ\s+sung|sửa\s+đổi|bãi\s+bỏ|thay\s+thế|quy\s+định)\b",
                        after,
                        re.IGNORECASE,
                    )
                    if m_stop:
                        after = after[: m_stop.start()]
                    sub = f"{before} {after}".strip()

                cl_matches = re.findall(r"khoản\s+(\d+)", sub, re.IGNORECASE)
                pt_matches = re.findall(r"điểm\s+([a-zđ0-9]+)", sub, re.IGNORECASE)

                if cl_matches:
                    for cl in cl_matches:
                        citations.append({
                            "anchor": anc["val"],
                            "anchor_type": anc["type"],
                            "article": art_num,
                            "clause": int(cl),
                            "points": [p.lower() for p in pt_matches],
                        })
                else:
                    citations.append({
                        "anchor": anc["val"],
                        "anchor_type": anc["type"],
                        "article": art_num,
                        "clause": None,
                        "points": [p.lower() for p in pt_matches],
                    })
        else:
            cl_matches = re.findall(r"khoản\s+(\d+)", pre_text, re.IGNORECASE)
            for cl in cl_matches:
                citations.append({
                    "anchor": anc["val"],
                    "anchor_type": anc["type"],
                    "article": None,
                    "clause": int(cl),
                    "points": [],
                })

    return citations


def is_doc_valid_at(doc: dict, target_time: str) -> bool:
    eff = doc.get("effect_date")
    exp = doc.get("expire_date")
    status = doc.get("effect_status")
    if not eff or not target_time:
        return False
    if target_time < eff[:10]:
        return False
    if exp and target_time >= exp[:10]:
        return False
    if not exp and status in ("Hết hiệu lực toàn bộ", "Ngưng hiệu lực", "Không còn phù hợp"):
        return False
    return True


def is_chunk_valid_at(chunk_id: str, doc: dict, target_time: str) -> bool:
    ov = PROVISION_OVERRIDES.get(chunk_id)
    eff = (ov.get("effect_date") if ov else None) or doc.get("effect_date")
    exp = (ov.get("expire_date") if ov else None) or doc.get("expire_date")
    status = doc.get("effect_status")
    if not eff or not target_time:
        return False
    if target_time < eff[:10]:
        return False
    if exp and target_time >= exp[:10]:
        return False
    if not exp and status in ("Hết hiệu lực toàn bộ", "Ngưng hiệu lực", "Không còn phù hợp"):
        return False
    return True


def normalize_point_variants(pt: str) -> list[str]:
    low = pt.strip().lower()
    variants = [low]
    ascii_d = low.replace("đ", "dd")
    if ascii_d != low:
        variants.append(ascii_d)
    return variants


def detect_query_artifacts(query_text: str) -> dict:
    has_iso = bool(re.search(r"Vào\s+ngày\s+đăng\s+câu\s+hỏi|\b20\d{2}-\d{2}-\d{2}\b", query_text, re.IGNORECASE))
    has_docnum = bool(re.search(r"\b\d+/\d{4}/[A-ZĐa-zđ0-9\-]+|\b\d{4}/[A-ZĐ\-]+", query_text, re.IGNORECASE))
    has_article = bool(re.search(r"\b(Điều|Khoản|Điểm)\s+\d+", query_text, re.IGNORECASE))
    has_lawname = bool(re.search(r"\b(Luật|Bộ\s+luật|Nghị\s+định|Thông\s+tư|Quyết\s+định|Nghị\s+quyết|Pháp\s+lệnh)\s+([A-ZĐ0-9]|số\s+\d)", query_text, re.IGNORECASE))
    if not (has_docnum or has_article or has_lawname):
        leak_level = "strict_free"
    elif not (has_docnum or has_article):
        leak_level = "no_docnum_no_art"
    else:
        leak_level = "leaked"
    return {
        "has_iso_artifact": has_iso,
        "has_docnum": has_docnum,
        "has_article": has_article,
        "has_lawname": has_lawname,
        "leak_level": leak_level,
    }


def resolve_amended_chunks(did: str, art: int | None, cl: int | None, raw_chunks: list[str], target_time: str) -> list[str]:
    doc = docs_by_id.get(did)
    if not doc:
        return []
    resolved = []
    chains = ARTICLE_CHAINS.get(f"{did}:{art}", []) if art is not None else []

    for cid in raw_chunks:
        if is_chunk_valid_at(cid, doc, target_time):
            resolved.append(cid)
            continue

        ov = PROVISION_OVERRIDES.get(cid, {})
        if ov.get("amend_status") in ("REPEAL", "SUSPEND"):
            continue

        added_replacement = False
        for edge in chains:
            if edge["clause"] is not None and cl is not None and edge["clause"] != cl:
                continue
            am_did = edge["amending_doc_id"]
            am_doc = docs_by_id.get(am_did)
            am_cid = edge["amending_chunk_id"]
            if am_doc and am_cid and is_chunk_valid_at(am_cid, am_doc, target_time):
                resolved.append(am_cid)
                added_replacement = True

        if not added_replacement:
            for am_info in ov.get("amended_by", []):
                am_cid = am_info.get("chunk_id")
                am_doc = docs_by_id.get(am_info.get("doc_id"))
                if am_cid and am_doc and am_info.get("amend_type") in ("MODIFY", "REPLACE") and is_chunk_valid_at(am_cid, am_doc, target_time):
                    resolved.append(am_cid)

    return list(dict.fromkeys(resolved))


def match_chunks(cit: dict, target_time: str) -> list[str]:
    anchor = cit["anchor"]
    anc_type = cit["anchor_type"]
    art = cit["article"]
    cl = cit["clause"]
    points = cit.get("points", [])
    if art is None and cl is None:
        return []

    doc_ids = []
    if anc_type == "identity":
        norm_key = anchor.strip().lower()
        candidates = list(identity_map.get(norm_key, []))
        if not candidates:
            bound_pat = re.compile(rf"(?:^|\s){re.escape(norm_key)}$")
            for k, docs in identity_map.items():
                if bound_pat.search(k):
                    candidates.extend(docs)
        valid_cands = [d for d in candidates if is_doc_valid_at(d, target_time)]
        if not valid_cands and len(candidates) == 1 and candidates[0].get("effect_date") and candidates[0]["effect_date"] <= target_time:
            valid_cands = candidates
        for d in valid_cands[:2]:
            if d["doc_id"] not in doc_ids:
                doc_ids.append(d["doc_id"])

    elif anc_type == "law_title":
        is_bo_luat = anchor.lower().startswith("bộ luật")
        target_dtype = "Bộ luật" if is_bo_luat else "Luật"
        core_name = re.sub(r"^(Bộ\s+luật|Luật)\s+", "", anchor, flags=re.IGNORECASE)
        m_year = re.search(r"\b(19\d{2}|20\d{2})\b", core_name)
        law_year = m_year.group(1) if m_year else None
        core_name_clean = re.sub(r"\s+(?:(?:năm\s+)?\d{4}|số\s+\d+)$", "", core_name, flags=re.IGNORECASE).strip().lower()
        full_target_title = f"{target_dtype.lower()} {core_name_clean}"

        candidates = []
        for d in laws_by_type.get(target_dtype, []):
            raw_title = (d["document_title"] or "").strip()
            clean_title = re.sub(r"\s+số\s+(?:không\s+số|\S+)$", "", raw_title, flags=re.IGNORECASE).strip().lower()
            clean_title = re.sub(r"\s+", " ", clean_title).rstrip(".")
            if "sửa đổi" not in full_target_title and clean_title.startswith(f"{target_dtype.lower()} sửa đổi"):
                continue
            is_exact = clean_title == full_target_title
            is_prefix = clean_title.startswith(full_target_title + " và ")
            if not (is_exact or is_prefix):
                continue
            matches_year = True
            if law_year:
                matches_year = (
                    law_year in raw_title
                    or (d.get("issue_date") or "")[:4] == law_year
                    or f"/{law_year}/" in (d.get("doc_identity") or "")
                )
                if not matches_year:
                    continue
            exact_bonus = 10 if is_exact else 6
            year_bonus = 5 if (law_year and matches_year) else 0
            if is_doc_valid_at(d, target_time):
                candidates.append((exact_bonus + year_bonus + 2, d))
            elif law_year and matches_year and is_exact and d.get("effect_date") and d["effect_date"] <= target_time:
                candidates.append((exact_bonus + year_bonus, d))

        candidates.sort(key=lambda x: (x[0], x[1]["effect_date"] or "1900-01-01"), reverse=True)
        if candidates:
            doc_ids.append(candidates[0][1]["doc_id"])

    if not doc_ids:
        return []

    matched_chunks = []
    for did in doc_ids:
        raw_cids = []
        doc_meta = docs_by_id.get(did, {})
        is_amending_doc = "sửa đổi, bổ sung" in (doc_meta.get("document_title") or "").lower()

        if art is not None and cl is not None:
            if points:
                pt_vars = []
                for pt in points:
                    pt_vars.extend(normalize_point_variants(pt))
                pt_vars = list(dict.fromkeys(pt_vars))
                placeholders = ",".join("?" for _ in pt_vars)
                cur.execute(
                    f"SELECT chunk_id FROM chunks WHERE doc_id = ? AND article = ? AND clause = ? AND LOWER(point) IN ({placeholders})",
                    (did, art, cl, *pt_vars),
                )
                raw_cids.extend([r[0] for r in cur.fetchall()])
            if not raw_cids:
                if not points:
                    cur.execute("SELECT chunk_id FROM chunks WHERE doc_id = ? AND article = ? AND clause = ?", (did, art, cl))
                    raw_cids.extend([r[0] for r in cur.fetchall()])
                else:
                    # Only fall back to un-pointed whole-clause chunks (point IS NULL), never wrong sibling points
                    cur.execute(
                        "SELECT chunk_id FROM chunks WHERE doc_id = ? AND article = ? AND clause = ? AND (point IS NULL OR point = '')",
                        (did, art, cl),
                    )
                    raw_cids.extend([r[0] for r in cur.fetchall()])
            if not raw_cids:
                # Only fall back to un-claused article chunks (clause IS NULL), never wrong sibling clauses (e.g. QID 84969)
                cur.execute("SELECT chunk_id FROM chunks WHERE doc_id = ? AND article = ? AND clause IS NULL", (did, art))
                art_cids = [r[0] for r in cur.fetchall()]
                if len(art_cids) <= 5 and not (is_amending_doc and art == 1):
                    raw_cids.extend(art_cids)
        elif art is not None:
            if points:
                pt_vars = []
                for pt in points:
                    pt_vars.extend(normalize_point_variants(pt))
                pt_vars = list(dict.fromkeys(pt_vars))
                placeholders = ",".join("?" for _ in pt_vars)
                cur.execute(
                    f"SELECT chunk_id FROM chunks WHERE doc_id = ? AND article = ? AND LOWER(point) IN ({placeholders})",
                    (did, art, *pt_vars),
                )
                raw_cids.extend([r[0] for r in cur.fetchall()])
            if not raw_cids:
                if points:
                    cur.execute(
                        "SELECT chunk_id FROM chunks WHERE doc_id = ? AND article = ? AND (point IS NULL OR point = '')",
                        (did, art),
                    )
                    art_cids = [r[0] for r in cur.fetchall()]
                else:
                    cur.execute("SELECT chunk_id FROM chunks WHERE doc_id = ? AND article = ?", (did, art))
                    art_cids = [r[0] for r in cur.fetchall()]
                if not (is_amending_doc and len(art_cids) >= 20):
                    raw_cids.extend(art_cids)
        elif cl is not None:
            cur.execute("SELECT chunk_id FROM chunks WHERE doc_id = ? AND article IS NULL AND clause = ?", (did, cl))
            raw_cids.extend([r[0] for r in cur.fetchall()])

        if raw_cids:
            matched_chunks.extend(resolve_amended_chunks(did, art, cl, raw_cids, target_time))
        elif art is not None and cl is not None:
            # Resolve newly added clauses tracked in amending documents even when absent from base SQLite text
            for edge in ARTICLE_CHAINS.get(f"{did}:{art}", []):
                if edge.get("amend_type") == "ADD" and edge.get("clause") == cl:
                    am_did = edge.get("amending_doc_id")
                    am_doc = docs_by_id.get(am_did)
                    am_cid = edge.get("amending_chunk_id")
                    if am_doc and am_cid and is_chunk_valid_at(am_cid, am_doc, target_time):
                        matched_chunks.append(am_cid)

    return list(dict.fromkeys(matched_chunks))


def run_step1():
    in_path = Path("data/QA1_stage3.json")
    out_path = Path("data/QA1_benchmark_step1.json")

    with open(in_path, encoding="utf-8") as f:
        data = json.load(f)
    yes_samples = [x for x in data if x.get("review", {}).get("verdict") == "yes"]

    strict_event_drop = os.environ.get("TARVILEG_STRICT_EVENT_DROP", "0") == "1"
    results = []
    mapped_count = 0
    total_chunks = 0
    event_preserved = 0
    event_fallback_count = 0
    dropped_ambiguous_events = 0
    test_resolver = RuleBasedTemporalResolver()

    for item in yes_samples:
        pred_time, pub_time, ttype = resolve_dates(item)
        cits = extract_citations(item["answer"])

        chunks_pred = []
        for c in cits:
            chunks_pred.extend(match_chunks(c, pred_time))
        chunks_pred = list(dict.fromkeys(chunks_pred))

        fallback_to_pub = False
        effective_type = ttype
        if ttype == "event_time" and chunks_pred:
            target_time = pred_time
            true_chunks = chunks_pred
            event_preserved += 1
        else:
            chunks_pub = []
            for c in cits:
                chunks_pub.extend(match_chunks(c, pub_time))
            chunks_pub = list(dict.fromkeys(chunks_pub))
            if len(chunks_pub) > len(chunks_pred):
                if ttype == "event_time" and strict_event_drop:
                    dropped_ambiguous_events += 1
                    continue
                target_time = pub_time
                true_chunks = chunks_pub
                if ttype == "event_time":
                    effective_type = "query_time"
                    fallback_to_pub = True
                    event_fallback_count += 1
            else:
                target_time = pred_time
                true_chunks = chunks_pred

        query_text = (
            item.get("transformation", {}).get("transformed_query")
            or item.get("transformed_question")
            or item.get("question")
        ).strip()
        artifacts = detect_query_artifacts(query_text)
        resolved_test = test_resolver.resolve(query_text, pub_time)

        record = {
            "id": item["id"],
            "query": query_text,
            "original_question": item.get("question", "").strip(),
            "domain": (item.get("category") or "").strip() or "Lĩnh vực khác",
            "target_time": target_time,
            "predicted_target_time": resolved_test["predicted_target_time"],
            "target_time_type": effective_type,
            "predicted_target_time_type": resolved_test["predicted_target_time_type"],
            "temporal_resolver": resolved_test["resolver"],
            "stage1_construction_time": pred_time,
            "stage1_construction_type": ttype,
            "event_fallback_to_pub": fallback_to_pub,
            "published_at": pub_time,
            "answer": item["answer"],
            "citations": cits,
            "true": true_chunks,
            "in_corpus": len(true_chunks) > 0,
            **artifacts,
        }
        results.append(record)
        if true_chunks:
            mapped_count += 1
            total_chunks += len(true_chunks)

    tmp_path = out_path.with_suffix(".json.tmp")
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    tmp_path.replace(out_path)

    print(
        f"Hoàn tất Bước 1: {mapped_count}/{len(yes_samples)} mẫu ánh xạ thành công "
        f"({total_chunks} true chunks | event_time bảo toàn: {event_preserved} | "
        f"event_fallback_to_pub: {event_fallback_count} | dropped_ambiguous_events: {dropped_ambiguous_events}).",
        flush=True,
    )


if __name__ == "__main__":
    run_step1()
