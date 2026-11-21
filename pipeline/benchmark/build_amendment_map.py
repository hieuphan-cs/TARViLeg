import json
import re
import sqlite3
import time
from collections import defaultdict
from pathlib import Path

DB_PATH = Path("corpus/law_metadata.db")
LAW_JSON_PATH = Path("corpus/Law.json")
OUT_PATH = Path("data/provision_amendments.json")

AMEND_TITLE_RE = re.compile(
    r"(sửa\s+đổi|bổ\s+sung|bãi\s+bỏ|thay\s+thế|đính\s+chính|ngưng\s+hiệu\s+lực)",
    re.IGNORECASE | re.UNICODE,
)
IDENT_RE = re.compile(
    r"\b(\d+[\.\d]*/\d{4}/[A-ZĐ0-9a-z_-]+|\d+-\w+/\w+|\d+/\d{4}/[A-Za-z]+)\b"
)
LAW_NAME_RE = re.compile(
    r"(?:của|thi\s+hành|theo|sửa\s+đổi|bổ\s+sung|bãi\s+bỏ|hướng\s+dẫn|về|tại|,|\bvà)\s+"
    r"(?:một\s+số\s+điều\s+(?:của\s+)?)?((?:Bộ\s+luật|Luật|Pháp\s+lệnh)\s+[^,;()\n\.]{3,80})",
    re.IGNORECASE | re.UNICODE,
)
AMEND_TYPE_PATTERNS = [
    (re.compile(r"bãi\s+bỏ|hủy\s+bỏ", re.IGNORECASE | re.UNICODE), "REPEAL"),
    (re.compile(r"ngưng\s+hiệu\s+lực", re.IGNORECASE | re.UNICODE), "SUSPEND"),
    (re.compile(r"sửa\s+đổi[,\s]+bổ\s+sung|bổ\s+sung\s+và\s+sửa\s+đổi", re.IGNORECASE | re.UNICODE), "MODIFY"),
    (re.compile(r"sửa\s+đổi", re.IGNORECASE | re.UNICODE), "MODIFY"),
    (re.compile(r"thay\s+thế", re.IGNORECASE | re.UNICODE), "REPLACE"),
    (re.compile(r"bổ\s+sung", re.IGNORECASE | re.UNICODE), "ADD"),
    (re.compile(r"đính\s+chính", re.IGNORECASE | re.UNICODE), "CORRECT"),
]
INLINE_ANNOTATION_RE = re.compile(
    r"[\(\[]([^()\[\]]{4,220}?(?:được\s+(?:sửa\s+đổi|bổ\s+sung|bãi\s+bỏ|thay\s+thế)"
    r"(?:\s*,\s*(?:sửa\s+đổi|bổ\s+sung|bãi\s+bỏ|thay\s+thế))*\s+(?:bởi|tại)"
    r"|(?:bổ\s+sung|bãi\s+bỏ|sửa\s+đổi|thay\s+thế)\s+bởi)\s+[^()\[\]]{3,160}?)[\)\]]",
    re.IGNORECASE | re.UNICODE,
)
TARGET_SEG_RE = re.compile(
    r"((?:các\s+)?(?:điểm\s+[a-zđ0-9]+(?:\s*,\s*(?:và\s+)?(?:điểm\s+)?[a-zđ0-9]+)*\s+)?"
    r"(?:(?:các\s+)?khoản\s+\d+(?:\s*,\s*(?:và\s+)?(?:khoản\s+)?\d+)*\s+)?"
    r"Điều\s+(\d+))",
    re.IGNORECASE | re.UNICODE,
)
ADMIN_ART_RE = re.compile(
    r"(?:hiệu\s+lực\s+thi\s+hành|điều\s+khoản\s+thi\s+hành|trách\s+nhiệm\s+thi\s+hành|tổ\s+chức\s+thực\s+hiện)",
    re.IGNORECASE | re.UNICODE,
)


