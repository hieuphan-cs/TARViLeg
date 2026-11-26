import json
import os
import re
import time
from datetime import datetime
from pathlib import Path
from tqdm import tqdm

try:
    from extract import Extraction
except ImportError:
    from .extract import Extraction

try:
    from pipeline.utils import resolve_gemini_api_key
except ImportError:
    import sys
    sys.path.append(str(Path(__file__).resolve().parents[2]))
    from pipeline.utils import resolve_gemini_api_key


def parse_date(iso_date: str):
    if not iso_date:
        return None
    try:
        date_part = iso_date.split('T')[0]
        dt = datetime.strptime(date_part, '%Y-%m-%d')
        return dt.strftime("%d/%m/%Y")
    except Exception:
        return None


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
        os.fsync(f.fileno())  # Ép hệ điều hành ghi thực sự xuống đĩa cứng (không nằm ở cache)
    temp_path.replace(filepath)


def normalize_target_time(raw_time: str | None, fallback_iso: str | None) -> str | None:
    if raw_time:
        s = str(raw_time).strip()
        if len(s) >= 10 and s[4] == '-' and s[7] == '-':
            return s[:10]
        parts = s.split('/')
        if len(parts) == 3 and all(p.isdigit() for p in parts):
            return f"{int(parts[2]):04d}-{int(parts[1]):02d}-{int(parts[0]):02d}"
        if len(parts) == 2 and all(p.isdigit() for p in parts):
            ym = f"{int(parts[1]):04d}-{int(parts[0]):02d}"
            if fallback_iso and fallback_iso.startswith(ym):
                return fallback_iso[:10]
            return f"{ym}-15"
        if len(parts) == 1 and s.isdigit() and len(s) == 4:
            if fallback_iso and fallback_iso.startswith(s):
                return fallback_iso[:10]
            return f"{s}-07-01"
    return fallback_iso[:10] if fallback_iso else None


RE_STAGE1_DOCNUM = re.compile(r"\b\d+/\d{4}/[A-ZĐa-zđ0-9\-]+|\b\d{4}/[A-ZĐ\-]+", re.IGNORECASE)
RE_STAGE1_PROVISION = re.compile(r"\b(?:Điều|Khoản|Điểm)\s+\d+", re.IGNORECASE)
RE_STAGE1_LAWNUM = re.compile(
    r"\b(?:Luật|Bộ\s+luật|Nghị\s+định|Thông\s+tư|Quyết\s+định|Nghị\s+quyết)\s+(?:số\s+)?\d+",
    re.IGNORECASE,
)
RE_STAGE1_LAW_YEAR = re.compile(
    r"\b(?:Bộ\s+luật|Luật|Nghị\s+định|Thông\s+tư|Quyết\s+định|Nghị\s+quyết)\s+[^\d,\.\n]{2,60}?(?:năm\s+)?(?:19|20)\d{2}\b",
    re.IGNORECASE,
)
RE_STAGE1_TEMPORAL_SIGNAL = re.compile(
    r"\b(?:\d{1,2}[/\-\.]\d{1,2}[/\-\.](?:19|20)\d{2}|\d{1,2}[/\-\.](?:19|20)\d{2}|"
    r"(?:ngày|tháng|năm|quý|giai\s+đoạn|hiện\s+nay|hiện\s+tại|bây\s+giờ|hiện\s+hành|"
    r"trước\s+đây|vừa\s+qua|sắp\s+tới|từ\s+khi|sau\s+khi|trước\s+khi|đến\s+nay)\b|"
    r"(?:19|20)\d{2})",
    re.IGNORECASE,
)


def sanitize_time_expressions(extracted: dict, question: str, pub_iso: str | None) -> dict:
    """Drop leaked header published_at and bare legal citation tokens from Stage 1 time_expressions."""
    if not isinstance(extracted, dict):
        return extracted
    q_low = (question or "").lower()
    cleaned = []
    seen = set()
    for te in extracted.get("time_expressions") or []:
        if not isinstance(te, dict):
            continue
        raw_text = (te.get("text") or "").strip()
        if not raw_text:
            continue
        low = raw_text.lower()
        if "ngày đăng câu hỏi" in low and "ngày đăng câu hỏi" not in q_low:
            continue
        if pub_iso and pub_iso.lower() in low and pub_iso.lower() not in q_low:
            continue
        stripped = RE_STAGE1_DOCNUM.sub(" ", raw_text)
        stripped = RE_STAGE1_PROVISION.sub(" ", stripped)
        stripped = RE_STAGE1_LAWNUM.sub(" ", stripped)
        stripped = RE_STAGE1_LAW_YEAR.sub(" ", stripped)
        stripped = re.sub(r"[\s,.;:()\-]+", " ", stripped).strip()
        if not stripped or not RE_STAGE1_TEMPORAL_SIGNAL.search(stripped):
            continue
        key = low
        if key not in seen:
            seen.add(key)
            cleaned.append(te)
    out = dict(extracted)
    out["time_expressions"] = cleaned
    return out


