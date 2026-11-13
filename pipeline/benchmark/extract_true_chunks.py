import json
import re
import sqlite3
from pathlib import Path
from collections import defaultdict

conn = sqlite3.connect('corpus/law_metadata.db')
cur = conn.cursor()

cur.execute("SELECT doc_id, doc_identity, document_title, document_type, issue_date, effect_date, expire_date, effect_status FROM documents")
all_docs = cur.fetchall()

identity_map = defaultdict(list)
laws_by_type = defaultdict(list)

for r in all_docs:
    did, ident, title, dtype, iss, eff, exp, status = r
    if status in ('Còn hiệu lực', 'Hết hiệu lực một phần') or ident == '41/2024/QH15':
        exp = None
        if ident == '41/2024/QH15':
            status = 'Còn hiệu lực'
    doc_obj = {
        "doc_id": did,
        "doc_identity": ident,
        "document_title": title,
        "document_type": dtype,
        "issue_date": iss,
        "effect_date": eff,
        "expire_date": exp,
        "effect_status": status
    }
    if ident:
        norm_ident = ident.strip().lower()
        identity_map[norm_ident].append(doc_obj)
        clean_ident = re.sub(r'^(?:luật\s+)?(?:số[:\s]+)?', '', norm_ident).strip()
        if clean_ident != norm_ident:
            identity_map[clean_ident].append(doc_obj)
    if dtype:
        laws_by_type[dtype].append(doc_obj)

ABBR_MAP = {
    r'\bBHXH\b': 'Bảo hiểm xã hội',
    r'\bBHYT\b': 'Bảo hiểm y tế',
    r'\bBHTN\b': 'Bảo hiểm thất nghiệp',
    r'\bBHTNLĐ\b': 'Bảo hiểm tai nạn lao động',
    r'\bVBQPPL\b': 'Văn bản quy phạm pháp luật',
    r'\bGTGT\b': 'giá trị gia tăng',
    r'\bTNCN\b': 'thu nhập cá nhân',
    r'\bTNDN\b': 'thu nhập doanh nghiệp',
}

STOP_WORDS = [
    'quy định', 'đã quy định', 'sửa đổi', 'bổ sung', 'ngày', 'thì', 'được', 'có',
    'hiệu lực', 'hướng dẫn', 'áp dụng', 'về', 'của', 'này', 'và', 'thuộc', 'cho',
    'trên', 'đối với', 'tại', 'theo', 'như sau', 'do', 'ban hành'
]

def preprocess_text(text: str) -> str:
    if not text:
        return ""
    res = re.sub(r'\s+', ' ', text).strip()
    for pattern, repl in ABBR_MAP.items():
        res = re.sub(pattern, repl, res, flags=re.IGNORECASE)
    return res

def normalize_date_str(raw_date: str | None, fallback_iso: str) -> str:
    if not raw_date:
        return fallback_iso
    s = str(raw_date).strip()
    m_iso = re.match(r'^(\d{4}-\d{2}-\d{2})', s)
    if m_iso:
        return m_iso.group(1)
    m_dmy = re.match(r'^(\d{1,2})/(\d{1,2})/(\d{4})$', s)
    if m_dmy:
        d, m, y = int(m_dmy.group(1)), int(m_dmy.group(2)), int(m_dmy.group(3))
        return f"{y:04d}-{m:02d}-{d:02d}"
    m_my = re.match(r'^(\d{1,2})/(\d{4})$', s)
    if m_my:
        m, y = int(m_my.group(1)), int(m_my.group(2))
        ym = f"{y:04d}-{m:02d}"
        return fallback_iso if fallback_iso.startswith(ym) else f"{ym}-15"
    m_y = re.match(r'^(\d{4})$', s)
    if m_y:
        y = m_y.group(1)
        return fallback_iso if fallback_iso.startswith(y) else f"{y}-07-01"
    return fallback_iso

def resolve_dates(item: dict) -> tuple[str, str]:
    pub_raw = item.get('published_at') or ''
    pub_iso = pub_raw[:10] if re.match(r'^\d{4}-\d{2}-\d{2}', pub_raw) else '2026-08-01'
    rtt = item.get('resolved_target_time') or item.get('extraction', {}).get('target_time') or item.get('target_time')
    pred_iso = normalize_date_str(rtt, pub_iso)
    return pred_iso, pub_iso

def clean_law_name(raw_name: str) -> str:
    name = raw_name.strip()
    m_year = re.search(r'^(.*?(?:\s+năm\s+\d{4}|\s+\d{4}))', name, re.IGNORECASE)
    if m_year:
        name = m_year.group(1).strip()
    else:
        for sw in STOP_WORDS:
            idx = name.lower().find(f" {sw} ")
            if idx != -1:
                name = name[:idx].strip()
            if name.lower().endswith(f" {sw}"):
                name = name[:-len(sw)-1].strip()
    return name.strip(" ,.;:()")

