import json
import time
import os
import sys
from pathlib import Path
from tqdm import tqdm

try:
    from transform import Transformation
except ImportError:
    from .transform import Transformation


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
        print(f'{e}')
    return processed_ids


def save_atomic_json(filepath: Path, data: list):
    temp_path = filepath.with_suffix('.tmp')
    with open(temp_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno())
    temp_path.replace(filepath)


def process_item(item: dict, transformer: Transformation):
    title = item.get('title', '').strip()
    question = item.get('question', '').strip()
    time_exprs = [te['text'] for te in item.get('extraction', {}).get('time_expressions', [])]
    time_exprs_str = '\n'.join(f'- {t}' for t in time_exprs) if time_exprs else '(Không có)'
    content = f'Tiêu đề: {title}\nCâu hỏi: {question}\nBIỂU THỨC THỜI GIAN PHẢI GIỮ:\n{time_exprs_str}'

    transformed = transformer.generate(content)
    if not transformed:
        return None

    record = dict(item)
    record['transformation'] = transformed
    return record


def main():
    ROOT_DIR = Path(os.getcwd())
    STAGE1_PATH = ROOT_DIR / 'data' / 'QA1_stage1.json'
    PROMPT_PATH = ROOT_DIR / 'pipeline' / 'transform' / 'prompt' / 'transform.md'
    OUTPUT_PATH = ROOT_DIR / 'data' / 'QA1_stage2.json'

    LIMIT = 500

    RPM_LIMIT = 15
    MIN_REQUEST_INTERVAL = (60.0 / RPM_LIMIT) + 0.3

    system_instruction = PROMPT_PATH.read_text(encoding='utf-8')
    transformer = Transformation(
        api_key='',
        model_name='gemini-3.1-flash-lite',
        system_instruction=system_instruction,
    )

    with open(STAGE1_PATH, 'r', encoding='utf-8') as f:
        stage1_data = json.load(f)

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
    print(f"Processed: {len(processed_ids)}/{len(stage1_data)} items")

    remaining_items = [item for item in stage1_data if str(item.get('id')) not in processed_ids]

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

    pbar = tqdm(processing_items, desc='Transforming...')
    try:
        for item in pbar:
            item_id = item.get('id')
            start_time = time.time()

            try:
                result = process_item(item, transformer)
                if result:
                    results.append(result)
                    save_atomic_json(OUTPUT_PATH, results)
                    success_count += 1
                else:
                    fail_count += 1
            except Exception as e:
                fail_count += 1
                pbar.write(f'Error ID {item_id}: {e}')

            elapsed = time.time() - start_time
            if elapsed < MIN_REQUEST_INTERVAL:
                time.sleep(MIN_REQUEST_INTERVAL - elapsed)

            pbar.set_postfix({"OK": success_count, "Error": fail_count})

    except KeyboardInterrupt:
        print(f"\n[Paused] Stopped by user. Saved: {len(results)} items in {OUTPUT_PATH}")
        return

    print(f"\nCompleted: {success_count} success, {fail_count} failed.")
    print(f"Saved at: {OUTPUT_PATH} (Total: {len(results)} items)")


if __name__ == '__main__':
    main()

