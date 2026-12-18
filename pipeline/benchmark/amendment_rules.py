"""Vietnamese amendment instructions, legal citations and provision matching.

Text rules adapted from commit c93a2de. All inputs come from the Colab bundle.
"""
import bisect
import re
import unicodedata
from collections import Counter, defaultdict

AMEND_TITLE_RE = re.compile(
    r"(sửa\s+đổi|bổ\s+sung|bãi\s+bỏ|hủy\s+bỏ|huỷ\s+bỏ|thay\s+thế|đính\s+chính|ngưng\s+hiệu\s+lực)",
    re.IGNORECASE | re.UNICODE,
)
IDENT_RE = re.compile(
    r"\b(\d+[\.\d]*/\d{4}/[A-ZĐ0-9a-z_-]+|\d+-\w+/\w+|\d+/\d{4}/[A-Za-z]+"
    r"|\d+/[A-ZĐ][A-ZĐ0-9.]*(?:[-/][A-ZĐ0-9]+)+|\d+-[A-ZĐ][A-ZĐ0-9]+)\b"
)
HISTORY_PAREN_RE = re.compile(
    r"\([^()]*?(?<!\w)(?:được|đã)\s+(?:sửa\s+đổi|bổ\s+sung|thay\s+thế|đính\s+chính|hợp\s+nhất|bãi\s+bỏ)[^()]*\)",
    re.IGNORECASE,
)
HISTORY_TAIL_RE = re.compile(
    r"(?<!\w)(?:đã\s+được|được\s+(?:sửa\s+đổi|bổ\s+sung|thay\s+thế|đính\s+chính|hợp\s+nhất))(?!\w)",
    re.IGNORECASE,
)

# One amending verb. Alternation order matters: longer forms first.
VERB_RE = re.compile(
    r"(?<!\w)(?:"
    r"(?P<MODIFY>sửa\s+đổi\s*,?\s*bổ\s+sung|bổ\s+sung\s*,?\s*sửa\s+đổi|sửa\s+đổi)"
    r"|(?P<REPEAL>bãi\s+bỏ|hủy\s+bỏ|huỷ\s+bỏ|bỏ)"
    r"|(?P<REPLACE>thay\s+thế)"
    r"|(?P<SUSPEND>(?:tạm\s+)?ngưng\s+hiệu\s+lực|đình\s+chỉ\s+(?:việc\s+)?thi\s+hành)"
    r"|(?P<CORRECT>đính\s+chính)"
    r"|(?P<ADD>bổ\s+sung)"
    r")(?!\w)",
    re.IGNORECASE,
)
EXPIRING_TYPES = ("MODIFY", "REPLACE", "REPEAL", "SUSPEND")

# Enumerators that open a heading or a chunk text: "Điều 1.", "Khoản 2.", "3.", "a)".
ENUM_RE = re.compile(
    r"^\s*(?:(?:chương|phần|mục)\s+(?:thứ\s+\w+|[ivxlc]+|\d+)[a-z]?\s*[\.:]\s*"
    r"|(?:điều|khoản|điểm|mục)\s+[0-9a-zđ]+(?:\.[0-9a-zđ]+)*\s*[\.:\)]\s*"
    r"|\d+(?:\.\d+)*\s*[\.\)]\s*"
    r"|[a-zđ]\d*\s*\)\s*)",
    re.IGNORECASE,
)
QUOTE_RE = re.compile(r"[“\"][^“”\"\n]{0,300}[”\"]")
# What may stand before the verb of an instruction.
SELF_PRE_RE = re.compile(
    r"^(?:(?:nay|đồng\s+thời|kể\s+từ\s+ngày[^,]{0,80},)\s*)?(?:(?:\w+\s+){1,4}này\s+)?$",
    re.IGNORECASE,
)
PASSIVE_PRE_RE = re.compile(
    r"^(?:(?:các|những)\s+)?(?:điểm|khoản|điều|mục|chương|phụ\s+lục)\s[^;]{0,160}?(?:được|bị|đã\s+được)\s+$",
    re.IGNORECASE,
)
# A repeal of something inside provisions ("Bãi bỏ nội dung «Q» tại khoản 1 Điều 3", "Bỏ hình phạt
# tử hình ở các điều 111, 139", "Bãi bỏ một phần nội dung quy định tại khoản 2"): the object is not a
# provision, an act, or the provision's whole content, and a locative follows.
PARTIAL_REPEAL_RE = re.compile(
    r"(?!\s*(?:toàn\s+bộ\s+)?(?:các\s+|những\s+|một\s+số\s+)?(?:điều|khoản|điểm|tiết|chương|mục|phần|phụ\s+lục"
    r"|nghị|quyết|thông|luật|bộ\s+luật|pháp|chỉ|văn|hiệu\s+lực)(?!\w)"
    # "Bãi bỏ (các) quy định / nội dung (được quy định) tại khoản 1 Điều 2" repeals the whole provision.
    r"|\s*(?:các\s+|những\s+|toàn\s+bộ\s+)?(?:nội\s+dung|quy\s+định|qui\s+định)(?:\s+(?:được\s+)?(?:quy|qui)\s+định)?\s+(?:tại|ở|trong)(?!\w))"
    r"\s*[^,;:]{1,80}?\s(?:ở|tại|trong)\s+(?:các\s+|những\s+)?(?:điều|khoản|điểm|tiết)(?!\w)",
    re.IGNORECASE,
)
PHRASE_RE = re.compile(
    r"gạch\s+đầu\s+dòng|(?<!\w)(?:khổ|câu)\s+(?:thứ|cuối|đầu|\d+)|đoạn\s+(?:thứ\s+|cuối\b|đầu\b)|một\s+phần\s+nội\s+dung|"
    r"cụm\s+từ|từ\s+ngữ|(?<!\w)chữ(?!\w)|(?<!\w)(?:các\s+)?từ\s+«Q»"
    r"|(?:thay\s+thế|bỏ)\s+(?:các\s+)?từ(?!\w)"
    r"|(?<!\w)tên\s+(?:gọi\s+)?(?:của\s+)?(?:điều|chương|mục|khoản)(?!\w)"
    r"|tiêu\s+đề|số\s+thứ\s+tự|ký\s+hiệu"
    r"|«Q»\s*(?:bằng|thành)\s*«Q»",  # "thay thế số “18” thành “21”"
    re.IGNORECASE,
)
CONTAINER_RE = re.compile(
    r"một\s+số\s+(?:điều|khoản|điểm|nội\s+dung|quy\s+định)"
    r"|(?:các|những)\s+(?:điều|khoản|điểm|nội\s+dung)\s+sau",
    re.IGNORECASE,
)
# Where the target list of an instruction ends: what follows is a citation or a position.
TARGET_STOP_RE = re.compile(
    r"(?<!\w)(?:quy\s+định\s+tại|theo\s+quy\s+định|được\s+quy\s+định|kèm\s+theo|về\s+việc|liên\s+quan\s+đến"
    r"|đối\s+với|sau\s+cụm\s+từ|trước\s+cụm\s+từ|đã\s+được|được\s+sửa\s+đổi"
    r"|(?:các\s+|những\s+)?(?:quy\s+định|nội\s+dung)\s+(?:về|có\s+liên\s+quan|liên\s+quan))(?!\w)",
    re.IGNORECASE,
)
ANCHOR_RE = re.compile(
    r"(?<!\w)(?:vào\s+(?:sau|trước|cuối|đầu)|(?:sau|trước)(?=\s+(?:các\s+)?(?:điểm|khoản|điều)\s))(?!\w)", re.IGNORECASE
)
# Where the base-act reference of an instruction ends ("kèm theo Quyết định X" is kept).
REF_STOP_RE = re.compile(
    r"(?<!\w)(?:quy\s+định\s+tại|theo\s+quy\s+định|được\s+quy\s+định|liên\s+quan\s+đến|đối\s+với"
    r"|đã\s+được|được\s+sửa\s+đổi)(?!\w)",
    re.IGNORECASE,
)
LEADING_CITE_RE = re.compile(r"^\s*(?:các\s+|những\s+)?(?:nội\s+dung\s+|quy\s+định\s+)?(?:tại|ở)\s+", re.IGNORECASE)
SELF_REF_RE = re.compile(
    r"(?<!\w)(?:bộ\s+luật|luật|nghị\s+định|nghị\s+quyết|thông\s+tư(?:\s+liên\s+tịch)?|quyết\s+định"
    r"|pháp\s+lệnh|chỉ\s+thị|văn\s+bản)\s+này(?!\w)",
    re.IGNORECASE,
)
# The instruction names its base act itself (a document number or a capitalised law name).
EXPLICIT_REF_RE = re.compile(
    r"\d+/\d{4}/[A-ZĐ]|(?<!\w)(?:Bộ\s+luật|Luật|Pháp\s+lệnh)\s+[A-ZĐÀ-Ỹ]"
    r"|(?i:(?<!\w)(?:nghị\s+định|thông\s+tư(?:\s+liên\s+tịch)?|quyết\s+định|nghị\s+quyết|chỉ\s+thị)\s+số)",
)
TARGET_SELF_REF_RE = re.compile(
    r"(?<!\w)(?:điều|khoản|điểm)\s+[0-9a-zđ.]+(?!\w)\s+(?:của\s+)?" + SELF_REF_RE.pattern,
    re.IGNORECASE,
)