def extract_citations(text: str) -> list[dict]:
    flat = preprocess_text(text)
    id_pattern = re.compile(r'\b(?:\d+[\.\d]*/\d{4}/[A-ZĐ0-9a-z_-]+|\d+-\w+/\w+|\d+/\d{4}/[A-Za-z]+)\b')
    law_pattern = re.compile(r'\b(Bộ\s+luật|Luật)\s+([A-ZÀ-Ỹ][a-zà-ỹ,]+(?:\s+[a-zà-ỹA-ZÀ-Ỹ0-9,]+){0,8}(?:\s+năm\s+\d{4}|\s+\d{4})?)\b')

    anchors = []
    for m in id_pattern.finditer(flat):
        val = m.group(0)
        if not re.match(r'^\d{1,2}/\d{1,2}/\d{4}$', val):
            anchors.append({"type": "identity", "val": val, "start": m.start(), "end": m.end()})

    for m in law_pattern.finditer(flat):
        doc_type = re.sub(r'\s+', ' ', m.group(1)).strip()
        cleaned_sub = clean_law_name(m.group(2))
        if len(cleaned_sub) >= 3:
            post_slice = flat[m.end():m.end()+35]
            if re.match(r'^\s*(?:số\s+)?\d+/\d{4}/', post_slice, re.IGNORECASE):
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
        pre_text = flat[start_win:anc["start"]]
        last_dot = max(pre_text.rfind(". "), pre_text.rfind("; "))
        if last_dot != -1:
            pre_text = pre_text[last_dot + 2:]

        art_matches = list(re.finditer(r'Điều\s+(\d+)', pre_text, re.IGNORECASE))
        target_side = "pre"

        if not art_matches:
            safe_end = next_start
            if idx + 1 < len(filtered_anchors):
                next_slice = flat[anc["end"]:next_start]
                last_sep = max(next_slice.rfind(". "), next_slice.rfind("; "), next_slice.rfind(", "), next_slice.rfind(" và "))
                safe_end = anc["end"] + last_sep if last_sep != -1 else anc["end"]
            end_win = min(safe_end, anc["end"] + 500)
            post_text = flat[anc["end"]:end_win]
            art_matches = list(re.finditer(r'Điều\s+(\d+)', post_text, re.IGNORECASE))
            target_side = "post"

        if art_matches:
            for m_idx, am in enumerate(art_matches):
                art_num = int(am.group(1))
                if target_side == "pre":
                    seg_start = art_matches[m_idx - 1].end() if m_idx > 0 else 0
                    sub = pre_text[seg_start:am.start()]
                else:
                    seg_start = art_matches[m_idx - 1].end() if m_idx > 0 else max(0, am.start() - 50)
                    seg_end = art_matches[m_idx + 1].start() if m_idx + 1 < len(art_matches) else min(len(post_text), am.end() + 50)
                    sub = post_text[seg_start:seg_end]

                cl_matches = re.findall(r'khoản\s+(\d+)', sub, re.IGNORECASE)
                pt_matches = re.findall(r'điểm\s+([a-zđ0-9]+)', sub, re.IGNORECASE)

                if cl_matches:
                    for cl in cl_matches:
                        citations.append({
                            "anchor": anc["val"],
                            "anchor_type": anc["type"],
                            "article": art_num,
                            "clause": int(cl),
                            "points": [p.lower() for p in pt_matches]
                        })
                else:
                    citations.append({
                        "anchor": anc["val"],
                        "anchor_type": anc["type"],
                        "article": art_num,
                        "clause": None,
                        "points": [p.lower() for p in pt_matches]
                    })
        else:
            cl_matches = re.findall(r'khoản\s+(\d+)', pre_text, re.IGNORECASE)
            for cl in cl_matches:
                citations.append({
                    "anchor": anc["val"],
                    "anchor_type": anc["type"],
                    "article": None,
                    "clause": int(cl),
                    "points": []
                })

    return citations

