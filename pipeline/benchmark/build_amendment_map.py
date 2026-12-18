"""Rebuild provision amendments from the two corpus files in data/colab_bundle.

Run with python -m pipeline.benchmark.build_amendment_map [--bundle DIR] [--out FILE].
The benchmark questions and the precomputed chunk dates are never evidence for a link.
"""
import argparse
import gzip
import json
import re
import time
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import groupby
from pathlib import Path

if __package__:
    from . import amendment_rules as rules, provision_notes
else:
    import amendment_rules as rules, provision_notes

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
BUNDLE_DIR = DATA_DIR / "colab_bundle"
OUT_PATH = DATA_DIR / "provision_amendments.json"


def load_doc_organs(bundle):
    """doc_id -> issuing-body keys from doc_organs.json.gz (see export_doc_organs), if present."""
    path = bundle / "doc_organs.json.gz"
    if not path.exists():
        return {}
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return {did: rules.organ_keys(names) for did, names in json.load(f).items()}


def load_issue_dates(bundle):
    """doc_id -> issue date from doc_issue_dates.json.gz (see export_issue_dates), if present."""
    path = bundle / "doc_issue_dates.json.gz"
    if not path.exists():
        return {}
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def load_doc_metadata(bundle):
    with gzip.open(bundle / "docs_meta.json.gz", "rt", encoding="utf-8") as f:
        rows = json.load(f)
    organs = load_doc_organs(bundle)
    issued = load_issue_dates(bundle)
    docs = {}
    numbers = rules.IdentityIndex()
    titles = defaultdict(list)
    first_copy = {}
    for did, ident, title, dtype, eff, exp, dead, *_ in rows:
        if not did or did in docs:
            raise ValueError(f"Missing or duplicate document id: {did!r}")
        doc = {
            "doc_id": did, "doc_identity": ident or "", "document_title": rules.nfc(title or ""),
            "document_type": dtype or "", "effect_date": eff, "expire_date": exp,
            "dead_no_exp": bool(dead), "organs": organs.get(did, set()), "issue_date": issued.get(did),
        }
        docs[did] = doc
        # An undated document can never be a base act (resolve_events skips it), but as a
        # second copy of a dated act ("112/2011/NĐ-CP" twice) it would make the number ambiguous.
        if not eff:
            continue
        # The corpus holds some acts twice (same number, title and dates, different ids). Only the
        # first copy is indexed, so the number stays unambiguous; events reach both (copy_events).
        twin = (rules.normalize_ident(ident or ""), rules.norm_space(doc["document_title"]).lower(), eff, exp,
                frozenset(doc["organs"]))
        if ident and twin in first_copy:
            docs[first_copy[twin]].setdefault("copies", []).append(did)
            continue
        first_copy[twin] = did
        if ident:
            for key in dict.fromkeys((rules.nfc(ident).strip().lower(), rules.normalize_ident(ident))):
                if key:
                    numbers[key].append(doc)
        if title and dtype in ("Bộ luật", "Luật", "Pháp lệnh"):
            key = rules.law_title_key(title)
            if len(key.split()) >= 2 and not re.search(r"sửa đổi|bổ sung một số|bãi bỏ|hủy bỏ", key):
                titles[key].append(doc)
    if not docs:
        raise ValueError("Empty document table")
    return docs, numbers, rules.build_title_index(titles)


# build_full_corpus wrote "Điều 1 khoản 2 điểm a <hierarchy> <text>".
# The first tokens describe the *source*. They must never become amendment targets.
_LOCATION = re.compile(r"^(?:Điều \d+[a-zđ]*\s+)?(?:khoản [\d.]+[a-zđ]*\s+)?(?:điểm [\w.]+\s+)?")
_HEADING = re.compile(r"(?<!\w)(Điều|Khoản|Điểm)\s+([\w]+(?:\.\d+)*)(?=\s|[.:)]|$)")
_SECTION = re.compile(r"(?<!\w)(?:Chương|Mục|Phần)\s+(?:[IVXLC]+|\d+)[.:]\s+", re.I)
_LEAF = re.compile(r"^(Điều|Khoản|Điểm)\s+[\w]+(?:\.\d+)*[.:)]?\s*")
_TRIGGER = ("sửa", "bổ sung", "bỏ", "thay thế", "đính chính", "ngưng", "đình chỉ")


