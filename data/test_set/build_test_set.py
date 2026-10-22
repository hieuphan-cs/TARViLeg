from __future__ import annotations

import json
import os
import random
import re
import sys
from datetime import date
from pathlib import Path
from typing import Dict, List, Set, Any, Optional

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from retrieval.corpus_loader import CorpusLoader, ChunkRecord, parse_date

DOC_NUMBER_RE = re.compile(
    r"\b\d{1,4}/(?:(?:19|20)\d{2}/)?[A-ZĐ][A-ZĐ0-9]*(?:-[A-ZĐ0-9]+)*\b"
)
ARTICLE_RE = re.compile(r"Điều\s+(\d+[a-z]?)", re.IGNORECASE)
YEAR_RE = re.compile(r"\b((?:19|20)\d{2})\b")


def is_temporally_valid(rec: ChunkRecord, t_date: Optional[date]) -> bool:
    if t_date is None:
        return True
    eff = rec.effect_date
    exp = rec.expire_date
    return (eff is None or t_date >= eff) and (exp is None or t_date < exp)


def extract_query_time(text: str, published_at: str = "") -> tuple[Optional[date], str]:
    # 1. Explicit tháng mm/yyyy or mm/yyyy
    for match in re.finditer(r"\b(?:tháng\s+)?(\d{1,2})[/\-]((?:19|20)\d{2})\b", text, re.IGNORECASE):
        m, y = int(match.group(1)), int(match.group(2))
        if 1 <= m <= 12:
            return date(y, m, 1), f"{m:02d}/{y}"

    # 2. Explicit year (19xx, 20xx)
    m_y = YEAR_RE.search(text)
    if m_y:
        y = int(m_y.group(1))
        return date(y, 1, 1), str(y)

    # 3. Fallback to published_at
    if published_at:
        d = parse_date(published_at)
        if d:
            return d, f"{d.month:02d}/{d.year}"

    return date(2023, 1, 1), "2023"


def build_test_dataset(
    qa_path: str = "data/QA/QA1.json",
    output_path: str = "data/test_set/benchmark_test_set.json",
    num_samples: int = 150,
    candidates_per_query: int = 25,
):
    print("=" * 70)
    print("      BUILDING TIME-AWARE BENCHMARK TEST SET (100 - 200 SAMPLES)      ")
    print("=" * 70)

    qa_file = Path(qa_path)
    if not qa_file.is_absolute():
        qa_file = ROOT / qa_file

    print(f"Reading QA from: {qa_file}")
    with open(qa_file, "r", encoding="utf-8") as f:
        qa_data = json.load(f)

    loader = CorpusLoader()
    corpus_chunks = loader.load()
    if not corpus_chunks:
        print("[Lỗi] Không tải được chunks nào từ corpus!")
        return

    doc_chunk_map: Dict[str, List[ChunkRecord]] = {}
    for c in corpus_chunks:
        key = c.doc_identity.strip().upper()
        if key:
            doc_chunk_map.setdefault(key, []).append(c)

    print("Selecting test queries with valid temporal ground-truth...")
    test_cases = []
    all_chunks_count = len(corpus_chunks)

    for item in qa_data:
        qid = item.get("id")
        q_text = item.get("question", "").strip()
        ans_text = item.get("answer", "").strip()
        pub_at = item.get("published_at", "")

        t_date, time_str = extract_query_time(q_text, pub_at)

        # 1. Match cited law documents
        cited_docs = list(set(DOC_NUMBER_RE.findall(ans_text)))
        matched_chunks = []
        for d in cited_docs:
            d_upper = d.strip().upper()
            if d_upper in doc_chunk_map:
                matched_chunks.extend(doc_chunk_map[d_upper])

        if not matched_chunks:
            continue

        # 2. Match EXACT article cited in answer (Điều X)
        ans_articles = ARTICLE_RE.findall(ans_text)
        article_chunks = []
        if ans_articles:
            for c in matched_chunks:
                c_hier = " ".join(c.hierarchy_path)
                for art in ans_articles:
                    if f"Điều {art}" in c_hier or f"Điều {art}." in c_hier:
                        article_chunks.append(c)
                        break

        # If article cited, true pool is only those article chunks (1-2 chunks)
        # If no specific article cited, pick top 1 chunk with highest text overlap with answer
        if article_chunks:
            candidate_true = article_chunks[:2]
        else:
            ans_words = set(re.findall(r"\w+", ans_text.lower()))
            def overlap_score(c):
                c_words = set(re.findall(r"\w+", c.text.lower()))
                return len(ans_words.intersection(c_words))
            sorted_m = sorted(matched_chunks, key=overlap_score, reverse=True)
            candidate_true = sorted_m[:1]

        # 3. CRITICAL: True chunks must be BOTH relevant AND valid at query time
        valid_true = [c for c in candidate_true if is_temporally_valid(c, t_date)]
        if not valid_true:
            # Skip if the cited law was already expired or not yet active at query time
            continue

        true_ids = [c.chunk_id for c in valid_true]

        # 4. Temporal distractors: chunks of same document/topic that are INVALID at query time
        temporal_distractors = [c for c in matched_chunks if not is_temporally_valid(c, t_date)]

        # 5. Semantic / Other article distractors from same law (hard lexical negatives)
        other_articles = [c for c in matched_chunks if c.chunk_id not in true_ids and c not in temporal_distractors]

        candidate_pool = list(valid_true)
        candidate_pool.extend(temporal_distractors[:6])
        candidate_pool.extend(other_articles[:10])

        # Fill candidate pool up to candidates_per_query with corpus distractors
        needed = candidates_per_query - len(candidate_pool)
        if needed > 0:
            start_idx = (len(test_cases) * 53) % (all_chunks_count - needed - 1)
            for c in corpus_chunks[start_idx : start_idx + needed + 15]:
                if c.chunk_id not in true_ids and c not in candidate_pool:
                    candidate_pool.append(c)
                if len(candidate_pool) >= candidates_per_query:
                    break

        random.seed(len(test_cases))
        random.shuffle(candidate_pool)

        test_case = {
            "id": str(qid),
            "query": q_text,
            "time": time_str,
            "answer": ans_text[:500] + ("..." if len(ans_text) > 500 else ""),
            "candidates": [c.to_candidate_dict() for c in candidate_pool],
            "true": true_ids,
        }
        test_cases.append(test_case)

        if len(test_cases) >= num_samples:
            break

    out_file = Path(output_path)
    if not out_file.is_absolute():
        out_file = ROOT / out_file
    out_file.parent.mkdir(parents=True, exist_ok=True)

    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(test_cases, f, ensure_ascii=False, indent=2)

    avg_true = sum(len(it['true']) for it in test_cases) / len(test_cases)
    avg_cand = sum(len(it['candidates']) for it in test_cases) / len(test_cases)
    print(f"\n[Thành công] Đã tạo tập test {len(test_cases)} mẫu chuẩn Time-Aware tại: {out_file}")
    print(f"Trung bình chunk đáp án/câu: {avg_true:.2f} chunks, Trung bình candidate pool: {avg_cand:.2f} chunks.")
    return test_cases


if __name__ == "__main__":
    build_test_dataset(num_samples=150)