def normalize_ident(ident: str) -> str:
    s = (ident or "").strip().lower()
    return re.sub(
        r"^(?:(?:bộ\s+luật|luật|nghị\s+định|thông\s+tư(?:\s+liên\s+tịch)?|quyết\s+định|nghị\s+quyết|chỉ\s+thị|pháp\s+lệnh)\s+)?(?:số[:\s]+)?",
        "",
        s,
    ).strip()


def doc_tier(doc: dict) -> int:
    ident = (doc.get("doc_identity") or "").lower()
    dtype = (doc.get("document_type") or "").lower()
    title = (doc.get("document_title") or "").lower()
    if any(k in ident for k in ("ubnd", "hđnd")) or "ubnd" in title or "hđnd" in title:
        return 1
    if dtype in ("hiến pháp", "bộ luật", "luật", "pháp lệnh") or "/qh" in ident or "ubtvqh" in ident:
        return 4
    if dtype == "nghị định" or "nđ-cp" in ident or "nq-cp" in ident or "ttg" in ident:
        return 3
    return 2


def load_doc_metadata(cur):
    cur.execute(
        "SELECT doc_id, doc_identity, document_title, document_type, issue_date, effect_date, expire_date, effect_status FROM documents"
    )
    docs_by_id = {}
    ident_map = defaultdict(list)
    title_map = defaultdict(list)

    for did, ident, title, dtype, iss, eff, exp, status in cur.fetchall():
        if status in ("Còn hiệu lực", "Hết hiệu lực một phần") or ident == "41/2024/QH15":
            exp = None
            if ident == "41/2024/QH15":
                status = "Còn hiệu lực"
        d = {
            "doc_id": did,
            "doc_identity": ident or "",
            "document_title": title or "",
            "document_type": dtype or "",
            "issue_date": iss,
            "effect_date": eff,
            "expire_date": exp,
            "effect_status": status or "",
        }
        docs_by_id[did] = d
        if ident:
            ident_map[ident.strip().lower()].append(d)
            norm = normalize_ident(ident)
            if norm:
                ident_map[norm].append(d)
        if title and dtype in ("Bộ luật", "Luật", "Pháp lệnh"):
            clean_t = re.sub(r"\s+số\s+(?:không\s+số|\S+)$", "", title.strip(), flags=re.I)
            clean_t = re.sub(r"\s+(?:năm\s+)?\d{4}$", "", clean_t, flags=re.I).strip().lower()
            clean_t = re.sub(r"\s+", " ", clean_t).rstrip(".")
            if clean_t:
                title_map[clean_t].append(d)

    return docs_by_id, ident_map, title_map


LOC_RE = re.compile(
    r"\b(?:tỉnh|thành\s+phố|tp\.?)\s+([a-zà-ỹđ]+(?:\s+[a-zà-ỹđ]+){0,2})",
    re.IGNORECASE | re.UNICODE,
)
DISAMBIG_STOPWORDS = {
    "quyết", "định", "nghị", "thông", "tư", "luật", "bộ", "pháp", "lệnh", "chỉ", "thị",
    "liên", "tịch", "số", "ngày", "tháng", "năm", "của", "về", "việc", "ban", "hành",
    "sửa", "đổi", "bổ", "sung", "bãi", "bỏ", "thay", "thế", "một", "điều", "khoản", "điểm",
    "tỉnh", "thành", "phố", "ubnd", "hđnd", "tp", "nhân", "dân", "ủy", "hội", "đồng",
    "quy", "chế", "hướng", "dẫn", "thực", "hiện", "triển", "khai", "áp", "dụng", "các",
    "và", "cho", "trên", "địa", "bàn", "thuộc", "trong", "theo", "tại", "không",
}


def _extract_localities(text: str) -> set[str]:
    locs = set()
    for m in LOC_RE.finditer(text or ""):
        loc = re.sub(r"\s+", " ", m.group(1).strip().lower())
        for cut in (" ngày ", " ban ", " sửa ", " về ", " quy "):
            if cut in loc:
                loc = loc.split(cut, 1)[0].strip()
        if len(loc) >= 3 and loc not in ("việt nam", "nước ta"):
            locs.add(loc)
    return locs