def split_tail(cid, did, title, tail):
    """Recover the path from matching, ordered labels, not citations in the body."""
    tail = rules.nfc(_LOCATION.sub("", tail, count=1).strip())
    _, art, clause, point = rules.chunk_locator(cid, did)
    expected = [("Điều", art), ("Khoản", clause), ("Điểm", point)]
    marks = []
    pos = 0
    for kind, val in expected:
        if not val:
            continue
        value = val.split("_")[0].replace("đ", "dd")
        for m in _HEADING.finditer(tail, pos, min(len(tail), pos + 900)):
            if m[1] != kind:
                continue
            if m[2].lower().replace("đ", "dd") == value:
                marks.append(m.start())
                pos = m.end()
            break
    path = [title]
    if not marks:
        return path, tail
    # Omnibus acts may name a different target in each chapter. Preserve
    # those headings as context only, outside the instruction's own text.
    preamble = tail[:marks[0]]
    sections = [m.start() for m in _SECTION.finditer(preamble)]
    for a, b in zip(sections, sections[1:] + [len(preamble)]):
        path.append(preamble[a:b].strip())
    for a, b in zip(marks, marks[1:]):
        path.append(tail[a:b].strip())
    leaf = tail[marks[-1]:]
    body = _LEAF.sub("", leaf, count=1)
    # A clause heading often repeats the first line of the command verbatim.
    # Keep the full second copy, including instructions following a closing quote.
    prefix = body[:24]
    repeat = body.find(prefix, len(prefix), 600) if len(prefix) == 24 else -1
    if repeat > 0 and body[:repeat].strip() == body[repeat:repeat * 2].strip():
        body = body[repeat:]
    path.append(leaf.split("\n", 1)[0][:480])
    return path, body


def recover_instructions(did, title, rows):
    """Recover commands present only in a parent heading above quoted child points."""
    chunks, parents, child_commands = [], {}, set()
    for cid, tail in rows:
        hp, text = split_tail(cid, did, title, tail)
        ch = {"chunk_id": cid, "hierarchy_path": hp, "text": text}
        if len(hp) > 2 and not _SECTION.match(hp[-2]):
            parent = tuple(hp[:-1])
            parents.setdefault(parent, len(chunks))
            if rules.is_instruction(rules.instruction_lead(text)):
                child_commands.add(parent)
        chunks.append(ch)
    before = {}
    for parent, index in parents.items():
        if parent in child_commands:
            continue
        h = parent[-1]
        lead = rules.instruction_lead(h)
        if any(a["refs"] and not a["container"] for a in rules.parse_instruction(lead)):
            before[index] = {"chunk_id": chunks[index]["chunk_id"], "hierarchy_path": list(parent), "text": h}
    for i, ch in enumerate(chunks):
        if i in before:
            yield before[i]
        yield ch


def read_instructions(bundle, docs, numbers, titles, stats):
    """Stream once, keeping only ids, source events and one document's candidate text."""
    doc_ids = list(docs)
    ids_by_doc, events, starts, inline = {}, [], {}, []
    with gzip.open(bundle / "chunks_3M.jsonl.gz", "rt", encoding="utf-8") as stream:
        for idx, rows in groupby(map(json.loads, stream), key=lambda row: row[1]):
            if not isinstance(idx, int) or not 0 <= idx < len(doc_ids):
                raise ValueError(f"Invalid document index: {idx}")
            did = doc_ids[idx]
            if did in ids_by_doc:
                raise ValueError(f"Noncontiguous document: {did}")
            meta = docs[did]
            ids, candidates, declarations = [], [], []
            for cid, _, _old_eff, _old_exp, text in rows:
                if not cid.startswith(did + "_"):
                    raise ValueError(f"Chunk {cid} does not belong to {did}")
                ids.append(cid)
                low = text.lower()
                if meta["effect_date"] and "có hiệu lực" in low and "này có hiệu lực" in low:
                    declarations.append((cid, text))
                if meta["effect_date"] and any(v in low for v in _TRIGGER):
                    candidates.append((cid, text))
            if len(set(ids)) != len(ids):
                raise ValueError(f"Duplicate chunk id in {did}")
            ids_by_doc[did] = ids
            stats["chunks_read"] += len(ids)
            if len(ids_by_doc) % 10000 == 0:
                print(f"Read {len(ids_by_doc):,} documents, {stats['chunks_read']:,} chunks", flush=True)
            starts.update(provision_notes.commencement(declarations, did, ids, meta, stats))
            if not candidates:
                continue
            chunks = list(recover_instructions(did, meta["document_title"], candidates))
            for ch in chunks:
                if "này được" in ch["text"].lower() or "này đã được" in ch["text"].lower():
                    inline.extend(provision_notes.notes(did, ch["chunk_id"], ch["text"], numbers, meta, stats))
            found = rules.extract_doc_events({"chunks": chunks}, meta, docs, numbers, titles, stats)
            # A quoted text may end with "10. Điều 31 được sửa đổi như sau:"
            # immediately followed by a narrower instruction. Check physical
            # adjacency, since filtered chunks skip unrelated replacement text.
            positions = {cid:i for i,cid in enumerate(ids)}
            framing = set()
            for (cid, text), (child, next_text) in zip(candidates,candidates[1:]):
                if positions[child] != positions[cid]+1 or not text.rstrip().endswith(":"):
                    continue
                last = rules.instruction_lead(text.strip().splitlines()[-1])
                parents = [r[0] for a in rules.parse_instruction(last) for r in a["refs"]
                           if r[0] and not r[1] and not r[2]]
                if len(parents) != 1:
                    continue
                lead = rules.instruction_lead(split_tail(child,did,"",next_text)[1])
                for a in rules.parse_instruction(lead):
                    if any(art == parents[0] and (cl or pt) for art,cl,pt in a["refs"]):
                        framing.add((cid,parents[0]))
            for event in found:
                if ((event["amending_chunk_id"],event["article"]) in framing
                        and not event["clause"] and not event["point"]
                        and event["amend_type"] in ("MODIFY","REPLACE")):
                    stats["adjacent_container"] += 1
                    continue
                event["amending_doc_id"] = did
                events.append(event)
    stats["docs_read"] = len(ids_by_doc)
    if len(ids_by_doc) != len(docs):
        raise ValueError(f"Missing chunks for {len(docs) - len(ids_by_doc)} documents")
    for event in inline:
        did = event["amending_doc_id"]
        chunks = [(cid, *rules.chunk_locator(cid, did)) for cid in ids_by_doc[did]]
        hits = rules.match_chunks(chunks, *event.pop("source_ref"), False)
        if len(hits) == 1:
            event["amending_chunk_id"] = hits[0]
            events.append(event)
            stats["inline_resolved"] += 1
        else:
            stats["inline_unresolved"] += 1
    return ids_by_doc, events, starts