def process_item(item: dict, extractor: Extraction):
    question = item.get('question', '').strip()
    pub_raw = item.get('published_at', '')
    pub_iso = pub_raw.split('T')[0] if pub_raw else None
    content = f'Ngày đăng câu hỏi: {pub_iso or "Không rõ"}\nCâu hỏi: {question}'

    extracted = extractor.generate(content)
    if not extracted:
        return None
    extracted = sanitize_time_expressions(extracted, question, pub_iso)
    target_time = extracted.get('target_time')

    if target_time:
        resolved_target_time = normalize_target_time(target_time, pub_iso)
        target_time_source = "llm_extracted"
    else:
        resolved_target_time = pub_iso
        target_time_source = "published_at_fallback"

    record = dict(item)
    record["extraction"] = extracted
    record["resolved_target_time"] = resolved_target_time
    record["target_time_source"] = target_time_source
    return record


def main():
    ROOT_DIR = Path(os.getcwd())
    QA_PATH = Path(os.environ.get('TARVILEG_STAGE1_INPUT') or (ROOT_DIR / 'data' / 'QA1.json'))
    PROMPT_PATH = ROOT_DIR / 'pipeline' / 'extract' / 'prompt' / 'extract.md'
    OUTPUT_PATH = ROOT_DIR / 'data' / 'QA1_stage1.json'
    LIMIT = int(os.environ.get('TARVILEG_LIMIT', '0'))
    API_KEY = resolve_gemini_api_key(ROOT_DIR)

    # Khống chế giới hạn 15 requests / phút (Google AI Studio Free Tier limit)
    # 60s / 15 requests = 4.0s/req. Thêm 0.3s buffer an toàn -> 4.3s/req
    RPM_LIMIT = 15
    MIN_REQUEST_INTERVAL = (60.0 / RPM_LIMIT) + 0.3  # ~4.3 giây

    system_instruction = PROMPT_PATH.read_text(encoding='utf-8')
    extractor = Extraction(
        api_key=API_KEY,
        model_name='gemini-3.1-flash-lite',
        system_instruction=system_instruction,
    )

    with open(QA_PATH, 'r', encoding='utf-8') as f:
        qa_data = json.load(f)

    # 1. Đọc dữ liệu cũ từ file JSON (nếu đã có) để append tiếp
    results = []
    if OUTPUT_PATH.exists():
        try:
            with open(OUTPUT_PATH, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    results = data
        except Exception:
            results = []

    # 2. Lấy danh sách ID đã hoàn thành
    processed_id = load_processed_ids(output_path=OUTPUT_PATH)
    print(f"Processed: {len(processed_id)}/{len(qa_data)} items")

    # 3. Lọc danh sách các câu chưa chạy
    remaining_items = [item for item in qa_data if str(item.get('id')) not in processed_id]

    if not remaining_items:
        print("All items have been processed!")
        return

    # 4. Giới hạn số lượng muốn chạy đợt này
    if LIMIT and LIMIT > 0:
        processing_items = remaining_items[:LIMIT]
        print(f"Processing this batch: {len(processing_items)} items (ID '{processing_items[0].get('id')}' - '{processing_items[-1].get('id')}')")
    else:
        processing_items = remaining_items
        print(f"Processing all {len(processing_items)} remaining items.")

    success_count = 0
    fail_count = 0

    # 5. Chạy trích xuất kèm Rate Limiter và Atomic Write
    pbar = tqdm(processing_items, desc='Extracting...')
    try:
        for item in pbar:
            item_id = item.get('id')
            start_time = time.time()

            try:
                result = process_item(item, extractor)
                if result:
                    results.append(result)
                    
                    # Ghi đè file JSON an toàn (Atomic Write + fsync) chống sập nguồn
                    save_atomic_json(OUTPUT_PATH, results)
                    
                    success_count += 1
                else:
                    fail_count += 1
            except Exception as e:
                fail_count += 1
                pbar.write(f'Error ID {item_id}: {e}')

            # Kiểm soát tốc độ không vượt quá 15 RPM
            elapsed = time.time() - start_time
            if elapsed < MIN_REQUEST_INTERVAL:
                time.sleep(MIN_REQUEST_INTERVAL - elapsed)

            pbar.set_postfix({'Success': success_count, 'Fail': fail_count})

    except KeyboardInterrupt:
        print(f"Output file: {OUTPUT_PATH} (Total: {len(results)} items)")
        return

    print(f"Finished: {success_count} success, {fail_count} fail.")
    print(f"Output file: {OUTPUT_PATH} (Total: {len(results)} items)")


if __name__ == '__main__':
    main()
