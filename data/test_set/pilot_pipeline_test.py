"""
Pilot test for TARViLeg:
Runs Extract -> Transform on 5 benchmark samples,
and compares retrieval metrics between Original Q1 and Transformed Q2.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

load_dotenv(ROOT / ".env")

from data.extract.extract import Extraction
from data.transform.transform import Transformation
from data.test_set.build_test_set import extract_query_time
from retrieval.corpus_loader import ChunkRecord, parse_date
from retrieval.sparse import BM25Retriever
from retrieval.dense import DenseSemanticRetriever
from retrieval.tarvileg import TARViLegRetriever
from benchmark import dict_to_chunk_record, is_temporally_valid


def run_pilot(sample_count: int = 5):
    print("=" * 80)
    print("         TARVILEG PILOT: EXTRACT -> TRANSFORM -> RETRIEVAL BENCHMARK       ")
    print("=" * 80)

    # 1. Load existing benchmark test set
    test_set_path = ROOT / "data" / "test_set" / "benchmark_test_set.json"
    with open(test_set_path, "r", encoding="utf-8") as f:
        test_set = json.load(f)[:sample_count]

    # Load QA1 to get published_at if available
    qa_path = ROOT / "data" / "QA" / "QA1.json"
    qa_map = {}
    if qa_path.exists():
        with open(qa_path, "r", encoding="utf-8") as f:
            for it in json.load(f):
                qa_map[str(it.get("id"))] = it

    # 2. Init Extract & Transform modules
    extract_prompt = (ROOT / "data" / "extract" / "prompt" / "extract.md").read_text(encoding="utf-8")
    transform_prompt = (ROOT / "data" / "transform" / "prompt" / "transform.md").read_text(encoding="utf-8")

    extractor = Extraction(model_name="gemini-3.5-flash", system_instruction=extract_prompt)
    transformer = Transformation(model_name="gemini-3.5-flash", system_instruction=transform_prompt)

    processed_samples = []

    for idx, item in enumerate(test_set, start=1):
        qid = item["id"]
        q1 = item["query"]  # currently original question
        qa_item = qa_map.get(qid, {})
        pub_at = qa_item.get("published_at", "")
        title = qa_item.get("title", "")

        print(f"\n--- [{idx}/{sample_count}] Processing Query ID: {qid} ---")
        print(f"Original Q1: {q1[:100]}...")

        # STEP 1: EXTRACT
        extract_input = f"CÂU HỎI:\n{q1}\n\nTHỜI ĐIỂM ĐĂNG HỎI: {pub_at[:10]}"
        ext_res = extractor.generate(extract_input)
        if ext_res:
            t_extracted = ext_res.get("insert_time") or item.get("time")
            t_exprs = [e["text"] for e in ext_res.get("time_expressions", [])]
            t_op = ext_res.get("event_time", {}).get("operator") or "exact"
            print(f"  [Extract] Insert Time: {t_extracted} (Type: {ext_res.get('insert_time_type')})")
            print(f"  [Extract] Time Expressions: {t_exprs}")
        else:
            t_extracted = item.get("time")
            t_exprs = []
            t_op = "exact"
            print("  [Extract] Fallback to regex time:", t_extracted)

        # STEP 2: TRANSFORM
        trans_input = (
            f"CÂU HỎI GỐC:\n{q1}\n\n"
            f"TIÊU ĐỀ: {title}\n\n"
            f"BIỂU THỨC THỜI GIAN PHẢI GIỮ:\n{', '.join(t_exprs) if t_exprs else 'Không có'}"
        )
        trans_res = transformer.generate(trans_input)
        if trans_res and trans_res.get("transformed_query"):
            q2 = trans_res["transformed_query"]
            print(f"  [Transform Q2]: {q2[:120]}...")
            print(f"  [Techniques]: {trans_res.get('techniques_applied')}")
        else:
            q2 = q1
            print("  [Transform] Fallback to Q1.")

        processed_item = dict(item)
        processed_item["original_query"] = q1
        processed_item["transformed_query"] = q2
        processed_item["extracted_time"] = t_extracted
        processed_item["time_operator"] = t_op
        processed_item["extract_data"] = ext_res
        processed_item["transform_data"] = trans_res
        processed_samples.append(processed_item)

    # 3. Save pilot dataset
    out_pilot = ROOT / "data" / "test_set" / "pilot_processed_5_samples.json"
    with open(out_pilot, "w", encoding="utf-8") as f:
        json.dump(processed_samples, f, ensure_ascii=False, indent=2)
    print(f"\n[Saved] Pilot dataset saved to: {out_pilot}")

    # 4. Compare Retrieval Performance: Q1 vs Q2
    dense = DenseSemanticRetriever()
    tarvileg = TARViLegRetriever(semantic_retriever=dense, alpha=0.55)

    print("\n" + "=" * 80)
    print("               RETRIEVAL COMPARISON: ORIGINAL Q1 vs TRANSFORMED Q2               ")
    print("=" * 80)

    for mode in ["Original Q1", "Transformed Q2"]:
        hits_1, hits_3 = [], []
        for s in processed_samples:
            q = s["original_query"] if mode == "Original Q1" else s["transformed_query"]
            t = s["extracted_time"]
            gold = set(s["true"])
            pool = [dict_to_chunk_record(c) for c in s["candidates"]]
            t_date = parse_date(t)

            res = tarvileg.retrieve(q, target_time=t, top_k=3, candidate_pool=pool)
            v1 = [rec.chunk_id for rec, _ in res[:1] if rec.chunk_id in gold and is_temporally_valid(rec, t_date)]
            v3 = [rec.chunk_id for rec, _ in res[:3] if rec.chunk_id in gold and is_temporally_valid(rec, t_date)]
            hits_1.append(1.0 if v1 else 0.0)
            hits_3.append(1.0 if v3 else 0.0)

        hit1_pct = sum(hits_1) / len(hits_1) * 100
        hit3_pct = sum(hits_3) / len(hits_3) * 100
        print(f"Mode [{mode:<16}]: Hit@1 = {hit1_pct:>5.1f}% | Hit@3 = {hit3_pct:>5.1f}%")

    print("=" * 80)


if __name__ == "__main__":
    run_pilot(sample_count=5)