def _title_tokens(text: str) -> set[str]:
    toks = re.findall(r"[a-zà-ỹđ]{2,}", (text or "").lower())
    return {t for t in toks if t not in DISAMBIG_STOPWORDS}


def _pick_disambiguated_candidate(
    cands: list[dict], context_text: str, self_doc: dict
) -> dict | None:
    if not cands:
        return None
    full_ctx = f"{self_doc.get('document_title', '')} {context_text or ''}"
    ctx_locs = _extract_localities(full_ctx)
    ctx_toks = _title_tokens(full_ctx)

    # Reject explicit province contradictions (e.g. Lào Cai vs Hà Nội sharing identical QĐ-UBND number)
    filtered = []
    for d in cands:
        cand_locs = _extract_localities(d.get("document_title", ""))
        if ctx_locs and cand_locs and not (ctx_locs & cand_locs):
            continue
        filtered.append(d)
    if not filtered:
        return None
    if len(filtered) == 1:
        return filtered[0]

    scored = []
    for d in filtered:
        cand_title = d.get("document_title", "")
        cand_locs = _extract_localities(cand_title)
        loc_match = 1 if (ctx_locs & cand_locs) else 0
        tok_overlap = len(ctx_toks & _title_tokens(cand_title))
        scored.append((loc_match, tok_overlap, d.get("effect_date") or "1900-01-01", d))

    scored.sort(key=lambda x: (x[0], x[1], x[2]), reverse=True)
    best_loc, best_tok, _, best_doc = scored[0]
    if doc_tier(best_doc) <= 1 and best_loc == 0 and best_tok < 2:
        return None
    if best_loc == 0 and best_tok == 0:
        return None
    return best_doc


def resolve_target_docs(
    text: str,
    self_doc: dict,
    ident_map: dict,
    title_map: dict,
    context_text: str = "",
) -> list[str]:
    if not text:
        return []
    m_verb = AMEND_TITLE_RE.search(text)
    search_text = text[m_verb.start() :] if m_verb else text
    self_eff = self_doc.get("effect_date") or "9999-12-31"
    self_norm = normalize_ident(self_doc.get("doc_identity", ""))
    self_tier = doc_tier(self_doc)
    matched_ids = []

    for m in IDENT_RE.finditer(search_text):
        raw_id = m.group(1)
        if re.match(r"^\d{1,2}/\d{1,2}/\d{4}$", raw_id):
            continue
        nid = normalize_ident(raw_id)
        if not nid or nid in ("không số", "khong so") or nid == self_norm:
            continue
        cands = ident_map.get(raw_id.lower()) or ident_map.get(nid, [])
        cands = [d for d in cands if d["doc_id"] != self_doc["doc_id"] and doc_tier(d) <= self_tier]
        valid = [d for d in cands if not d["effect_date"] or d["effect_date"] <= self_eff]
        if not valid:
            valid = cands
        chosen = _pick_disambiguated_candidate(valid, context_text or text, self_doc)
        if chosen and chosen["doc_id"] not in matched_ids:
            matched_ids.append(chosen["doc_id"])

    if not matched_ids:
        for m in LAW_NAME_RE.finditer(search_text):
            phrase = re.sub(r"\s+", " ", m.group(1)).strip().rstrip(".")
            m_year = re.search(r"\b(?:năm\s+)?((?:19|20)\d{2})\b", phrase, re.I)
            req_year = m_year.group(1) if m_year else None
            phrase_clean = re.sub(r"\s+số\s+\S+.*$", "", phrase, flags=re.I)
            phrase_clean = re.sub(r"\s+(?:ngày|năm)\s+.*$", "", phrase_clean, flags=re.I).strip().lower()
            if not phrase_clean or "sửa đổi" in phrase_clean or phrase_clean.endswith("này"):
                continue
            cands = list(title_map.get(phrase_clean, []))
            valid = [
                d for d in cands
                if d["doc_id"] != self_doc["doc_id"]
                and doc_tier(d) <= self_tier
                and d["effect_date"]
                and d["effect_date"] <= self_eff
                and (not d["expire_date"] or d["expire_date"] >= self_eff[:4] + "-01-01")
                and (
                    not req_year
                    or req_year in d.get("document_title", "")
                    or (d.get("issue_date") or "")[:4] == req_year
                    or f"/{req_year}/" in (d.get("doc_identity") or "")
                )
            ]
            valid.sort(key=lambda x: x["effect_date"], reverse=True)
            if valid:
                did = valid[0]["doc_id"]
                if did not in matched_ids:
                    matched_ids.append(did)

    return matched_ids


