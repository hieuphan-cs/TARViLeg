"""Strictly scoped exceptions to document dates and inline consolidation notes."""
from collections import defaultdict
from datetime import date
import re
if __package__:
    from . import amendment_rules as rules
else:
    import amendment_rules as rules

# Require an explicit reference to the act itself. Reject references to another
# instrument even when the other instrument uses the same article numbering.
START = re.compile(
    r'(?<!\w)((?:điểm\s+([a-zđ])\s+)?(?:khoản\s+(\d+[a-zđ]?)\s+)?điều\s+(\d+[a-zđ]?))'
    r'\s+(?:của\s+)?(?:luật|bộ luật|nghị định|quyết định|nghị quyết|thông tư|pháp lệnh) này'
    r'\s+có hiệu lực(?: thi hành)? (?:kể )?từ ngày (\d{1,2})(?: tháng |[./-])(\d{1,2})(?: năm |[./-])(\d{4})', re.I)
NOTE = re.compile(
    r'(?:^|[\n\[(])\s*(điều|khoản|điểm) này (?:đã )?được '
    r'(sửa đổi(?:,? bổ sung)?|thay thế|bãi bỏ) (?:bởi|tại|theo) '
    r'((?:điểm [a-zđ] )?(?:khoản \d+[a-zđ]? )?điều \d+[a-zđ]? [^)\]\n]{1,180})', re.I)


def commencement(rows, did, ids, meta, stats):
    declarations = defaultdict(lambda: defaultdict(set))
    for evidence, text in rows:
        for m in START.finditer(rules.norm_space(text).lower()):
            _, pt, cl, art, d, mo, y = m.groups()
            try:
                day = date(int(y), int(mo), int(d)).isoformat()
            except ValueError:
                continue
            if meta['expire_date'] and day >= meta['expire_date']:
                continue
            declarations[art, cl, pt][day].add(evidence)
    if not declarations:
        return {}
    chunks = [(cid, *rules.chunk_locator(cid, did)) for cid in ids]
    found = {}
    for loc, options in sorted(declarations.items(), key=lambda pair: sum(bool(x) for x in pair[0])):
        if len(options) != 1:
            stats['conflicting_commencements'] += 1
            continue
        day, evidence = next(iter(options.items()))
        for cid in rules.match_chunks(chunks, *loc, False):
            if day == meta['effect_date']:
                found.pop(cid, None)
            else:
                found[cid] = dict(effect_date=day, evidence=min(evidence))
    return found


def notes(did, cid, body, numbers, meta, stats):
    _, art, cl, pt = rules.chunk_locator(cid, did)
    if not art:
        return
    for m in NOTE.finditer(body):
        level, verb, ref = m.groups()
        loc = {'điều':(art,None,None),'khoản':(art,cl,None),'điểm':(art,cl,pt)}[level.lower()]
        if sum(x is not None for x in loc) < {'điều':1,'khoản':2,'điểm':2}[level.lower()] or (level.lower()=='điểm' and not pt):
            continue
        identities = rules.cited_act_numbers(ref)
        coords = rules.parse_refs(ref)
        if len(identities) != 1 or len(coords) != 1:
            continue
        candidates = [d for d in numbers.get(rules.normalize_ident(identities[0]), [])
                      if d['effect_date'] and d['effect_date'] > meta['effect_date'] and d['doc_id'] != did]
        if len(candidates) != 1:
            stats['ambiguous_inline'] += 1
            continue
        kind = {'bãi bỏ':'REPEAL','thay thế':'REPLACE'}.get(verb.lower(), 'MODIFY')
        yield dict(base_doc_id=did, article=loc[0], clause=loc[1], point=loc[2],
                   amend_type=kind, amending_doc_id=candidates[0]['doc_id'],
                   source_ref=coords[0], prefer_attached=False, inline_evidence=cid)