VAL = r"(?:\d+(?:\.\d+)*[a-zđ]?|[a-zđ](?:_\d+|\d*))(?!\w)"
TIET_RE = re.compile(
    r"(?<!\w)tiết\s+([a-zđ]\.\d+(?:\s*(?:,|;|và)\s*(?:tiết\s+)?[a-zđ]\.\d+)*)(?:\s+(?:của\s+|thuộc\s+)?điểm\s+[a-zđ](?!\w))?",
    re.IGNORECASE,
)
LIST_RE = re.compile(
    rf"(?<!\w)(?P<kw>điểm|khoản|điều)\s+(?P<vals>{VAL}"
    rf"(?:\s*(?:,|;|(?:và|hoặc|đến|tới)(?!\w)|-|–)\s*(?:(?P=kw)\s+)?{VAL})*)",
    re.IGNORECASE,
)
VAL_TOKEN_RE = re.compile(rf"(?<!\w)(?:đến|tới)(?!\w)|[-–]|{VAL}", re.IGNORECASE)
VN_POINT_ORDER = "a b c d đ e g h i k l m n o p q r s t u v x y".split()

STRUCT_TOKEN_RE = re.compile(r"^(?:ch\w*|sec\w*|part\w*|muc\w*|nhat|hai|ba|bon|tu|nam|sau|bay|tam|chin|muoi|\d+)$")


def nfc(s: str) -> str:
    # Some numbers are typed with an eth ("147/2001/QÐ-BTC", U+00D0), which looks like Đ (U+0110).
    return unicodedata.normalize("NFC", s or "").replace("Ð", "Đ").replace("ð", "đ")