def extract_instruction_prefix(heading: str, text: str) -> str:
    clean_text = text.strip()
    cut_pos = len(clean_text)
    for sep in ("\n“", "\n\"", ": “", ":\n", "như sau:"):
        idx = clean_text.find(sep)
        if idx != -1:
            end_cand = idx + len(sep) if sep == "như sau:" else idx
            cut_pos = min(cut_pos, end_cand)
    lead = clean_text[: min(cut_pos, 320)]
    return f"{heading}. {lead}" if heading else lead


def detect_amend_type(seg_text: str) -> str | None:
    for pat, atype in AMEND_TYPE_PATTERNS:
        if pat.search(seg_text):
            return atype
    return None


def parse_amend_actions(prefix: str) -> list[dict]:
    if not AMEND_TITLE_RE.search(prefix):
        return []
    actions = []
    # Split multi-action headers (e.g. "Sửa đổi khoản 2 và bổ sung khoản 3 Điều 2")
    clauses = re.split(r";\s*|\s+và\s+(?=(?:sửa\s+đổi|bổ\s+sung|bãi\s+bỏ|thay\s+thế|ngưng))", prefix, flags=re.I)
    for cl_str in clauses:
        atype = detect_amend_type(cl_str)
        if not atype or atype == "CORRECT":
            continue
        segs = list(TARGET_SEG_RE.finditer(cl_str))
        if not segs:
            continue
        for m in segs:
            full_seg = m.group(1)
            art_num = int(m.group(2))
            if art_num <= 0 or art_num > 800:
                continue
            pre_ctx = cl_str[max(0, m.start() - 80) : m.start()]
            # Guard against citation or positional anchors like "quy định tại Điều X" / "vào sau điểm c ... Điều X"
            if re.search(
                r"(?:quy\s+định\s+tại|theo\s+quy\s+định\s+của|kèm\s+theo|vào\s+(?:sau|trước)|sau\s+cụm\s+từ|trước\s+cụm\s+từ)\s*$",
                pre_ctx,
                re.I,
            ) or (atype == "ADD" and re.search(r"\bvào\s+(?:sau|trước)\b", pre_ctx, re.I)):
                continue
            c_part = re.sub(r"Điều\s+\d+.*$", "", full_seg, flags=re.I)
            pt_part = re.sub(r"(?:các\s+)?khoản\s+.*$", "", c_part, flags=re.I)
            clause_nums = [int(x) for x in re.findall(r"\d+", re.sub(r"^.*?khoản", "", c_part, flags=re.I))] if "khoản" in c_part.lower() else []
            point_letters = [x.lower() for x in re.findall(r"\b([a-zđ]\d*)\b", pt_part, re.I)] if "điểm" in pt_part.lower() else []
            actions.append({
                "amend_type": atype,
                "article": art_num,
                "clauses": clause_nums[:10],
                "points": point_letters[:6],
            })
    return actions