def resolve_events(docs, ids_by_doc, events, stats, starts):
    annotations = {}
    @lru_cache(maxsize=512)
    def base_chunks(did):
        return [(cid, *rules.chunk_locator(cid, did)) for cid in ids_by_doc[did]]

    @lru_cache(maxsize=None)
    def extent(did):
        arts = {r[2] for r in base_chunks(did) if r[2]}
        return max((int(re.match(r"\d+", a)[0]) for a in arts), default=0), len(arts)

    # An explicit repeal beyond the end of a long act signals the wrong edition.
    mismatched = set()
    for ev in events:
        if ev["amend_type"] in rules.EXPIRING_TYPES and ev["article"]:
            last, n = extent(ev["base_doc_id"])
            num = re.match(r"\d+", ev["article"])
            if n >= 10 and num and int(num[0]) > last:
                mismatched.add((ev["amending_chunk_id"], ev["base_doc_id"]))

    provisions, chunk_events, graph = defaultdict(list), defaultdict(list), defaultdict(list)
    for ev in events:
        base, source = ev["base_doc_id"], ev["amending_doc_id"]
        start, end = docs[base]["effect_date"], docs[base]["expire_date"]
        kind, cid = ev["amend_type"], ev["amending_chunk_id"]
        date = starts.get(cid, docs[source])["effect_date"]
        if (cid, base) in mismatched:
            stats["skip_base_version_mismatch"] += 1
            continue
        if not start or date < start or (end and date >= end):
            stats["outside_base_interval"] += 1
            continue
        link = {"doc_id": source, "doc_identity": docs[source]["doc_identity"],
                "chunk_id": cid, "effect_date": date, "amend_type": kind}
        if ev.get("inline_evidence"):
            link["inline_evidence"] = ev["inline_evidence"]
        if kind in ("PHRASE", "ANNEX", "CORRECT"):
            loc = {k:ev[k] for k in ("article", "clause", "point")}
            annotations[base, cid, kind, *loc.values()] = dict(link, base_doc_id=base, **loc)
            continue
        attached = ev["prefer_attached"]
        if ev.get("chapter"):
            hits = rules.match_chapter(base_chunks(base), base, *ev["chapter"], attached)
            stats["chapter_repeal_chunks"] += len(hits)
        else:
            art, cl, pt = ev["article"], ev["clause"], ev["point"]
            hits = rules.match_chunks(base_chunks(base), art, cl, pt, attached)
            if hits or kind == "ADD":
                provisions[base, art, cl, pt, attached].append(link)
        if not hits and kind != "ADD":
            stats["no_matching_base_chunk"] += 1
            continue
        if kind in rules.EXPIRING_TYPES:
            for hit in hits:
                if starts.get(hit, docs[base])["effect_date"] <= date:
                    chunk_events[hit].append(link)
        if source not in graph[base]:
            graph[base].append(source)
    return graph, provisions, chunk_events, list(annotations.values())


def link_key(link):
    return (link["effect_date"], link["doc_identity"], link["chunk_id"], link["amend_type"])