def norm_space(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


# ---------------------------------------------------------------------------
# Instruction parsing
# ---------------------------------------------------------------------------

def strip_enum(s: str) -> str:
    s = s or ""
    for _ in range(2):
        s2 = ENUM_RE.sub("", s, count=1)
        if s2 == s:
            break
        s = s2
    return s.strip()


def instruction_lead(text: str) -> str:
    """First line of a chunk text, quoted spans masked, cut before 'như sau' / new content."""
    s = nfc(text).strip().split("\n", 1)[0]
    s = QUOTE_RE.sub(" «Q» ", s)
    s = re.split(r"[“\"]", s, maxsplit=1)[0]
    m = re.search(r"(?<!\w)như\s+sau(?!\w)", s, re.IGNORECASE)
    if m:
        s = s[: m.start()]
    return strip_enum(norm_space(s)[:2400])


ARTICLE_HEAD_RE = re.compile(r"\s*Điều\s+\d+[a-zđ]*\s*[.:]", re.IGNORECASE)
# Implementation boilerplate, not an amendment: "Trong quá trình thực hiện, nếu các văn bản dẫn chiếu
# tại Thông tư này được sửa đổi, bổ sung hoặc thay thế bằng văn bản mới thì áp dụng theo văn bản mới".
BOILERPLATE_RE = re.compile(
    r"^trong\s+quá\s+trình\s+(?:thực\s+hiện|triển\s+khai|áp\s+dụng|tổ\s+chức)"
    r"|(?:dẫn\s+chiếu|viện\s+dẫn|tham\s+chiếu)[^.;]{0,200}(?:được|bị)\s+(?:sửa\s+đổi|thay\s+thế|bãi\s+bỏ|hủy\s+bỏ)"
    r"|(?:được|bị)\s+(?:sửa\s+đổi|thay\s+thế)[^.;]{0,100}(?:bằng|theo)\s+(?:các\s+)?văn\s+bản\s+(?:mới|khác)",
    re.IGNORECASE,
)
# Targets inside an appendix, table or form ("khoản 7 mục I Phần III", "khoản 3 Phụ lục I"):
# their clause numbers are not the act's clauses, so they never borrow an article.
APPENDIX_RE = re.compile(
    r"phụ\s+lục|(?<!\w)mục\s+[IVXLC0-9]+(?!\w)|(?<!\w)phần\s+[IVXLC0-9]+(?!\w)|biểu\s+mẫu|(?<!\w)mẫu\s+số"
    r"|(?<!\w)(?:bảng|biểu)\s+(?:số\s+)?[0-9IVX]|danh\s+mục|quy\s+chuẩn|tiêu\s+chuẩn",
    re.IGNORECASE,
)
# "Sửa đổi một số quy định tại Điều 8": the one article a container instruction is about.
CONTAINER_ART_RE = re.compile(r"(?<!\w)(?:tại|của|trong)\s+Điều\s+(\d+[a-zđ]*)(?!\w)", re.IGNORECASE)


def container_article(lead: str, refs: list) -> str | None:
    arts = {a for a, _, _ in refs if a} or set(CONTAINER_ART_RE.findall(lead or ""))
    return next(iter(arts)) if len(arts) == 1 else None


# Where the target part of an instruction line ends: new content after ":", or a purpose /
# description clause ("để thực thi ... Nghị quyết 60/NQ-CP", "quy định tại Điều 1 Nghị định số 69/2008").
TARGET_END_RE = re.compile(
    r":|(?<!\w)(?:(?:nội\s+dung\s+)?đã\s+(?:sửa\s+đổi|bổ\s+sung)|để|theo\s+quy\s+định\s+tại|quy\s+định\s+tại|hướng\s+dẫn\s+(?:tại|về|thi\s+hành))(?!\w)",
    re.IGNORECASE,
)
ACT_WORD_BEFORE_RE = re.compile(r"(?:luật|lệnh|định|tư|tịch|quyết|thị)\s+(?:số[:\s]*)?$", re.IGNORECASE)


def cited_act_numbers(line: str) -> list[str]:
    """Numbers of the acts an instruction line names as its target. History notes
    ("(được sửa đổi, bổ sung tại ... Nghị định số 77/2025/NĐ-CP)", "đã được sửa đổi bởi ..."),
    new content, purpose clauses and form numbers ("mẫu 01-2/GTGT") are left out."""
    text = HISTORY_PAREN_RE.sub(" ", line or "")
    m = HISTORY_TAIL_RE.search(text)
    if m:
        text = text[: m.start()]
    m = TARGET_END_RE.search(text)
    if m:
        text = text[: m.start()]
    return [m.group(1) for m in IDENT_RE.finditer(text) if ACT_WORD_BEFORE_RE.search(text[max(0, m.start() - 30) : m.start()])]


def ident_keys(ident: str, cited: bool = False) -> set[str]:
    """Keys under which two spellings of one act number agree: number/year ("64/2020/QĐ- UBND" vs
    "64/2020/QĐ-UBND"). A cited number without its year ("25/QĐ-UBND") is compared without the
    year, so a known act gets both keys and a cited number only the one it can support."""
    n = re.sub(r"\s+", "", normalize_ident(ident))
    m = re.match(r"\d+/\d{4}", n)
    noyear = "noyear:" + re.sub(r"/\d{4}(?=/)", "", n)
    if cited:
        return {"year:" + m.group(0)} if m else {noyear}
    return {noyear} | ({"year:" + m.group(0)} if m else set())


TRUNC_NUM_RE = re.compile(r"(?<!\w)số\s*(\d[\w/.\-]*)$", re.IGNORECASE)


def embedded_leads(text: str) -> list[str]:
    """Instructions that follow quoted new content inside the same chunk.

    The corpus splits amending acts by the numbering inside the quoted text, so the next
    instruction often ends up after the closing quote of the previous one:
    '... quy định tại các khoản 1, 2 và 3 Điều này.”.\n29. Sửa đổi, bổ sung Điều 32 như sau:'.
    Only lines outside quotes, after a closing quote, are read.
    """
    out = []
    depth, straight, closed = 0, False, False
    for i, line in enumerate(nfc(text).split("\n")):
        if i > 0 and closed and depth == 0 and not straight:
            s = line.strip()
            if s and VERB_RE.search(s[:160]):
                lead = instruction_lead(s)
                if is_instruction(lead):
                    out.append(lead)
        for k, ch in enumerate(line):
            if ch == "“":
                depth += 1
            elif ch == "”":
                depth = max(0, depth - 1)
                closed = True
            elif ch == '"':
                # A straight quote right after text and before punctuation / end of line closes a
                # quote, also one opened with “ or in an earlier chunk ('... Nghị định này.".').
                closing = k > 0 and not line[k - 1].isspace() and re.match(r'[.;,)\]]*(?:\s|$)', line[k + 1 :])
                if straight:
                    straight, closed = False, True
                elif closing:
                    depth, closed = max(0, depth - 1), True
                else:
                    straight = True
    return out


def content_follows(text: str, lead: str) -> bool:
    """Whether new (quoted) content follows the instruction line inside the chunk."""
    t = nfc(text or "")
    i = t.find((lead or "")[:40])
    rest = t[i + len(lead or ""):] if i >= 0 else t
    return bool(re.search(r'[“"«]', rest))


def is_instruction(lead: str) -> bool:
    m = VERB_RE.search(lead or "")
    if not m or m.start() > 200:
        return False
    pre = lead[: m.start()]
    return bool(SELF_PRE_RE.match(pre) or PASSIVE_PRE_RE.match(pre))


def _expand(vals_text: str, kw: str) -> list[str]:
    toks = [t.lower() for t in VAL_TOKEN_RE.findall(re.sub(kw, " ", vals_text, flags=re.IGNORECASE))]
    out: list[str] = []
    i = 0
    while i < len(toks):
        t = toks[i]
        if t in ("đến", "tới", "-", "–"):
            if out and i + 1 < len(toks):
                a, b = out[-1], toks[i + 1]
                if a.isdigit() and b.isdigit() and 0 < int(b) - int(a) <= 80:
                    out.extend(str(x) for x in range(int(a) + 1, int(b) + 1))
                elif a in VN_POINT_ORDER and b in VN_POINT_ORDER and VN_POINT_ORDER.index(b) > VN_POINT_ORDER.index(a):
                    out.extend(VN_POINT_ORDER[VN_POINT_ORDER.index(a) + 1 : VN_POINT_ORDER.index(b) + 1])
                else:
                    out.append(b)
                i += 2
                continue
            i += 1
            continue
        out.append(t)
        i += 1
    seen, uniq = set(), []
    for v in out:
        if v not in seen:
            seen.add(v)
            uniq.append(v)
    return uniq


def parse_refs(text: str) -> list[tuple]:
    """Provision references in a target list -> [(article|None, clause|None, point|None)].

    Vietnamese puts the narrower unit first ("điểm a khoản 2 Điều 5"). The first
    clause of a clause list takes the pending points, the first article of an
    article list takes the pending clauses; later items stand alone.
    """
    text = re.sub(r"(?i)\b(điểm\s+[a-zđ])\.(\d+)", r"\1_\2", text or "")
    text = TIET_RE.sub(
        lambda m: "điểm " + ", ".join(v.replace(".", "_") for v in re.findall(r"[a-zđ]\.\d+", m.group(1), re.I)),
        text or "",
    )
    refs: list[tuple] = []
    pend_points: list[str] = []
    pend_clauses: list[tuple] = []  # (clause, [points])
    for m in LIST_RE.finditer(text or ""):
        kw = m.group("kw").lower()
        vals = _expand(m.group("vals"), m.group("kw"))
        if not vals:
            continue
        if kw == "điểm":
            pend_points.extend(vals)
        elif kw == "khoản":
            pend_clauses.append((vals[0], pend_points))
            pend_clauses.extend((v, []) for v in vals[1:])
            pend_points = []
        else:  # điều
            first = vals[0]
            if pend_clauses:
                for cl, pts in pend_clauses:
                    if pts:
                        refs.extend((first, cl, p) for p in pts)
                    else:
                        refs.append((first, cl, None))
            elif pend_points:
                refs.extend((first, None, p) for p in pend_points)
            else:
                refs.append((first, None, None))
            refs.extend((v, None, None) for v in vals[1:])
            pend_points, pend_clauses = [], []
    for cl, pts in pend_clauses:  # no article named: filled in from context later
        if pts:
            refs.extend((None, cl, p) for p in pts)
        else:
            refs.append((None, cl, None))
    if pend_points and not pend_clauses:
        refs.extend((None, None, p) for p in pend_points)
    return refs


def parse_instruction(lead: str) -> list[dict]:
    """Split an instruction lead into actions, one per amending verb.

    Each action: amend_type, refs, ref_text (where the base act is named),
    container, self_ref.
    """
    if not is_instruction(lead):
        return []
    verbs = list(VERB_RE.finditer(lead))
    actions = []
    for i, m in enumerate(verbs):
        end = verbs[i + 1].start() if i + 1 < len(verbs) else len(lead)
        body = lead[m.end() : end]
        if i == 0 and m.start() > 0 and PASSIVE_PRE_RE.match(lead[: m.start()]):
            body = lead[: m.start()] + " " + body
        elif i > 0 and re.search(r"(?:được|bị|đã)\s*$", lead[: m.start()], re.IGNORECASE):
            continue  # "... đã được sửa đổi theo X": history of the base act, not a new action
        atype = m.lastgroup
        if re.match(r"\s*(?:(?:các|toàn bộ|nội dung|một số)\s+)*(?:phụ lục|biểu mẫu|mẫu số|biểu số|danh mục|bảng số)\b", body, re.I) or re.search(r"(?:khoản|điểm)\s+\w+\s+(?:(?:của|tại)\s+)?phụ lục\b", body, re.I):
            atype = "ANNEX"
        elif re.match(r"\s*tên (?:tài liệu|văn bản|gọi)\b", body, re.I) or PHRASE_RE.search(body) or (atype == "REPEAL" and re.match(r"\s*(?:các\s+)?từ(?!\w)", body, re.I)):
            atype = "PHRASE"
        elif atype == "REPEAL" and PARTIAL_REPEAL_RE.match(body):
            atype = "PHRASE"  # "Bỏ hình phạt tử hình ở các điều 111, 139 ...": part of the text, not the provisions
        body = LEADING_CITE_RE.sub("", body)
        cut = TARGET_STOP_RE.search(body)
        target_text = body[: cut.start()] if cut else body
        if atype != "PHRASE":  # "thay thế khoản 2 Điều 18 bằng khoản 2 mới": the replacement is not a target
            target_text = re.split(r"(?<!\w)bằng(?!\w)", target_text, maxsplit=1, flags=re.IGNORECASE)[0]
        anchor_ctx = None
        am = ANCHOR_RE.search(target_text)
        if am:
            anchor_refs = parse_refs(target_text[am.end() :])
            anchor_ctx = anchor_refs[0] if anchor_refs else None
            target_text = target_text[: am.start()]
        refs = parse_refs(target_text)
        if anchor_ctx:
            refs = [
                (a or anchor_ctx[0], c if (c or a) else anchor_ctx[1], p)
                for a, c, p in refs
            ]
        rcut = REF_STOP_RE.search(body)
        ref_text = body[: rcut.start()] if rcut else body
        actions.append({
            "amend_type": atype,
            "refs": refs,
            "ref_text": ref_text,
            "container": bool(CONTAINER_RE.search(body)),
            # "khoản 2 Điều 5 Nghị định này": the instruction points at the amending act itself
            "self_ref": bool(TARGET_SELF_REF_RE.search(ref_text)),
        })
    # A bare point ("sửa đổi điểm c và bổ sung điểm l vào khoản 14") takes the clause of the
    # next action's point; a bare clause or point takes the next action's article.
    for i, act in enumerate(actions):
        if any(a is None and c is None and p for a, c, p in act["refs"]):
            nxt = next((r for later in actions[i + 1 :] for r in later["refs"] if r[1] and r[2]), None)
            if nxt:
                act["refs"] = [(a or nxt[0], nxt[1], p) if (a is None and c is None and p) else (a, c, p)
                               for a, c, p in act["refs"]]
    for i, act in enumerate(actions):
        if any(a is None for a, _, _ in act["refs"]):
            nxt = next((r[0] for later in actions[i + 1 :] for r in later["refs"] if r[0]), None)
            if nxt:
                act["refs"] = [(a or nxt, c, p) for a, c, p in act["refs"]]
    return actions


# ---------------------------------------------------------------------------
# Base-act resolution
# ---------------------------------------------------------------------------

def normalize_ident(ident: str) -> str:
    s = nfc(ident).strip().lower()
    return re.sub(
        r"^(?:(?:bộ\s+luật|luật|nghị\s+định|thông\s+tư(?:\s+liên\s+tịch)?|quyết\s+định|nghị\s+quyết|chỉ\s+thị|pháp\s+lệnh)\s+)?(?:số[:\s]+)?",
        "",
        s,
    ).strip()


def doc_tier(doc: dict) -> int:
    ident = (doc.get("doc_identity") or "").lower()
    dtype = (doc.get("document_type") or "").lower()
    if any(k in ident for k in ("ubnd", "hđnd")):
        return 1
    if dtype in ("hiến pháp", "bộ luật", "luật", "pháp lệnh") or "/qh" in ident or "ubtvqh" in ident:
        return 4
    if dtype == "nghị định" or "nđ-cp" in ident or "nq-cp" in ident or "ttg" in ident:
        return 3
    return 2


def law_title_key(title: str) -> str:
    t = norm_space(nfc(title)).lower()
    t = re.sub(r"\s+số\s+(?:không\s+số|\S+)$", "", t)
    t = re.sub(r"\s+(?:năm\s+)?\d{4}$", "", t)
    return t.rstrip(". ").strip()


def build_title_index(title_map: dict) -> dict:
    """{first two words: [(key, docs)] longest key first}, for prefix matching of law names."""
    index = defaultdict(list)
    for key, docs in title_map.items():
        index[" ".join(key.split()[:2])].append((key, docs))
    for bucket in index.values():
        bucket.sort(key=lambda kv: len(kv[0]), reverse=True)
    return dict(index)


# Keep capitalized place names, without swallowing the next word ("tỉnh
# Quảng Bình ban hành") or the title of the next document.
LOC_RE = re.compile(
    r"(?i:\b(?:tỉnh|thành\s+phố|tp\.?)\s+)"
    r"([A-ZĐÀ-ÝĂƠƯẠ-Ỹ][^\W\d_]+(?:[ -]+[A-ZĐÀ-ÝĂƠƯẠ-Ỹ][^\W\d_]+){0,2})"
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
    return {norm_space(m[1]).casefold() for m in LOC_RE.finditer(text or "")}


def _title_tokens(text: str) -> set[str]:
    toks = re.findall(r"[a-zà-ỹđ]{2,}", (text or "").lower())
    return {t for t in toks if t not in DISAMBIG_STOPWORDS}


ORGAN_PROV_RE = re.compile(r"(?:tỉnh|thành\s+phố|tp\.?)\s+(.+)$", re.IGNORECASE)
# Since 1 July 2025 (Nghị quyết 202/2025/QH15) the merged province amends and repeals the acts
# of the provinces it absorbed. Thừa Thiên Huế became Thành phố Huế on 1 January 2025. Vĩnh Phú
# (split in 1997) still appears as a misspelling of Vĩnh Phúc in recent metadata.
PROVINCE_ALIASES = {"thua thien hue": "hue", "vinh phu": "vinh phuc"}
MERGED_2025 = {
    "ha giang": "tuyen quang", "yen bai": "lao cai", "bac kan": "thai nguyen", "vinh phuc": "phu tho",
    "hoa binh": "phu tho", "bac giang": "bac ninh", "thai binh": "hung yen", "hai duong": "hai phong",
    "ha nam": "ninh binh", "nam dinh": "ninh binh", "quang binh": "quang tri", "quang nam": "da nang",
    "kon tum": "quang ngai", "binh dinh": "gia lai", "ninh thuan": "khanh hoa", "dak nong": "lam dong",
    "binh thuan": "lam dong", "phu yen": "dak lak", "binh duong": "ho chi minh",
    "ba ria vung tau": "ho chi minh", "binh phuoc": "dong nai", "long an": "tay ninh",
    "soc trang": "can tho", "hau giang": "can tho", "ben tre": "vinh long", "tra vinh": "vinh long",
    "tien giang": "dong thap", "bac lieu": "ca mau", "kien giang": "an giang",
}
MERGER_DATE = "2025-07-01"


def _fold(s: str) -> str:
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "d"))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return norm_space(re.sub(r"[^a-z0-9]+", " ", s))


