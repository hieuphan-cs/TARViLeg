import json
import os
import re
import sys
import time
from pathlib import Path
from tqdm import tqdm

try:
    from transform import Transformation
except ImportError:
    from .transform import Transformation


RE_LEAK_DOCNUM = re.compile(r"\b\d+/\d{4}/[A-ZĐa-zđ0-9\-]+|\b\d{4}/[A-ZĐ\-]+", re.IGNORECASE)
RE_LEAK_PROVISION = re.compile(r"\b(?:Điều|Khoản|Điểm)\s+\d+", re.IGNORECASE)
RE_LEAK_ISO = re.compile(r"Vào\s+ngày\s+đăng\s+câu\s+hỏi|\b20\d{2}-\d{2}-\d{2}\b", re.IGNORECASE)
RE_LEAK_LAWNUM = re.compile(r"\b(?:Luật|Bộ\s+luật|Nghị\s+định|Thông\s+tư|Quyết\s+định|Nghị\s+quyết)\s+(?:số\s+)?\d+", re.IGNORECASE)

try:
    from pipeline.utils import resolve_gemini_api_key
except ImportError:
    import sys
    sys.path.append(str(Path(__file__).resolve().parents[2]))
    from pipeline.utils import resolve_gemini_api_key


def check_transform_leakage(text: str) -> list[str]:
    issues = []
    if RE_LEAK_DOCNUM.search(text):
        issues.append("còn số hiệu văn bản (XX/YYYY/...)")
    if RE_LEAK_PROVISION.search(text):
        issues.append("còn trích dẫn Điều/Khoản/Điểm")
    if RE_LEAK_ISO.search(text):
        issues.append("còn định dạng YYYY-MM-DD hoặc nhãn hệ thống")
    if RE_LEAK_LAWNUM.search(text):
        issues.append("còn tên văn bản kèm số")
    return issues


RE_TEMPORAL_KEEP = re.compile(
    r"(?:\b\d{1,2}[/\-\.]\d{1,2}[/\-\.](?:19|20)\d{2}\b|\b\d{1,2}[/\-\.](?:19|20)\d{2}\b|"
    r"\b(?:19|20)\d{2}\b|\b(?:ngày|tháng|năm|hiện\s+nay|hiện\s+tại|bây\s+giờ|"
    r"trước\s+đây|vừa\s+qua|dịch|từ\s+khi|sau\s+khi|trước\s+khi)\b)",
    re.IGNORECASE,
)


def sanitize_must_keep_time_expr(text: str) -> str | None:
    """Strip legal document numbers/titles from mixed expressions while preserving real temporal phrases."""
    raw = (text or "").strip()
    if not raw:
        return None
    if not check_transform_leakage(raw):
        return raw
    cleaned = raw
    for pat in (RE_LEAK_DOCNUM, RE_LEAK_PROVISION, RE_LEAK_ISO, RE_LEAK_LAWNUM):
        cleaned = pat.sub(" ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" ,.;:-()")
    if not cleaned or check_transform_leakage(cleaned):
        return None
    if not RE_TEMPORAL_KEEP.search(cleaned):
        return None
    return cleaned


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
    # Bỏ ngày đăng câu hỏi (role query_context) nếu nó không có trong câu gốc,
    # để model không chèn ngày đăng vào câu viết lại.
    # Bỏ cả các biểu thức là số hiệu văn bản hoặc Điều/Khoản/Điểm (Stage 1 đôi khi coi là mốc thời gian
    # vì có năm, ví dụ 10/2019/TT-BXD): giữ chúng sẽ mâu thuẫn với quy tắc 3 của prompt (loại bỏ số hiệu).
    src = f'{title} {question}'.lower()
    time_exprs = []
    seen_exprs = set()
    for te in item.get('extraction', {}).get('time_expressions', []):
        raw_t = (te.get('text') or '').strip()
        if not raw_t:
            continue
        if te.get('role') == 'query_context' and raw_t.lower() not in src:
            continue
        safe_t = sanitize_must_keep_time_expr(raw_t)
        if safe_t and safe_t.lower() not in seen_exprs:
            seen_exprs.add(safe_t.lower())
            time_exprs.append(safe_t)
    time_exprs_str = '\n'.join(f'- {t}' for t in time_exprs) if time_exprs else '(Không có)'
    base_content = f'Tiêu đề: {title}\nCâu hỏi: {question}\nBIỂU THỨC THỜI GIAN PHẢI GIỮ:\n{time_exprs_str}'

    transformed = None
    issues = []
    for attempt in range(2):
        prompt_text = base_content
        if attempt > 0 and issues:
            prompt_text += f"\n\nLƯU Ý SỬA LỖI: Bản viết lại trước vi phạm ({'; '.join(issues)}). Hãy loại bỏ hoàn toàn các thông tin rò rỉ đó nhưng giữ nguyên nghĩa và biểu thức thời gian."
        cand = transformer.generate(prompt_text)
        if not cand:
            continue
        transformed = cand
        issues = check_transform_leakage(cand.get('transformed_query', ''))
        if not issues:
            break

    if not transformed:
        return None

    record = dict(item)
    record['transformation'] = transformed
    record['transform_leak_warnings'] = issues
    return record


def main():
    ROOT_DIR = Path(os.getcwd())
    STAGE1_PATH = ROOT_DIR / 'data' / 'QA1_stage1.json'
    PROMPT_PATH = ROOT_DIR / 'pipeline' / 'transform' / 'prompt' / 'transform.md'
    OUTPUT_PATH = ROOT_DIR / 'data' / 'QA1_stage2.json'

    LIMIT = int(os.environ.get('TARVILEG_LIMIT', '0'))

    RPM_LIMIT = 15
    MIN_REQUEST_INTERVAL = (60.0 / RPM_LIMIT) + 0.3

    api_key = resolve_gemini_api_key(ROOT_DIR)
    system_instruction = PROMPT_PATH.read_text(encoding='utf-8')
    transformer = Transformation(
        api_key=api_key,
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

