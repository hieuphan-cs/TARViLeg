import json
import time
import os
import sys
from pathlib import Path
from tqdm import tqdm

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.append(str(CURRENT_DIR))

try:
    from review import Review
except ImportError:
    from .review import Review

try:
    from pipeline.utils import resolve_gemini_api_key
    from pipeline.transform.run_stage2 import check_transform_leakage
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parents[2]))
    from pipeline.utils import resolve_gemini_api_key
    from pipeline.transform.run_stage2 import check_transform_leakage


def load_processed_ids(output_path: Path) -> set[str]:
    processed_ids = set()
    if not output_path.exists():
        return processed_ids
    try:
        with open(output_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, list):
                for item in data:
                    if isinstance(item, dict) and 'id' in item:
                        processed_ids.add(str(item['id']))
    except Exception as e:
        print(f"Lỗi đọc checkpoint: {e}")
    return processed_ids


def save_atomic_json(filepath: Path, data: list):
    temp_path = filepath.with_suffix('.tmp')
    with open(temp_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno())
    temp_path.replace(filepath)


def process_item(item: dict, reviewer: Review):
    published_at = item.get('published_at', '')
    title = item.get('title', '').strip()
    question = item.get('question', '').strip()
    answer = item.get('answer', '').strip()

    extraction = item.get('extraction', {})
    resolved_target_time = item.get('resolved_target_time', '')
    target_time_source = item.get('target_time_source', '')

    transformation = item.get('transformation', {})
    transformed_query = transformation.get('transformed_query', '').strip()

    content = f"""DỮ LIỆU ĐÁNH GIÁ:
- Ngày công bố (published_at): {published_at}
- Tiêu đề gốc: {title}
- Câu hỏi gốc: {question}
- Câu trả lời tham khảo: {answer}

KẾT QUẢ EXTRACTION:
- Trích xuất: {json.dumps(extraction, ensure_ascii=False)}
- Mốc thời gian áp dụng chốt (resolved_target_time): {resolved_target_time} (Nguồn: {target_time_source})

KẾT QUẢ TRANSFORMATION:
- Câu hỏi viết lại: {transformed_query}"""

    reviewed = reviewer.generate(content)
    if not reviewed:
        return None

    leak_issues = check_transform_leakage(transformed_query)
    if leak_issues:
        reason_suffix = " [Auto-rejected leakage: " + "; ".join(leak_issues) + "]"
        lr = dict(reviewed.get("leakage_reduced") or {})
        lr["passed"] = False
        lr["reason"] = f"{lr.get('reason', '')}{reason_suffix}".strip()
        reviewed["leakage_reduced"] = lr
        old_fb = (reviewed.get("feedback_transform") or "").strip()
        auto_fb = "Cần loại bỏ hoàn toàn rò rỉ: " + "; ".join(leak_issues) + "."
        reviewed["feedback_transform"] = f"{old_fb} {auto_fb}".strip()

    criteria_keys = (
        "time_extraction_correct",
        "target_time_correct",
        "query_date_plausible",
        "meaning_preserved",
        "time_preserved",
        "leakage_reduced",
        "fluency",
    )
    all_passed = all(
        isinstance(reviewed.get(k), dict) and reviewed[k].get("passed") is True
        for k in criteria_keys
    )
    reviewed["verdict"] = "yes" if (all_passed and not leak_issues) else "no"

    record = dict(item)
    record['review'] = reviewed
    return record


def main():
    ROOT_DIR = Path(os.getcwd())
    STAGE2_PATH = ROOT_DIR / 'data' / 'QA1_stage2.json'
    PROMPT_PATH = ROOT_DIR / 'pipeline' / 'review' / 'prompt' / 'review.md'
    OUTPUT_PATH = ROOT_DIR / 'data' / 'QA1_stage3.json'

    LIMIT: int = int(os.environ.get('TARVILEG_LIMIT', '0'))

    RPM_LIMIT = 15
    MIN_REQUEST_INTERVAL = (60.0 / RPM_LIMIT) + 0.3

    api_key = resolve_gemini_api_key(ROOT_DIR)
    system_instruction = PROMPT_PATH.read_text(encoding='utf-8')
    reviewer = Review(
        api_key=api_key,
        model_name=os.environ.get('TARVILEG_REVIEW_MODEL', 'gemini-3.5-flash-lite'),
        system_instruction=system_instruction,
    )

    with open(STAGE2_PATH, 'r', encoding='utf-8') as f:
        stage2_data = json.load(f)

    results = []
    if OUTPUT_PATH.exists():
        try:
            with open(OUTPUT_PATH, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    results = data
        except Exception:
            results = []

    processed_ids = load_processed_ids(output_path=OUTPUT_PATH)
    print(f"Processed: {len(processed_ids)}/{len(stage2_data)} items")

    remaining_items = [item for item in stage2_data if str(item.get('id')) not in processed_ids]

    if not remaining_items:
        print("All items have been processed!")
        return

    if LIMIT and LIMIT > 0:
        processing_items = remaining_items[:LIMIT]
        print(f"Processing this batch: {len(processing_items)} items (ID '{processing_items[0].get('id')}' - '{processing_items[-1].get('id')}')")
    else:
        processing_items = remaining_items
        print(f"Processing all {len(processing_items)} remaining items.")

    success_count = 0
    fail_count = 0
    yes_count = sum(1 for r in results if r.get('review', {}).get('verdict') == 'yes')
    no_count = sum(1 for r in results if r.get('review', {}).get('verdict') == 'no')

    pbar = tqdm(processing_items, desc='Reviewing...')
    try:
        for item in pbar:
            item_id = item.get('id')
            start_time = time.time()

            try:
                result = process_item(item, reviewer)
                if result:
                    results.append(result)
                    save_atomic_json(OUTPUT_PATH, results)
                    success_count += 1

                    verdict = result.get('review', {}).get('verdict')
                    if verdict == 'yes':
                        yes_count += 1
                    else:
                        no_count += 1
                else:
                    fail_count += 1
            except Exception as e:
                fail_count += 1
                pbar.write(f'Error ID {item_id}: {e}')

            elapsed = time.time() - start_time
            if elapsed < MIN_REQUEST_INTERVAL:
                time.sleep(MIN_REQUEST_INTERVAL - elapsed)

            pbar.set_postfix({"OK": success_count, "Verdict YES": yes_count, "NO": no_count, "Err": fail_count})

    except KeyboardInterrupt:
        print(f"\n[Paused] Stopped by user. Saved: {len(results)} items in {OUTPUT_PATH}")
        return

    print(f"\nCompleted: {success_count} success, {fail_count} failed.")
    print(f"Total verdicts: {yes_count} YES, {no_count} NO.")
    print(f"Saved at: {OUTPUT_PATH} (Total: {len(results)} items)")


if __name__ == '__main__':
    main()