def organ_keys(names: list[str]) -> set[str]:
    """'HĐND tỉnh Tiền Giang' and 'UBND tỉnh Tiền Giang' -> {'prov:tien giang'}; 'Bộ Tài chính' -> {'org:bo tai chinh'}.

    Names are folded to ASCII so that "Đắk Lắk" / "Đăk Lăk" and "Hòa" / "Hoà" agree.
    """
    keys = set()
    for n in names or []:
        n = norm_space(nfc(n))
        m = ORGAN_PROV_RE.search(n)
        if m:
            prov = _fold(m.group(1))
            keys.add("prov:" + PROVINCE_ALIASES.get(prov, prov))
        else:
            keys.add("org:" + _fold(n))
    return keys


def amending_organs(doc: dict) -> set[str]:
    """Issuing bodies whose acts `doc` may amend: its own, plus absorbed provinces after the 2025 merger."""
    own = doc.get("organs") or set()
    if (doc.get("effect_date") or "") < MERGER_DATE:
        return own
    news = {k[5:] for k in own if k.startswith("prov:")}
    return own | {f"prov:{old}" for old, new in MERGED_2025.items() if new in news}


def _pick_disambiguated_candidate(cands: list[dict], context_text: str, self_doc: dict, own_text: str = "",
                                  cite_date: str | None = None) -> dict | None:
    if not cands:
        return None
    # Issuing body (doc_organs.json.gz): a province amends only its own acts, and numbers such as
    # 09/2021/NQ-HĐND are reused by dozens of provinces, sometimes under the same title.
    self_org = amending_organs(self_doc)
    # "... Quyết định số 15/2024/QĐ-UBND của UBND tỉnh Yên Bái": the province the citation itself names.
    # LOC_RE may run into the next capitalised word ("tỉnh Đắk Lắk Về việc"), so match by prefix.
    named = [_fold(loc) for loc in _extract_localities(own_text)]

    def names_place(d):
        provs = [k[5:] for k in d.get("organs") or () if k.startswith("prov:")]
        return any(n == p or n.startswith(p + " ") or PROVINCE_ALIASES.get(n) == p for n in named for p in provs)

    def same_org(d):
        return bool(self_org and d.get("organs") and d["organs"] & self_org)

    if named and any(names_place(d) for d in cands):
        cands = [d for d in cands if names_place(d)]
    if self_org:
        same = [d for d in cands if same_org(d)]
        if len(same) == 1:
            return same[0]
        if same:
            cands = same
        elif (doc_tier(self_doc) == 1 and any(k.startswith("prov:") for k in self_org)
              and all(doc_tier(d) == 1 and d.get("organs") for d in cands)):
            return None  # another province's act (a district-level issuer label proves nothing)
    # "Quyết định số 18/2012/QĐ-UBND ngày 13 tháng 6 năm 2012": the citation's own issue date.
    if cite_date and len(cands) > 1:
        dated = [d for d in cands if d.get("issue_date") == cite_date]
        if len(dated) == 1:
            return dated[0]
        if dated:
            cands = dated
    full_ctx = f"{self_doc.get('document_title', '')}. {context_text or ''}"
    ctx_locs, ctx_toks = _extract_localities(full_ctx), _title_tokens(full_ctx)
    scored = []
    for d in cands:
        title = d.get("document_title", "")
        locs, toks = _extract_localities(title), _title_tokens(title)
        if ctx_locs and locs and not ctx_locs & locs:
            continue
        same_place = 2 if names_place(d) else int(bool(ctx_locs & locs) or same_org(d))
        overlap = len(ctx_toks & toks)
        coverage = overlap / max(1, len(toks))
        # Local numbers recur across provinces. Missing province evidence
        # requires a distinctive title, even if only one candidate survived.
        if doc_tier(d) == 1 and not same_place and (overlap < 5 or coverage < 0.85):
            continue
        scored.append(((same_place, overlap, coverage), d))
    if not scored:
        return None
    scored.sort(key=lambda pair: pair[0], reverse=True)
    score, best = scored[0]
    if len(scored) > 1 and doc_tier(best) == 1 and score[0] == scored[1][0][0] and score[1] - scored[1][0][1] < 2:
        return None
    if len(scored) > 1 and (score == scored[1][0] or not (score[0] or score[1])):
        return None
    return best