def parse_inline_notes(text: str, self_doc: dict, ident_map: dict) -> list[tuple[str, str]]:
    notes = []
    self_t = doc_tier(self_doc)
    self_eff = self_doc.get("effect_date") or "1900-01-01"
    for m in INLINE_ANNOTATION_RE.finditer(text):
        inner = m.group(1)
        atype = detect_amend_type(inner)
        if not atype or atype in ("CORRECT", "ADD"):
            continue
        for im in IDENT_RE.finditer(inner):
            raw_id = im.group(1)
            if re.match(r"^\d{1,2}/\d{1,2}/\d{4}$", raw_id):
                continue
            nid = normalize_ident(raw_id)
            if not nid or nid in ("không số", "khong so"):
                continue
            cands = ident_map.get(raw_id.lower()) or ident_map.get(nid, [])
            valid_cands = [
                d for d in cands
                if d["doc_id"] != self_doc["doc_id"]
                and d.get("effect_date")
                and d["effect_date"] >= self_eff
                and doc_tier(d) >= self_t
            ]
            chosen = _pick_disambiguated_candidate(valid_cands, inner, self_doc)
            if chosen:
                notes.append((atype, chosen["doc_id"]))
    return notes


def build_amendment_map():
    t0 = time.time()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    docs_by_id, ident_map, title_map = load_doc_metadata(cur)

    amend_doc_ids = set()
    doc_level_targets = {}
    partial_doc_ids = set()

    for did, d in docs_by_id.items():
        if d["effect_status"] == "Hết hiệu lực một phần":
            partial_doc_ids.add(did)
        if d["effect_date"] and AMEND_TITLE_RE.search(d["document_title"]):
            amend_doc_ids.add(did)
            targets = resolve_target_docs(d["document_title"], d, ident_map, title_map)
            if targets:
                doc_level_targets[did] = targets

    inspect_ids = amend_doc_ids | partial_doc_ids
    print(f"Metadata loaded: {len(docs_by_id)} docs | Amending: {len(amend_doc_ids)} | Direct title targets: {len(doc_level_targets)}", flush=True)

    # Events targeting (base_doc_id, article, clause_or_none, point_or_none)
    provision_events = defaultdict(list)
    inline_chunk_events = defaultdict(list)
    doc_amend_graph = defaultdict(list)

    cur_id = None
    in_obj = False
    buf = []
    parsed_docs = 0

    with open(LAW_JSON_PATH, "r", encoding="utf-8") as f:
        for line in f:
            if not in_obj:
                if '"document_id":' in line:
                    did = line.split('"document_id":')[1].strip().strip('",')
                    if did in inspect_ids:
                        in_obj = True
                        cur_id = did
                        buf = ["{\n", line]
            else:
                buf.append(line)
                if line.rstrip("\r\n") in ("  },", "  }"):
                    raw = "".join(buf).rstrip(",\r\n ")
                    in_obj = False
                    buf = []
                    try:
                        doc_obj = json.loads(raw)
                    except Exception:
                        continue
                    parsed_docs += 1
                    d_meta = docs_by_id.get(cur_id)
                    if not d_meta:
                        continue

                    if cur_id in amend_doc_ids and d_meta.get("effect_date"):
                        fallback_targets = doc_level_targets.get(cur_id, [])
                        art_target_cache = {}
                        for ch in doc_obj.get("chunks", []):
                            hp = ch.get("hierarchy_path", [])
                            art_hdr = hp[1] if len(hp) > 1 else ""
                            if ADMIN_ART_RE.search(art_hdr):
                                continue
                            if art_hdr not in art_target_cache:
                                art_targets = resolve_target_docs(
                                    art_hdr, d_meta, ident_map, title_map, context_text=d_meta["document_title"]
                                )
                                art_target_cache[art_hdr] = art_targets if art_targets else fallback_targets
                            active_targets = art_target_cache[art_hdr]
                            if not active_targets:
                                continue

                            # Check title-level targeted clauses first for 1-article amending docs
                            prefix = extract_instruction_prefix(hp[-1] if hp else "", ch.get("text", ""))
                            actions = parse_amend_actions(prefix)
                            if not actions and len(hp) <= 3 and AMEND_TITLE_RE.search(d_meta["document_title"]):
                                actions = parse_amend_actions(d_meta["document_title"])

                            for act in actions:
                                for b_did in active_targets:
                                    b_meta = docs_by_id.get(b_did)
                                    if not b_meta or not b_meta.get("effect_date"):
                                        continue
                                    if d_meta["effect_date"] < b_meta["effect_date"]:
                                        continue
                                    key_clauses = act["clauses"] if act["clauses"] else [None]
                                    key_points = act["points"] if act["points"] else [None]
                                    for cl_num in key_clauses:
                                        for pt_val in key_points:
                                            provision_events[(b_did, act["article"], cl_num, pt_val)].append({
                                                "amend_type": act["amend_type"],
                                                "amending_doc_id": cur_id,
                                                "amending_doc_identity": d_meta["doc_identity"],
                                                "amending_chunk_id": ch["chunk_id"],
                                                "effect_date": d_meta["effect_date"],
                                                "source": "amending_doc",
                                            })
                                    if cur_id not in doc_amend_graph[b_did]:
                                        doc_amend_graph[b_did].append(cur_id)

                    if cur_id in partial_doc_ids:
                        for ch in doc_obj.get("chunks", []):
                            for atype, a_did in parse_inline_notes(ch.get("text", ""), d_meta, ident_map):
                                a_meta = docs_by_id[a_did]
                                if a_meta["effect_date"] >= (d_meta["effect_date"] or "1900-01-01"):
                                    inline_chunk_events[ch["chunk_id"]].append({
                                        "amend_type": atype,
                                        "amending_doc_id": a_did,
                                        "amending_doc_identity": a_meta["doc_identity"],
                                        "amending_chunk_id": None,
                                        "effect_date": a_meta["effect_date"],
                                        "source": "inline_note",
                                    })
                                    if a_did not in doc_amend_graph[cur_id]:
                                        doc_amend_graph[cur_id].append(a_did)

    print(f"Streamed Law.json ({parsed_docs} target docs) in {time.time() - t0:.2f}s. Resolving chunk IDs in SQLite...", flush=True)

    # Resolve (base_doc_id, article, clause, point) events into chunk-level overrides
    base_docs_needed = {k[0] for k in provision_events.keys()}
    chunks_by_doc = defaultdict(list)
    for b_did in base_docs_needed:
        cur.execute("SELECT chunk_id, article, clause, point FROM chunks WHERE doc_id = ?", (b_did,))
        chunks_by_doc[b_did] = cur.fetchall()

    chunk_events = defaultdict(list)
    for cid, evs in inline_chunk_events.items():
        chunk_events[cid].extend(evs)

    for (b_did, art, cl, pt), evs in provision_events.items():
        for cid, c_art, c_cl, c_pt in chunks_by_doc.get(b_did, []):
            if c_art != art:
                continue
            if cl is not None and c_cl != cl:
                continue
            if pt is not None and (c_pt or "").lower() != pt:
                continue
            chunk_events[cid].extend(evs)

    provision_overrides = {}
    expire_override_count = 0
    add_override_count = 0

    for cid, evs in chunk_events.items():
        # Only MODIFY / REPLACE / REPEAL / SUSPEND terminate or supersede an existing base chunk.
        # Unconsolidated Law.json texts hold original base chunks, so ADD clauses ("Bổ sung ...")
        # never delay an existing anchor chunk's original effect_date; ADD links remain in article_amendment_chains.
        end_evs = [e for e in evs if e["amend_type"] in ("MODIFY", "REPLACE", "REPEAL", "SUSPEND")]
        if not end_evs:
            continue

        end_evs.sort(key=lambda x: (x["effect_date"], x["amending_doc_identity"]))
        earliest = end_evs[0]
        dedup_amended = []
        seen_am = set()
        for e in end_evs:
            sig = (e["amending_doc_id"], e["amending_chunk_id"], e["amend_type"])
            if sig in seen_am:
                continue
            seen_am.add(sig)
            dedup_amended.append({
                "doc_id": e["amending_doc_id"],
                "doc_identity": e["amending_doc_identity"],
                "chunk_id": e["amending_chunk_id"],
                "effect_date": e["effect_date"],
                "amend_type": e["amend_type"],
            })

        provision_overrides[cid] = {
            "expire_date": earliest["effect_date"],
            "amend_status": earliest["amend_type"],
            "amended_by": dedup_amended,
        }
        expire_override_count += 1

    # Handle multi-hop amendments: when an amending chunk is superseded by a later amending doc on the same provision
    for (b_did, art, cl, pt), evs in provision_events.items():
        mod_evs = sorted(
            [e for e in evs if e["amending_chunk_id"] and e["amend_type"] in ("MODIFY", "REPLACE", "REPEAL")],
            key=lambda x: x["effect_date"],
        )
        for i in range(len(mod_evs) - 1):
            curr_ev = mod_evs[i]
            next_ev = mod_evs[i + 1]
            if next_ev["effect_date"] > curr_ev["effect_date"]:
                am_cid = curr_ev["amending_chunk_id"]
                existing = dict(provision_overrides.get(am_cid, {}))
                prev_exp = existing.get("expire_date")
                if not prev_exp or next_ev["effect_date"] < prev_exp:
                    existing["expire_date"] = next_ev["effect_date"]
                    existing["amend_status"] = next_ev["amend_type"]
                    existing["amended_by"] = [{
                        "doc_id": next_ev["amending_doc_id"],
                        "doc_identity": next_ev["amending_doc_identity"],
                        "chunk_id": next_ev["amending_chunk_id"],
                        "effect_date": next_ev["effect_date"],
                        "amend_type": next_ev["amend_type"],
                    }]
                    if not prev_exp:
                        expire_override_count += 1
                    provision_overrides[am_cid] = existing

    # Build quick lookup from (base_doc_id, article, clause) -> active amending chunks with [eff, exp]
    article_amendment_chains = defaultdict(list)
    seen_chain_edges = set()
    for (b_did, art, cl, pt), evs in provision_events.items():
        for e in evs:
            if e["amending_chunk_id"] and e["amend_type"] in ("MODIFY", "REPLACE", "ADD"):
                edge_sig = (b_did, art, cl, pt, e["amending_chunk_id"], e["amend_type"])
                if edge_sig in seen_chain_edges:
                    continue
                seen_chain_edges.add(edge_sig)
                am_cid = e["amending_chunk_id"]
                am_doc = docs_by_id[e["amending_doc_id"]]
                am_exp = provision_overrides.get(am_cid, {}).get("expire_date") or am_doc.get("expire_date")
                article_amendment_chains[f"{b_did}:{art}"].append({
                    "clause": cl,
                    "point": pt,
                    "amend_type": e["amend_type"],
                    "amending_chunk_id": am_cid,
                    "amending_doc_id": e["amending_doc_id"],
                    "amending_doc_identity": e["amending_doc_identity"],
                    "effect_date": e["effect_date"],
                    "expire_date": am_exp,
                })

    output = {
        "stats": {
            "base_docs_with_amendments": len(doc_amend_graph),
            "provision_overrides_count": len(provision_overrides),
            "expire_overrides": expire_override_count,
            "add_overrides": add_override_count,
            "article_chains": len(article_amendment_chains),
        },
        "doc_amendment_graph": dict(doc_amend_graph),
        "provision_overrides": provision_overrides,
        "article_amendment_chains": dict(article_amendment_chains),
    }

    tmp = OUT_PATH.with_suffix(".json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    tmp.replace(OUT_PATH)

    print(
        f"Completed Provision-Level Amendment Mapping in {time.time() - t0:.2f}s: "
        f"{len(doc_amend_graph)} amended base docs, {len(provision_overrides)} chunk overrides "
        f"({expire_override_count} expired/superseded, {add_override_count} added).",
        flush=True,
    )


if __name__ == "__main__":
    build_amendment_map()