def is_doc_valid_at(doc: dict, target_time: str) -> bool:
    eff = doc.get("effect_date")
    exp = doc.get("expire_date")
    status = doc.get("effect_status")
    if not eff or not target_time:
        return False
    if eff > target_time:
        return False
    if exp and exp < target_time:
        return False
    if not exp and status in ('Hết hiệu lực toàn bộ', 'Ngưng hiệu lực', 'Không còn phù hợp'):
        return False
    return True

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
        candidates = identity_map.get(norm_key, [])
        if not candidates:
            for k, docs in identity_map.items():
                if k.endswith(norm_key):
                    candidates.extend(docs)
        valid_cands = [d for d in candidates if is_doc_valid_at(d, target_time)]
        if not valid_cands and len(candidates) == 1 and candidates[0].get("effect_date") and candidates[0]["effect_date"] <= target_time:
            valid_cands = candidates
        doc_ids.extend(d["doc_id"] for d in valid_cands[:2])

    elif anc_type == "law_title":
        is_bo_luat = anchor.lower().startswith('bộ luật')
        target_dtype = 'Bộ luật' if is_bo_luat else 'Luật'
        core_name = re.sub(r'^(Bộ\s+luật|Luật)\s+', '', anchor, flags=re.IGNORECASE)
        m_year = re.search(r'\b(19\d{2}|20\d{2})\b', core_name)
        law_year = m_year.group(1) if m_year else None
        core_name_clean = re.sub(r'\s+(năm\s+)?\d{4}$', '', core_name).strip().lower()
        full_target_title = f"{target_dtype.lower()} {core_name_clean}"

        candidates = []
        for d in laws_by_type.get(target_dtype, []):
            raw_title = (d["document_title"] or "").strip()
            clean_title = re.sub(r'\s+số\s+\S+$', '', raw_title, flags=re.IGNORECASE).strip().lower()
            clean_title = re.sub(r'\s+', ' ', clean_title).rstrip('.')
            if clean_title == full_target_title or core_name_clean in clean_title:
                exact_bonus = 10 if clean_title == full_target_title else 0
                year_bonus = 5 if (law_year and (law_year in raw_title or (d["issue_date"] and law_year in d["issue_date"]) or (d["effect_date"] and law_year in d["effect_date"]))) else 0
                if is_doc_valid_at(d, target_time):
                    candidates.append((exact_bonus + year_bonus + 2, d))
                elif law_year and year_bonus > 0 and exact_bonus > 0 and d.get("effect_date") and d["effect_date"] <= target_time:
                    candidates.append((exact_bonus + year_bonus, d))

        candidates.sort(key=lambda x: (x[0], x[1]["effect_date"] or "1900-01-01"), reverse=True)
        if candidates:
            doc_ids.append(candidates[0][1]["doc_id"])

    if not doc_ids:
        return []

    matched_chunks = []
    for did in doc_ids:
        if art is not None and cl is not None:
            if points:
                for pt in points:
                    cur.execute("SELECT chunk_id FROM chunks WHERE doc_id = ? AND article = ? AND clause = ? AND point = ?", (did, art, cl, pt.lower()))
                    matched_chunks.extend([r[0] for r in cur.fetchall()])
            if not matched_chunks:
                cur.execute("SELECT chunk_id FROM chunks WHERE doc_id = ? AND article = ? AND clause = ?", (did, art, cl))
                matched_chunks.extend([r[0] for r in cur.fetchall()])
            if not matched_chunks:
                cur.execute("SELECT chunk_id FROM chunks WHERE doc_id = ? AND article = ?", (did, art))
                matched_chunks.extend([r[0] for r in cur.fetchall()])
        elif art is not None:
            cur.execute("SELECT chunk_id FROM chunks WHERE doc_id = ? AND article = ?", (did, art))
            matched_chunks.extend([r[0] for r in cur.fetchall()])
        elif cl is not None:
            cur.execute("SELECT chunk_id FROM chunks WHERE doc_id = ? AND article IS NULL AND clause = ?", (did, cl))
            matched_chunks.extend([r[0] for r in cur.fetchall()])

    return list(dict.fromkeys(matched_chunks))

def run_step1():
    in_path = Path('data/QA1_stage3.json')
    out_path = Path('data/QA1_benchmark_step1.json')

    data = json.load(open(in_path, encoding='utf-8'))
    yes_samples = [x for x in data if x.get('review', {}).get('verdict') == 'yes']

    results = []
    mapped_count = 0
    total_chunks = 0

    for item in yes_samples:
        pred_time, pub_time = resolve_dates(item)
        cits = extract_citations(item['answer'])

        chunks_pred = []
        chunks_pub = []
        for c in cits:
            chunks_pred.extend(match_chunks(c, pred_time))
            chunks_pub.extend(match_chunks(c, pub_time))

        chunks_pred = list(dict.fromkeys(chunks_pred))
        chunks_pub = list(dict.fromkeys(chunks_pub))

        if len(chunks_pub) > len(chunks_pred):
            target_time = pub_time
            true_chunks = chunks_pub
        else:
            target_time = pred_time
            true_chunks = chunks_pred

        query_text = (
            item.get("transformation", {}).get("transformed_query")
            or item.get("transformed_question")
            or item.get("question")
        )

        record = {
            "id": item["id"],
            "query": query_text.strip(),
            "original_question": item.get("question", "").strip(),
            "target_time": target_time,
            "predicted_target_time": pred_time,
            "published_at": pub_time,
            "answer": item["answer"],
            "citations": cits,
            "true": true_chunks,
            "in_corpus": len(true_chunks) > 0
        }
        results.append(record)
        if true_chunks:
            mapped_count += 1
            total_chunks += len(true_chunks)

    tmp_path = out_path.with_suffix('.json.tmp')
    with open(tmp_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    tmp_path.replace(out_path)

    print(f"Hoàn tất Bước 1: {mapped_count}/{len(yes_samples)} mẫu ánh xạ thành công ({total_chunks} true chunks).")

if __name__ == '__main__':
    run_step1()