_NAME_CONT_WORDS = {"số", "năm", "ngày", "như", "được", "đã", "hiện", "sửa", "để", "thì", "có", "quy", "đối", "do"}
_ACT_FIRST_WORDS = {"luật", "bộ", "pháp", "nghị", "thông", "quyết", "chỉ", "các", "những"}


def _law_name_ends(after: str) -> bool:
    """True if a law name may end where 'after' starts.

    Stops "Luật Quy hoạch đô thị" from matching inside "Luật Quy hoạch đô thị và nông thôn"
    and "Luật Thuế xuất khẩu" inside "Luật Thuế xuất khẩu, thuế nhập khẩu".
    """
    if not after.strip() or re.match(r"\s*(?:[.;:)\]”\"]|\d)", after):
        return True
    if after[:1].isalnum() or after[:1] == "_":
        return False
    m = re.match(r"\s*(,)?\s*(\w+)(?:\s+(\w+))?", after)
    if not m:
        return True
    comma, w1, w2 = m.group(1), m.group(2), m.group(3) or ""
    if w1 in ("và", "hoặc"):
        return w2 in _ACT_FIRST_WORDS
    if comma:
        return w1 in _ACT_FIRST_WORDS or w1 in ("và", "được", "đã", "số", "năm", "ngày")
    return w1 in _NAME_CONT_WORDS


def resolve_law_names(text: str, self_doc: dict, title_index: dict) -> list[str]:
    """Law names in text, matched as the longest known title (commas allowed)."""
    low = norm_space(nfc(text)).lower()
    self_eff = self_doc.get("effect_date") or "9999-12-31"
    self_tier = doc_tier(self_doc)
    out: list[str] = []
    for m in re.finditer(r"(?<!\w)(?:bộ\s+luật|luật|pháp\s+lệnh)(?!\w)", low):
        rest = low[m.start() : m.start() + 220]
        bucket = title_index.get(" ".join(rest.split()[:2]), [])
        for key, docs in bucket:
            if not rest.startswith(key):
                continue
            if not _law_name_ends(rest[len(key) :]):
                continue
            tail = rest[len(key) : len(key) + 40]
            ym = re.match(r"\s*(?:số\s+(\S*?/((?:19|20)\d{2})/\S*)|(?:năm\s+)?((?:19|20)\d{2})(?!\d))", tail)
            req_year = None
            if ym:
                # "... Luật X số 5/2024/QH15" at the end of an amending title is the amending act's own number.
                own = ym.group(1) and normalize_ident(ym.group(1)).rstrip(".,;") == normalize_ident(self_doc.get("doc_identity", ""))
                req_year = None if own else (ym.group(2) or ym.group(3))
            valid = [
                d for d in docs
                if d["doc_id"] != self_doc["doc_id"]
                and doc_tier(d) <= self_tier
                and d["effect_date"]
                and d["effect_date"] <= self_eff
                and (not d["expire_date"] or d["expire_date"] >= self_eff[:4] + "-01-01")
                and (
                    not req_year
                    or req_year in d.get("document_title", "")
                    or f"/{req_year}/" in (d.get("doc_identity") or "")
                )
            ]
            valid.sort(key=lambda x: x["effect_date"], reverse=True)
            if valid and valid[0]["doc_id"] not in out:
                out.append(valid[0]["doc_id"])
            break
    return out


class IdentityIndex(defaultdict):
    def __init__(self):
        super().__init__(list)
        self.sorted_keys = None


def _ident_prefix_lookup(ident_map: dict, prefix: str) -> list[dict]:
    if len(prefix) < 9:
        return []
    if isinstance(ident_map, IdentityIndex):
        if ident_map.sorted_keys is None:
            ident_map.sorted_keys = sorted(ident_map)
        keys = ident_map.sorted_keys
    else:
        keys = sorted(ident_map)
    i = bisect.bisect_left(keys, prefix)
    hits = []
    while i < len(keys) and keys[i].startswith(prefix):
        hits.append(keys[i])
        i += 1
    docs = {d["doc_id"]: d for k in hits for d in ident_map[k]}
    return list(docs.values()) if len(docs) == 1 else []


CITE_DATE_RE = re.compile(
    r"\s*,?\s*(?:ban\s+hành\s+)?ngày\s+(\d{1,2})\s*(?:tháng\s*|[/.-])\s*(\d{1,2})\s*(?:,?\s*năm\s*|[/.-])\s*(\d{4})",
    re.IGNORECASE,
)


def citation_date(after: str) -> str | None:
    """' ngày 13 tháng 6 năm 2012 của ...' or ' ngày 13/6/2012' right after a number -> '2012-06-13'."""
    m = CITE_DATE_RE.match(after or "")
    if not m or not (1 <= int(m[1]) <= 31 and 1 <= int(m[2]) <= 12):
        return None
    return f"{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}"


def resolve_target_docs(text: str, self_doc: dict, ident_map: dict, title_index: dict, context_text: str = "") -> list[str]:
    """Base acts named in text: by document number first, else by law name."""
    if not text:
        return []
    text = nfc(text)
    text = HISTORY_PAREN_RE.sub(" ", text)
    text = re.sub(r"(?<=[0-9A-ZĐ])\s*/\s*(?=[0-9A-ZĐ])", "/", text)  # "23/2017/ NQ-HĐND"
    m_verb = AMEND_TITLE_RE.search(text)
    search_text = text[m_verb.start() :] if m_verb else text
    # "Luật X số 50/2005/QH11 đã được sửa đổi, bổ sung một số điều theo Luật số 36/2009/QH12, ...":
    # what follows the base act is its history.
    hist = HISTORY_TAIL_RE.search(search_text)
    if hist and EXPLICIT_REF_RE.search(search_text[: hist.start()]):
        search_text = search_text[: hist.start()]
    self_eff = self_doc.get("effect_date") or "9999-12-31"
    self_norm = normalize_ident(self_doc.get("doc_identity", ""))
    self_tier = doc_tier(self_doc)
    matched_ids: list[str] = []

    for m in IDENT_RE.finditer(search_text):
        raw_id = m.group(1)
        if re.match(r"^\d{1,2}/\d{1,2}/\d{4}$", raw_id):
            continue
        nid = normalize_ident(raw_id)
        if not nid or nid in ("không số", "khong so") or nid == self_norm:
            continue
        cands = ident_map.get(raw_id.lower()) or ident_map.get(nid, [])
        if not cands and m.end() >= len(search_text.rstrip()) - 1:
            cands = _ident_prefix_lookup(ident_map, nid)  # heading cut mid-number: "54/2025/TT-NHN"
        cands = [d for d in cands if d["doc_id"] != self_doc["doc_id"] and doc_tier(d) <= self_tier]
        valid = [d for d in cands if (not d["effect_date"] or d["effect_date"] <= self_eff)
                 and (not d.get("expire_date") or self_eff < d["expire_date"])]
        chosen = _pick_disambiguated_candidate(valid, f"{context_text}. {text}", self_doc, own_text=text,
                                               cite_date=citation_date(search_text[m.end():]))
        if chosen and chosen["doc_id"] not in matched_ids:
            matched_ids.append(chosen["doc_id"])

    if not matched_ids and not any(normalize_ident(n) != self_norm for n in cited_act_numbers(search_text)):
        matched_ids = resolve_law_names(search_text, self_doc, title_index)
    return matched_ids


