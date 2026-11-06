#!/usr/bin/env python3
"""Extract all numbered clauses of the attached regulation, never issuer articles.

Requires pypdf. Extraction is not a legal review. The Gazette PDF and page text
remain the authoritative provenance; page numbers here are PDF pages (1 based).
"""
import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path

URL = "https://congbaocdn.chinhphu.vn/180507251028987904/2026/3/13/469029-1773305184_v1_1773394437_signed.pdf"
TITLE = "Quy chế tuyển sinh các ngành đào tạo trình độ đại học và ngành Giáo dục Mầm non trình độ cao đẳng (kèm theo Thông tư 06/2026/TT-BGDĐT)"


def clean(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s)).strip()


def extract(pages, pdf_sha):
    if "Số: 06/2026/TT-BGDĐT" not in clean(pages[0]):
        raise ValueError("Wrong source, or missing issued document number")
    lines = []
    for i, page in enumerate(pages[1:25], 2):
        for line in page.splitlines():
            line = line.strip()
            if not line or "CÔNG BÁO/Số" in line:
                continue
            lines.append((line, i))
    starts = [(i, int(m.group(1))) for i, (s, _) in enumerate(lines)
              if (m := re.match(r"^Điều (\d+)\. ", s))]
    if [n for _, n in starts] != list(range(1, 23)):
        raise ValueError("Expected exactly 22 attached-regulation articles")
    # Article 22 ends on PDF page 25; appendices begin on page 26.
    rows = []
    for pos, (start, article) in enumerate(starts):
        end = starts[pos + 1][0] if pos + 1 < len(starts) else len(lines)
        block = lines[start:end]
        # Remove following chapter headings from the preceding article.
        for j, (s, _) in enumerate(block[1:], 1):
            if re.match(r"^Chương [IVX]+$", s):
                block = block[:j]
                break
        clause_starts = [(i, int(m.group(1))) for i, (s, _) in enumerate(block)
                         if (m := re.match(r"^(\d+)\. ", s))]
        if clause_starts and [n for _, n in clause_starts] != list(range(1, len(clause_starts) + 1)):
            raise ValueError(f"Nonsequential clauses in article {article}")
        intro = block[:clause_starts[0][0]] if clause_starts else []
        groups = []
        if clause_starts:
            for j, (a, clause) in enumerate(clause_starts):
                b = clause_starts[j + 1][0] if j + 1 < len(clause_starts) else len(block)
                groups.append((clause, intro + block[a:b]))
        else:
            groups.append((None, block))
        for clause, content in groups:
            cid = f"official_06_2026_tt_bgddt_regulation_a{article}"
            if clause is not None:
                cid += f"_c{clause}"
            rows.append({
                "chunk_id": cid, "text": clean(" ".join(s for s, _ in content)),
                "document_id": "official_06_2026_tt_bgddt_regulation",
                "doc_identity": "06/2026/TT-BGDĐT", "document_title": TITLE,
                "hierarchy_path": [TITLE, "Quy chế kèm theo", block[0][0]]
                    + ([f"Khoản {clause}"] if clause is not None else []),
                "node_type": "clause" if clause is not None else "article",
                "legal_component": "attached_regulation_not_issuer_articles",
                "issue_date": "2026-02-15", "effect_date": "2026-02-15",
                "expire_date": None, "effect_status": None,
                "validity_granularity": "document_inherited",
                "metadata_flags": ["subsequent_validity_history_not_established"],
                "source": {"url": URL, "pdf_sha256": pdf_sha,
                           "pdf_pages": sorted({p for _, p in content}),
                           "extraction": "pypdf_text_NFC_whitespace_normalized",
                           "review_status": "extracted_not_all_clauses_legally_reviewed"}})
    return rows


if __name__ == "__main__":
    from pypdf import PdfReader
    p = argparse.ArgumentParser()
    p.add_argument("pdf", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    sha = hashlib.sha256(args.pdf.read_bytes()).hexdigest()
    rows = extract([p.extract_text() or "" for p in PdfReader(args.pdf).pages], sha)
    with args.output.open("x", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps({"clauses": len(rows), "pdf_sha256": sha}))
