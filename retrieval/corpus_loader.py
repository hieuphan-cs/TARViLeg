from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Dict, List, Optional, Any


def parse_date(date_val: Any) -> Optional[date]:
    if not date_val:
        return None
    if isinstance(date_val, (date, datetime)):
        return date_val if isinstance(date_val, date) else date_val.date()
    s = str(date_val).strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    # mm/yyyy or dd/yyyy
    m = re.match(r"^(\d{1,2})[/\-](\d{4})$", s)
    if m:
        val1 = int(m.group(1))
        year = int(m.group(2))
        if 1 <= val1 <= 12:
            return date(year, val1, 1)
        else:
            return date(year, 1, 1)
    if re.match(r"^\d{4}$", s):
        return date(int(s), 1, 1)
    return None


@dataclass
class ChunkRecord:
    chunk_id: str
    document_id: str
    doc_identity: str
    document_title: str
    effect_date: Optional[date]
    expire_date: Optional[date]
    effect_status: str
    hierarchy_path: List[str]
    text: str
    node_type: str = "clause"

    @property
    def effect_date_str(self) -> str:
        return self.effect_date.strftime("%Y-%m-%d") if self.effect_date else ""

    @property
    def expire_date_str(self) -> str:
        return self.expire_date.strftime("%Y-%m-%d") if self.expire_date else ""

    def to_candidate_dict(self) -> Dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "text": self.text,
            "doc_identity": self.doc_identity,
            "document_title": self.document_title,
            "effect_date": self.effect_date_str,
            "expire_date": self.expire_date_str,
            "effect_status": self.effect_status,
        }


class CorpusLoader:
    def __init__(self, corpus_path: Optional[str] = None):
        if corpus_path:
            self.path = Path(corpus_path)
        else:
            cite_path = Path("d:/repos/law-domain/output/CitationChunks.json")
            all_path = Path("d:/repos/law-domain/output/AllChunks.json")
            if cite_path.exists():
                self.path = cite_path
            elif all_path.exists():
                self.path = all_path
            else:
                self.path = Path("data/corpus.json")

        self.chunks: List[ChunkRecord] = []
        self.chunk_by_id: Dict[str, ChunkRecord] = {}
        self.chunks_by_doc: Dict[str, List[ChunkRecord]] = {}

    def load(self, max_docs: Optional[int] = None) -> List[ChunkRecord]:
        print(f"[CorpusLoader] Đang nạp dữ liệu từ: {self.path}")
        if not self.path.exists():
            print(f"[CorpusLoader] Cảnh báo: File không tồn tại {self.path}")
            return []

        with open(self.path, "r", encoding="utf-8") as f:
            data = json.load(f)

        if max_docs:
            data = data[:max_docs]

        for doc in data:
            doc_id = doc.get("document_id", "")
            doc_identity = doc.get("doc_identity", "")
            title = doc.get("document_title", "")
            eff_d = parse_date(doc.get("effect_date"))
            exp_d = parse_date(doc.get("expire_date"))
            status = doc.get("effect_status", "")

            raw_chunks = doc.get("chunks", [])
            for c in raw_chunks:
                cid = c.get("chunk_id", "")
                text = c.get("text", "").strip()
                if not cid or not text:
                    continue

                chunk_rec = ChunkRecord(
                    chunk_id=cid,
                    document_id=doc_id,
                    doc_identity=doc_identity,
                    document_title=title,
                    effect_date=eff_d,
                    expire_date=exp_d,
                    effect_status=status,
                    hierarchy_path=c.get("hierarchy_path", []),
                    text=text,
                    node_type=c.get("node_type", "clause"),
                )
                self.chunks.append(chunk_rec)
                self.chunk_by_id[cid] = chunk_rec

                clean_identity = doc_identity.strip().upper()
                if clean_identity:
                    self.chunks_by_doc.setdefault(clean_identity, []).append(chunk_rec)

        print(f"[CorpusLoader] Đã nạp thành công {len(self.chunks)} chunks từ {len(data)} văn bản.")
        return self.chunks