ACT_CITE_RE = re.compile(
    r"(?<!\w)(?:bộ\s+luật|luật|pháp\s+lệnh|nghị\s+định|nghị\s+quyết|thông\s+tư(?:\s+liên\s+tịch)?|quyết\s+định|chỉ\s+thị)\s+số",
    re.IGNORECASE,
)


def split_targets_by_act(ref_text: str, self_doc: dict, ident_map: dict, title_index: dict,
                         context_text: str = "") -> list[tuple[str, list, list]]:
    """One instruction, several acts: each act takes the provisions written before it.

    "Thay thế Điều 49 Nghị định số 59/2015/NĐ-CP và khoản 15 Điều 1 Nghị định số 42/2017/NĐ-CP"
    -> [(59/2015, [Điều 49], []), (42/2017, [khoản 15 Điều 1], [])]. Returns [] when a part
    cannot be tied to exactly one act; provisions of an act missing from the corpus are dropped.
    """
    text = HISTORY_PAREN_RE.sub(" ", nfc(ref_text or ""))
    cuts = [m.end() for m in IDENT_RE.finditer(text)
            if ACT_WORD_BEFORE_RE.search(text[max(0, m.start() - 30) : m.start()])]
    if len(cuts) < 2:
        return []
    out, start = [], 0
    for end in cuts:
        seg, start = text[start:end], end
        chapters = (parse_chapter_repeal(seg) or (None, []))[1]
        body = LEADING_CITE_RE.sub("", re.sub(r"^[\s,;]*(?:và|hoặc)?\s*", "", seg))
        cut = TARGET_STOP_RE.search(body)
        body = body[: cut.start()] if cut else body
        first = LIST_RE.search(body)
        if first and re.search(r"(?<!\w)(?:được|bị)(?!\w)", body[: first.start()], re.IGNORECASE):
            continue  # "... ngày 26/3/2015 được sửa đổi, bổ sung tại Điều 1 Thông tư số 30/2016": history
        refs = parse_refs(body)
        if not refs and not chapters:
            continue
        if len(ACT_CITE_RE.findall(seg)) > 1:
            return []  # an act citation the cuts missed: the provisions could belong to either
        docs = resolve_target_docs(seg, self_doc, ident_map, title_index, context_text=context_text)
        if len(docs) > 1:
            return []
        if docs:
            out.append((docs[0], refs, chapters))
    return out


# ---------------------------------------------------------------------------
# Base chunk matching
# ---------------------------------------------------------------------------

def chunk_locator(chunk_id: str, doc_id: str):
    """(part, article, clause, point) as strings, read from the chunk id.

    The text prefix may use integers for Điều 31a and Điều 31,
    or khoản 2.6 and khoản 2, look the same there; the id keeps them apart.
    part is "main" or "attached" (a regulation issued with a decision: "_qdinh_").
    """
    rest = chunk_id[len(doc_id) + 1 :] if chunk_id.startswith(doc_id + "_") else chunk_id
    part = "main"
    art = cl = pt = None
    for tok in rest.split("_"):
        if art is None:
            m = re.fullmatch(r"a(\d+[a-zđ]*)", tok)
            if m:
                art = m.group(1)
            elif tok and not STRUCT_TOKEN_RE.match(tok):
                part = "attached"
            continue
        if cl is None and pt is None:
            m = re.fullmatch(r"c(\d+(?:\.\d+)*[a-zđ]*)", tok)
            if m:
                cl = m.group(1)
                continue
        if pt is None:
            m = re.fullmatch(r"p([a-zđ]\w*)", tok)
            if m:
                pt = m.group(1)
        elif "_" not in pt and tok.isdigit():
            pt = f"{pt}_{tok}"  # sub-point: ..._pb_9 is tiết b.9
    return part, art, cl, pt


def _roman_or_int(tok: str) -> int | None:
    tok = tok.lower()
    if tok.isdigit():
        return int(tok)
    vals = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100}
    if not tok or any(c not in vals for c in tok):
        return None
    total = 0
    for i, c in enumerate(tok):
        v = vals[c]
        total += -v if i + 1 < len(tok) and vals[tok[i + 1]] > v else v
    return total


def chunk_chapter(chunk_id: str, doc_id: str):
    """(prefix, chapter, section) read from the chunk id: ..._partthu_bay_chxxxvi_sec1_a437 ->
    ("partthu_bay", 36, 1). prefix holds the part / attached-document tokens before the chapter."""
    rest = chunk_id[len(doc_id) + 1 :] if chunk_id.startswith(doc_id + "_") else chunk_id
    prefix, ch, sec = [], None, None
    for tok in rest.split("_"):
        m = re.fullmatch(r"ch(\d+|[ivxlc]+)", tok)
        if m and ch is None:
            ch = _roman_or_int(m.group(1))
            continue
        m = re.fullmatch(r"sec(\d+|[ivxlc]+)", tok)
        if m and ch is not None and sec is None:
            sec = _roman_or_int(m.group(1))
            continue
        if re.fullmatch(r"a\d+[a-zđ]*", tok) or ch is not None:
            break
        prefix.append(tok)
    return "_".join(prefix), ch, sec


# "Bãi bỏ Chương II và khoản 1 Điều 44", "Bãi bỏ Chương I, V của Nội quy ...", "Bãi bỏ mục 3 Chương 3".
CHAPTER_VERB_RE = re.compile(
    r"^(?:(?:bộ\s+luật|luật|pháp\s+lệnh|nghị\s+định|nghị\s+quyết|thông\s+tư(?:\s+liên\s+tịch)?|quyết\s+định)\s+này\s+)?"
    r"(Bãi\s+bỏ|Ngưng\s+hiệu\s+lực(?:\s+thi\s+hành)?)\s+(?:toàn\s+bộ\s+)?(?:các\s+)?(?=(?:Mục\s+\w+\s+(?:của\s+)?)?Chương\s)",
    re.IGNORECASE,
)
CHAPTER_ITEM_RE = re.compile(
    r"(?:(?i:mục)\s+(\d+|[IVXLC]+)\s+(?:(?i:của)\s+)?)?(?i:chương)\s+((?:\d+|[IVXLC]+)(?:\s*(?:,|và)\s*(?:\d+|[IVXLC]+)(?!\w))*)(?!\w)"
)
CHAPTER_SKIP_RE = re.compile(r"phụ\s+lục|biểu|danh\s+mục|mẫu|(?<!\w)phần(?!\w)", re.IGNORECASE)


def parse_chapter_repeal(line: str):
    """(amend_type, [(chapter, section|None)]) for a repeal / suspension of whole chapters or
    sections of an act; None otherwise. Chapters inside appendices or parts are left out."""
    m = CHAPTER_VERB_RE.match(line or "")
    if not m or CHAPTER_SKIP_RE.search(line):
        return None
    atype = "REPEAL" if m.group(1).lower().startswith("bãi") else "SUSPEND"
    items = []
    pos = m.end()
    while True:
        it = CHAPTER_ITEM_RE.match(line, pos)
        if not it:
            break
        sec = _roman_or_int(it.group(1)) if it.group(1) else None
        for tok in re.split(r"\s*(?:,|và)\s*", it.group(2)):
            ch = _roman_or_int(tok)
            if ch:
                items.append((ch, sec))
        sep = re.match(r"\s*(?:,|;|và)\s*", line[it.end():])
        if not sep:
            break
        pos = it.end() + sep.end()
    return (atype, items) if items else None


