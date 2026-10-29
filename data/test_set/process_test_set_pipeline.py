"""
Process Benchmark Test Set through Extract and Transform Pipeline:
Q1 (Original Question) -> Extract (Time expressions, Target Time t_q) -> Transform (Q2)

Supports:
- Checkpointing (saves progress after every sample so no work is lost on crash/quota)
- Resume from checkpoint
- Model fallback and exponential backoff on 429 / 503
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

load_dotenv(ROOT / ".env")

from data.extract.extract import Extraction
from data.transform.transform import Transformation


def process_test_set(
    input_test_set: str = "data/test_set/benchmark_test_set.json",
    qa_path: str = "data/QA/QA1.json",
    output_path: str = "data/test_set/benchmark_test_set_processed.json",
    limit: int | None = None,
    delay_between_calls: float = 2.0,
    model_name: str = "gemini-3.1-flash-lite",
):
    inp_file = ROOT / input_test_set if not Path(input_test_set).is_absolute() else Path(input_test_set)
    out_file = ROOT / output_path if not Path(output_path).is_absolute() else Path(output_path)
    qa_file = ROOT / qa_path if not Path(qa_path).is_absolute() else Path(qa_path)

    print("=" * 80)
    print("      TARVILEG: PROCESS TEST SET PIPELINE (EXTRACT -> TRANSFORM)      ")
    print("=" * 80)
    print(f"Model: {model_name}")
    print(f"Input test set: {inp_file}")
    print(f"Output test set: {out_file}")

    if not inp_file.exists():
        print(f"[Lỗi] File không tồn tại: {inp_file}")
        return

    with open(inp_file, "r", encoding="utf-8") as f:
        items = json.load(f)

    if limit and limit > 0:
        items = items[:limit]

    total_count = len(items)
    print(f"Total samples to process: {total_count}")

    # Load QA metadata (published_at, title)
    qa_map = {}
    if qa_file.exists():
        with open(qa_file, "r", encoding="utf-8") as f:
            for it in json.load(f):
                qa_map[str(it.get("id"))] = it

    # Check for existing checkpoint
    processed_map = {}
    if out_file.exists():
        try:
            with open(out_file, "r", encoding="utf-8") as f:
                existing = json.load(f)
                for it in existing:
                    if "id" in it and "transformed_query" in it:
                        processed_map[str(it["id"])] = it
            print(f"[Resume] Đã tải {len(processed_map)} mẫu đã xử lý từ file checkpoint.")
        except Exception as e:
            print(f"[Warning] Không thể đọc checkpoint: {e}")

    # Init Extractor & Transformer with high-quota lite model
    extract_prompt = (ROOT / "data" / "extract" / "prompt" / "extract.md").read_text(encoding="utf-8")
    transform_prompt = (ROOT / "data" / "transform" / "prompt" / "transform.md").read_text(encoding="utf-8")

    extractor = Extraction(model_name=model_name, system_instruction=extract_prompt)
    transformer = Transformation(model_name=model_name, system_instruction=transform_prompt)

    out_file.parent.mkdir(parents=True, exist_ok=True)
    results = []

    for idx, item in enumerate(items, start=1):
        qid = str(item["id"])

        # Check if already processed
        if qid in processed_map:
            print(f"[{idx}/{total_count}] ID: {qid} -> Đã có trong checkpoint, bỏ qua.")
            results.append(processed_map[qid])
            continue

        q1 = item.get("original_query") or item.get("query")
        qa_meta = qa_map.get(qid, {})
        pub_at = qa_meta.get("published_at", "")
        title = qa_meta.get("title", "")

        print(f"\n[{idx}/{total_count}] Processing ID: {qid}")
        print(f"  Q1: {q1[:90]}...")

        # STEP 1: EXTRACT
        extract_input = f"CÂU HỎI:\n{q1}\n\nTHỜI ĐIỂM ĐĂNG HỎI: {pub_at[:10]}"
        ext_res = extractor.generate(extract_input)

        if ext_res:
            t_extracted = ext_res.get("insert_time") or item.get("time")
            t_exprs = [e["text"] for e in ext_res.get("time_expressions", []) if isinstance(e, dict) and "text" in e]
            t_op = ext_res.get("event_time", {}).get("operator") or "exact"
            print(f"  [Extract OK] Time: {t_extracted} (Type: {ext_res.get('insert_time_type')}) | Exprs: {t_exprs}")
        else:
            t_extracted = item.get("time")
            t_exprs = []
            t_op = "exact"
            print(f"  [Extract Fallback] Time: {t_extracted}")

        time.sleep(delay_between_calls)

        # STEP 2: TRANSFORM
        trans_input = (
            f"CÂU HỎI GỐC:\n{q1}\n\n"
            f"TIÊU ĐỀ: {title}\n\n"
            f"BIỂU THỨC THỜI GIAN PHẢI GIỮ:\n{', '.join(t_exprs) if t_exprs else 'Không có'}"
        )
        trans_res = transformer.generate(trans_input)

        if trans_res and trans_res.get("transformed_query"):
            q2 = trans_res["transformed_query"]
            print(f"  [Transform OK] Q2: {q2[:90]}...")
            print(f"  [Techniques]: {trans_res.get('techniques_applied')}")
        else:
            q2 = q1
            print(f"  [Transform Fallback] Using Q1.")

        time.sleep(delay_between_calls)

        processed_item = dict(item)
        processed_item["original_query"] = q1
        processed_item["query"] = q2  # Set query to Q2 for seamless evaluation
        processed_item["transformed_query"] = q2
        processed_item["extracted_time"] = t_extracted
        processed_item["time"] = t_extracted
        processed_item["time_operator"] = t_op
        processed_item["extract_data"] = ext_res
        processed_item["transform_data"] = trans_res

        results.append(processed_item)
        processed_map[qid] = processed_item

        # Checkpoint save after every item
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 80)
    print(f"[Hoàn tất] Đã xử lý {len(results)}/{total_count} mẫu. Lưu tại: {out_file}")
    print("=" * 80)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Process benchmark queries through Extract and Transform")
    parser.add_argument("--input", default="data/test_set/benchmark_test_set.json", help="Path to input test set")
    parser.add_argument("--output", default="data/test_set/benchmark_test_set_processed.json", help="Path to output processed test set")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of queries to process")
    parser.add_argument("--delay", type=float, default=2.0, help="Delay between API calls in seconds")
    parser.add_argument("--model", default="gemini-3.1-flash-lite", help="Model name to use")

    args = parser.parse_args()
    process_test_set(
        input_test_set=args.input,
        output_path=args.output,
        limit=args.limit,
        delay_between_calls=args.delay,
        model_name=args.model,
    )