def add_successors(provisions, chunk_events, docs, stats):
    # A single command can modify A and B. A later change to A alone cannot
    # invalidate the whole command while B still depends on it.
    by_source = defaultdict(dict)
    end_dates = {}
    for key, links in provisions.items():
        # Later edits to an entire article/clause also supersede its earlier children.
        did, art, cl, pt, attached = key
        parents = []
        if cl or pt:
            parents.extend(provisions.get((did, art, None, None, attached), []))
        if pt and cl:
            parents.extend(provisions.get((did, art, cl, None, attached), []))
        original = {id(e) for e in links}
        links = links + parents
        later = None
        for date, group in groupby(sorted(links, key=link_key, reverse=True), key=lambda x: x["effect_date"]):
            relevant = [e for e in group if e["amend_type"] in ("MODIFY", "REPLACE", "REPEAL", "ADD")]
            for e in relevant:
                if e["amend_type"] != "REPEAL" and id(e) in original:
                    by_source[e["chunk_id"]][key] = later
                    end_dates[e["chunk_id"]] = docs[e["doc_id"]]["expire_date"]
            replacing = [e for e in relevant if e["amend_type"] != "ADD"]
            if replacing:
                later = replacing[-1]
    for cid, successors in by_source.items():
        if None in successors.values():
            continue
        next_link = max(successors.values(), key=link_key)
        if end_dates[cid] and next_link["effect_date"] >= end_dates[cid]:
            continue
        if cid not in chunk_events:
            stats["multi_hop_overrides"] += 1
        chunk_events[cid].append(next_link)


def copy_events(events, docs, stats):
    """An event on an act that the corpus holds twice applies to every copy."""
    out = []
    for ev in events:
        out.append(ev)
        for twin in docs[ev["base_doc_id"]].get("copies", ()):
            out.append(dict(ev, base_doc_id=twin))
            stats["events_on_duplicate_copies"] += 1
    return out


def build_amendment_map(bundle=BUNDLE_DIR, out_path=OUT_PATH):
    t0 = time.monotonic()
    bundle, out_path = Path(bundle), Path(out_path)
    docs, numbers, titles = load_doc_metadata(bundle)
    stats = Counter()
    ids_by_doc, events, starts = read_instructions(bundle, docs, numbers, titles, stats)
    events = copy_events(events, docs, stats)
    graph, provisions, chunk_events, annotations = resolve_events(docs, ids_by_doc, events, stats, starts)
    add_successors(provisions, chunk_events, docs, stats)
    overrides = {}
    for cid, links in chunk_events.items():
        ordered = sorted({link_key(e): e for e in links}.values(), key=link_key)
        first = ordered[0]
        overrides[cid] = {"expire_date": first["effect_date"], "amend_status": first["amend_type"],
                          "amended_by": ordered}

    chains = defaultdict(list)
    seen = set()
    for (base, art, cl, pt, _), links in provisions.items():
        for e in links:
            cid = e["chunk_id"]
            sig = (base, art, cl, pt, cid, e["amend_type"])
            if sig in seen or e["amend_type"] not in ("MODIFY", "REPLACE", "ADD"):
                continue
            seen.add(sig)
            exp = overrides.get(cid, {}).get("expire_date") or docs[e["doc_id"]]["expire_date"]
            chains[f"{base}:{art}"].append({
                "clause": int(cl) if cl and cl.isdigit() else cl, "point": pt,
                "amend_type": e["amend_type"], "amending_chunk_id": cid,
                "amending_doc_id": e["doc_id"], "amending_doc_identity": e["doc_identity"],
                "effect_date": e["effect_date"], "expire_date": exp,
            })
    output = {
        "stats": {
            "source": "colab_bundle", "documents": len(docs), "chunks": stats["chunks_read"],
            "base_docs_with_amendments": len(graph), "provision_overrides_count": len(overrides),
            "expire_overrides": len(overrides), "add_overrides": 0,
            "multi_hop_overrides": stats["multi_hop_overrides"],
            "overrides_by_status": dict(Counter(v["amend_status"] for v in overrides.values())),
            "non_expiring_by_type": dict(Counter(e["amend_type"] for e in annotations)),
            "individual_starts": len(starts),
            "article_chains": len(chains), "parser_counters": dict(sorted(stats.items())),
        },
        "individual_starts": starts, "non_expiring_annotations": annotations,
        "doc_amendment_graph": dict(graph), "provision_overrides": overrides,
        "article_amendment_chains": dict(chains),
    }
    tmp = out_path.with_suffix(".json.tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
        f.write("\n")
    tmp.replace(out_path)
    print(f"Built {len(overrides):,} overrides in {time.monotonic()-t0:.1f}s -> {out_path}")
    return output


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--bundle", type=Path, default=BUNDLE_DIR)
    ap.add_argument("--out", type=Path, default=OUT_PATH)
    args = ap.parse_args()
    build_amendment_map(args.bundle, args.out)