def match_chapter(base_chunks: list[tuple], doc_id: str, ch: int, sec: int | None, prefer_attached: bool) -> list[str]:
    located = [(cid, part, *chunk_chapter(cid, doc_id)) for cid, part, *_ in base_chunks]
    hits = [(cid, part, pre) for cid, part, pre, c_ch, c_sec in located if c_ch == ch and (sec is None or c_sec == sec)]
    parts = {p for _, p, _ in hits}
    if len(parts) > 1:
        keep = "attached" if prefer_attached else "main"
        hits = [h for h in hits if h[1] == keep]
    prefixes = {pre for _, _, pre in hits}
    if len(prefixes) != 1:  # none, or chapter numbers restart per part: ambiguous
        return []
    pre = next(iter(prefixes))
    # The corpus sometimes numbers sections wrongly (Mục 1 and 2 both "sec1", then "sec3"):
    # chapters / sections up to the one named must all be present.
    chapters = {c_ch for _, _, p, c_ch, _ in located if p == pre and c_ch}
    if not set(range(1, ch + 1)) <= chapters:
        return []
    if sec is not None:
        secs = {c_sec for _, _, p, c_ch, c_sec in located if p == pre and c_ch == ch and c_sec}
        if not set(range(1, sec + 1)) <= secs:
            return []
    return [cid for cid, _, _ in hits]


def match_chunks(base_chunks: list[tuple], art: str, cl: str | None, pt: str | None, prefer_attached: bool) -> list[str]:
    # Chunk ids spell "đ" as "dd" (..._c2_pdd, Điều 52đ -> a52dd); compare both sides the same way.
    def _n(x):
        return x.lower().replace("đ", "dd") if x is not None else None

    art, cl, pt = _n(art), _n(cl), _n(pt)
    hits = []
    num_pt = pt is not None and re.fullmatch(r"\d+(?:\.\d+)*", pt)
    for cid, part, c_art, c_cl, c_pt in base_chunks:
        c_art, c_cl, c_pt = _n(c_art), _n(c_cl), _n(c_pt)
        if c_art is None or c_art != art:
            continue
        if num_pt:
            # "điểm 3 khoản 3" / "điểm 2.1 khoản 2" are numbered like sub-clauses: chunk ..._c3.3
            want = pt if ("." in pt or not cl) else f"{cl}.{pt}"
            if c_cl and (c_cl == want or c_cl.startswith(want + ".")):
                hits.append((cid, part))
            continue
        if cl is not None and not (c_cl and (c_cl == cl or c_cl.startswith(cl + "."))):
            continue
        if pt is not None and cl is None and c_cl is not None:
            continue
        if pt is not None and not (
            c_pt and (c_pt == pt or c_pt.startswith(pt + "_")
                      or ("_" not in pt and c_pt.startswith(pt) and c_pt[len(pt) :].isdigit()))
        ):
            continue
        hits.append((cid, part))
    parts = {p for _, p in hits}
    if len(parts) > 1:
        keep = "attached" if prefer_attached else "main"
        hits = [h for h in hits if h[1] == keep]
    return [cid for cid, _ in hits]


# ---------------------------------------------------------------------------
# Per-document extraction
# ---------------------------------------------------------------------------

def extract_doc_events(doc_obj: dict, d_meta: dict, docs_by_id: dict, ident_map: dict, title_index: dict, stats: Counter) -> list[dict]:
    """Amendment events found in one document: dicts with base_doc_id, article,
    clause, point, amend_type, amending_chunk_id, prefer_attached."""
    chunks = doc_obj.get("chunks", [])
    title = d_meta["document_title"]
    amend_title = bool(AMEND_TITLE_RE.search(title))
    title_targets: list[str] = []
    title_named = 0
    if amend_title:
        scope = title[AMEND_TITLE_RE.search(title).start() :]
        stop = REF_STOP_RE.search(scope)  # "... được sửa đổi theo Thông tư Y": history, not a target
        scope = scope[: stop.start()] if stop else scope
        title_targets = resolve_target_docs(scope, d_meta, ident_map, title_index)
        own = normalize_ident(d_meta.get("doc_identity", ""))
        named_idents = {normalize_ident(m.group(1)) for m in IDENT_RE.finditer(scope)} - {own}
        named_acts = len(re.findall(
            r"(?<!\w)(?:bộ\s+luật|luật|pháp\s+lệnh|nghị\s+định|thông\s+tư|quyết\s+định|nghị\s+quyết)(?!\w)", scope, re.I))
        plural = re.search(r"(?<!\w)(?:các|những)\s+(?:luật|nghị\s+định|thông\s+tư|quyết\s+định|nghị\s+quyết|văn\s+bản)", scope, re.I)
        # Document numbers name the base acts; law words alone count only when there is no number
        # ("... của Nghị định số 126/2020/NĐ-CP quy định chi tiết Luật Quản lý thuế" names one act).
        title_named = max(len(title_targets), len(named_idents) if named_idents else named_acts, 2 if plural else 0)

    parsed = []
    instr_prefixes = set()
    for ch in chunks:
        text = ch.get("text", "") or ""
        hp = [nfc(h) for h in (ch.get("hierarchy_path") or [])]
        if (not amend_title and not VERB_RE.search(text[:220]) and not (len(hp) > 1 and VERB_RE.search(hp[-1]))
                and not (("”" in text or '"' in text) and VERB_RE.search(text))):  # instruction after quoted content
            parsed.append(None)
            continue
        lead = instruction_lead(text)
        if re.match(r"^(?:khi|nếu|trong trường hợp|trường hợp)\b", lead, re.I):
            stats["skip_conditional"] += 1
            lead = ""
        elif BOILERPLATE_RE.search(lead) and not VERB_RE.match(lead):
            stats["skip_boilerplate"] += 1
            lead = ""
        elif not is_instruction(lead) and len(hp) > 1:
            lead = instruction_lead(hp[-1])
        actions = parse_instruction(lead)
        for a in actions:
            a["line"] = lead
            a["content_follows"] = content_follows(text, lead)
        if actions:
            for k in range(2, len(hp)):
                instr_prefixes.add(tuple(hp[:k]))
        emb = embedded_leads(text) if "\n" in text else []
        extra = [dict(a, line=e, content_follows=content_follows(text, e)) for e in emb for a in parse_instruction(e)]
        for line in [lead] + emb:
            chap = parse_chapter_repeal(line)
            if chap:
                extra.append({"amend_type": chap[0], "refs": [], "chapters": chap[1], "ref_text": line, "line": line,
                              "container": False, "self_ref": bool(SELF_REF_RE.search(line)), "content_follows": True})
        if extra:
            stats["embedded_instructions"] += 1
        parsed.append((hp, lead, actions + extra))

    heading_cache: dict[str, tuple] = {}

    def heading_info(h: str):
        if h not in heading_cache:
            lead = instruction_lead(h)
            acts = parse_instruction(lead)
            refs = [r for a in acts for r in a["refs"] if r[0]]
            if acts and not refs:
                art_h = container_article(lead, [])
                refs = [(art_h, None, None)] if art_h else []
            docs = resolve_target_docs(h, d_meta, ident_map, title_index, context_text=title) if acts else []
            explicit = bool(acts) and bool(EXPLICIT_REF_RE.search(strip_enum(h)))
            cut = TRUNC_NUM_RE.search(h.rstrip())
            if acts and not docs and cut and not IDENT_RE.fullmatch(cut.group(1)):
                # The corpus cuts long headings mid-number ("... kèm theo Quyết định số 13/201"):
                # take the act the title names if its number starts the same way.
                pref = normalize_ident(cut.group(1))
                docs = [d for d in title_targets
                        if normalize_ident(docs_by_id[d]["doc_identity"]).startswith(pref)]
                explicit = False
            heading_cache[h] = (refs, docs, explicit)
        return heading_cache[h]

    # Reading-order context. The corpus nests chunks under the numbering of quoted new content
    # ('Khoản 4. "Không vì mục tiêu lợi nhuận"'), which hides the instruction that names the
    # article or the base act. When the headings give nothing, the last article / base act
    # named earlier in the same section is used. A section is the outermost article heading
    # ("Điều 2. Sửa đổi ... Nghị định số 158/2013/NĐ-CP"); a new section that is itself an
    # instruction resets the context, while a heading of quoted content ("Điều 23c. Vi phạm ...")
    # continues the current one.
    seq_docs: list[str] = []
    seq_art = None
    seq_key = None

    def top_key(hp):
        for h in hp[1:]:
            if ARTICLE_HEAD_RE.match(h):
                return h
        return hp[1] if len(hp) > 1 else ""

    def is_section_instruction(key):
        return bool(key) and is_instruction(instruction_lead(key))

    own_ident = normalize_ident(d_meta.get("doc_identity") or "")

    def names_other_act(line: str, docs: list[str]) -> bool:
        """The instruction cites an act by number as its target, and it is none of `docs`."""
        own = ident_keys(own_ident)
        cited = [ident_keys(i, cited=True) for i in cited_act_numbers(line)]
        cited = [k for k in cited if not k & own]
        if not cited:
            return False
        known = set().union(*(ident_keys(docs_by_id[d]["doc_identity"]) for d in docs)) if docs else set()
        return not any(k & known for k in cited)

    def may_carry(hp):
        top = top_key(hp)
        return seq_key is not None and (top == seq_key or not is_section_instruction(top))

    events = []
    # "Sửa đổi Điều 88 như sau:" with no new text, then "a) Sửa đổi khoản 2 ...": the whole-article
    # line only frames the items under it. Its events are dropped once an item borrows its article.
    framing: dict[str, list[int]] = {}
    drop: set[int] = set()
    for ch, item in zip(chunks, parsed):
        key = top_key([nfc(h) for h in (ch.get("hierarchy_path") or [])])
        if key != seq_key and is_section_instruction(key):
            seq_docs, seq_art, seq_key = [], None, None
            framing.clear()
        if not item or not item[2]:
            continue
        hp, lead, actions = item
        if tuple(hp) in instr_prefixes and is_instruction(lead):
            stats["container_by_children"] += 1
            art_c = container_article(lead, [r for act in actions for r in act["refs"]])
            if art_c:
                seq_art, seq_key = art_c, top_key(hp)
            continue
        # Context from ancestor headings (nearest first): article/clause and base act.
        ctx_art = ctx_cl = None
        ctx_docs: list[str] = []
        ctx_missing = False  # nearest heading names a base act that is not in the corpus
        for depth, h in enumerate(reversed(hp[1:])):
            refs, docs, explicit = heading_info(h)
            arts = {r[0] for r in refs}
            if depth > 0 and ctx_art is None and len(arts) == 1:
                ctx_art = next(iter(arts))
                cls = {r[1] for r in refs if r[1]}
                if len(cls) == 1 and all(r[1] for r in refs):
                    ctx_cl = next(iter(cls))
            if not ctx_docs and not ctx_missing:
                if docs:
                    ctx_docs = docs
                elif explicit:
                    ctx_missing = True
        ctx_text = " ".join([title] + hp[1:] + [lead]).lower()
        prefer_attached = bool(re.search(r"kèm\s+theo|quy\s+định\s+ban\s+hành|quy\s+chế\s+ban\s+hành|điều\s+lệ", ctx_text))

        seg_docs = [
            resolve_target_docs(a["ref_text"], d_meta, ident_map, title_index, context_text=title) if (a["refs"] or a.get("chapters") or a["amend_type"] in ("ANNEX", "PHRASE", "CORRECT")) else []
            for a in actions
        ]
        for i, act in enumerate(actions):
            atype = act["amend_type"]
            stats[f"action_{atype}"] += 1
            annotation = atype in ("ANNEX", "PHRASE", "CORRECT")
            if not annotation and not (act["refs"] or act.get("chapters")):
                continue
            if act["container"]:
                stats["container_by_wording"] += 1
                art_c = container_article(lead, act["refs"])
                if art_c:  # "Sửa đổi, bổ sung một số khoản của Điều 12 như sau"
                    seq_art, seq_key = art_c, top_key(hp)
                continue
            if act["self_ref"]:
                stats["self_reference"] += 1
                continue
            # Do not import a target from an independent line after a quote.
            targets = seg_docs[i]
            if not targets and not EXPLICIT_REF_RE.search(act["ref_text"]):
                targets = next((seg_docs[j] for j in range(i + 1, len(actions))
                                if actions[j]["line"] == act["line"] and seg_docs[j]), None)
            if not targets and (EXPLICIT_REF_RE.search(act["ref_text"]) or (not ctx_docs and ctx_missing)):
                stats["explicit_base_not_in_corpus"] += 1
                # Later instructions without a base act belong to this missing act, not the last one seen.
                seq_docs, seq_art, seq_key = [], None, top_key(hp)
                framing.clear()
                continue
            from_seq = False
            targets = targets or ctx_docs
            if not targets:
                if len(title_targets) == 1 and title_named == 1:
                    targets = title_targets
                elif seq_docs and may_carry(hp):
                    targets = seq_docs
                    from_seq = True
                    stats["seq_base_used"] += 1
                elif title_named > 1:
                    stats["unresolved_omnibus"] += 1
                    continue
                else:
                    stats["unresolved_base"] += 1
                    continue
            if not seg_docs[i] and names_other_act(act.get("line"), targets):
                # A fallback act, but the instruction cites another act by number that is not in the
                # corpus ("...; bãi bỏ khoản 14 Điều 3 của Nghị định số 28/2025/NĐ-CP").
                stats["explicit_base_not_in_corpus"] += 1
                stats["fallback_overruled_by_named_act"] += 1
                seq_docs, seq_art, seq_key = [], None, top_key(hp)
                framing.clear()
                continue
            # Multiple instruments in the same instruction need separate coordinates: each act takes
            # the provisions written before it. A Cartesian product would silently invalidate both.
            single = len(targets) == 1
            if single:
                groups = [(targets[0], act["refs"], act.get("chapters", []))]
            else:
                parts = (split_targets_by_act(act["ref_text"], d_meta, ident_map, title_index, context_text=title)
                         if seg_docs[i] else [])
                pseudo = "chapters" in act  # the chapter pseudo-action repeats the line of a normal action
                groups = [(d, [] if pseudo else refs, chs if pseudo else []) for d, refs, chs in parts
                          if (chs if pseudo else refs)]
                if not groups:
                    stats["ambiguous_base"] += 1
                    seq_docs, seq_art, seq_key = [], None, None
                    framing.clear()
                    continue
                stats["split_by_act"] += 1
            if annotation:
                for b_did, refs, _ in groups:
                    for art, cl, pt in refs or [(None, None, None)]:
                        events.append(dict(base_doc_id=b_did, article=art or (ctx_art if (cl or pt) else None),
                                           clause=cl, point=pt, amend_type=atype, amending_chunk_id=ch["chunk_id"],
                                           prefer_attached=prefer_attached))
                continue
            if single and not from_seq and targets != seq_docs:
                if seq_docs and set(targets) != set(seq_docs):
                    seq_art = None
                    framing.clear()
                seq_docs, seq_key = list(targets), top_key(hp)
            for b_did, refs, chapters in groups:
                for ch_no, sec_no in chapters:
                    stats["chapter_repeals"] += 1
                    events.append({
                        "base_doc_id": b_did, "article": None, "clause": None, "point": None,
                        "chapter": (ch_no, sec_no), "amend_type": atype,
                        "amending_chunk_id": ch["chunk_id"], "prefer_attached": prefer_attached,
                    })
                in_appendix = bool(APPENDIX_RE.search(act["ref_text"]))
                for art, cl, pt in refs:
                    if art is None and in_appendix:
                        stats["appendix_target"] += 1
                        continue
                    if art is None:
                        art = ctx_art
                        if cl is None and pt is not None:
                            cl = ctx_cl
                    if art is None and seq_art is not None and may_carry(hp):
                        art = seq_art
                        stats["seq_article_used"] += 1
                        if framing.get(art):
                            drop.update(framing.pop(art))
                            stats["framing_whole_article"] += 1
                    if art is None:
                        stats["no_article"] += 1
                        continue
                    if len({a for a, _, _ in refs if a}) == 1 or ctx_art:
                        if seq_art != art:
                            framing.clear()
                        seq_art = art
                        seq_key = top_key(hp)
                    whole = cl is None and pt is None and atype in ("MODIFY", "REPLACE") and not act.get("content_follows", True)
                    if whole:
                        framing[art] = [len(events)]
                    events.append({
                        "base_doc_id": b_did,
                        "article": art,
                        "clause": cl,
                        "point": pt,
                        "amend_type": atype,
                        "amending_chunk_id": ch["chunk_id"],
                        "prefer_attached": prefer_attached,
                    })
            if not single:
                # The next instruction must name its own act again.
                seq_docs, seq_art, seq_key = [], None, None
                framing.clear()
    return [e for i, e in enumerate(events) if i not in drop]
