import json
import os
import random
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Literal, Optional

from pydantic import BaseModel, Field


RE_DOC_IDENTITY = re.compile(
    r"\b\d+[\.\d]*/\d{4}/[A-ZĐ0-9a-z_-]+\b|\b\d+-\w+/\w+\b",
    re.IGNORECASE,
)
RE_BIRTH_FULL_DMY = re.compile(
    r"\b(?:sinh\s+ngày|ngày\s+sinh)\s+\d{1,2}\s*(?:[/\-\.]|tháng)\s*\d{1,2}\s*(?:[/\-\.]|năm)\s*(?:19|20)\d{2}\b",
    re.IGNORECASE,
)
RE_BIRTH_YEAR = re.compile(
    r"\b(?:sinh\s+năm|năm\s+sinh)\s+(?:19|20)\d{2}\b",
    re.IGNORECASE,
)

RE_VN_DMY = re.compile(
    r"\bngày\s+(\d{1,2})\s+tháng\s+(\d{1,2})\s+năm\s+((?:19|20)\d{2})\b",
    re.IGNORECASE,
)
RE_NUM_DMY = re.compile(
    r"(?<!/)(?<!\d)\b(\d{1,2})[/\-\.](\d{1,2})[/\-\.]((?:19|20)\d{2})\b(?!/)(?!\d)",
)
RE_VN_MY = re.compile(
    r"\btháng\s+(\d{1,2})(?:\s+năm|\s*[/\-\.])\s*((?:19|20)\d{2})\b",
    re.IGNORECASE,
)
RE_NUM_MY = re.compile(
    r"(?<!/)(?<!\d)\b(\d{1,2})/((?:19|20)\d{2})\b(?!/)(?!\d)",
)
RE_QUARTER_Y = re.compile(
    r"\bquý\s+([1-4]|IV|I{1,3})\s*(?:năm\s*|[/\-])?\s*((?:19|20)\d{2})\b",
    re.IGNORECASE,
)
RE_YEAR_CUE = re.compile(
    r"\b(?:năm|từ|trước|sau|vào|đến|cuối|đầu|giữa|khoảng|giai\s+đoạn)\s+((?:19|20)\d{2})\b",
    re.IGNORECASE,
)

RE_STRONG_PRESENT = re.compile(
    r"\b(?:hiện\s+nay|hiện\s+tại|bây\s+giờ|hiện\s+hành|quy\s+định\s+hiện|nay\s+tôi\s+muốn|nay\s+muốn|"
    r"sắp\s+tới|trong\s+năm\s+nay)\b",
    re.IGNORECASE,
)
RE_PROCEDURAL_CUE = re.compile(
    r"\b(?:thủ\s+tục|hồ\s+sơ|trình\s+tự|nộp\s+ở\s+đâu|cần\s+chuẩn\s+bị|giấy\s+tờ\s+gì|"
    r"làm\s+thế\s+nào|làm\s+sao\s+để|xin\s+cấp|đăng\s+ký\s+lại|mức\s+đóng\s+hiện)\b",
    re.IGNORECASE,
)
RE_RETRO_VALIDITY = re.compile(
    r"\b(?:có\s+hợp\s+pháp|hợp\s+pháp\s+không|có\s+hợp\s+lệ|vô\s+hiệu|bị\s+hủy|bị\s+thu\s+hồi|"
    r"xử\s+phạt|xử\s+lý\s+vi\s+phạm|bồi\s+thường|chịu\s+trách\s+nhiệm|trách\s+nhiệm\s+hình\s+sự|"
    r"tại\s+thời\s+điểm\s+đó|vào\s+thời\s+điểm\s+đó|vào\s+lúc\s+đó|lúc\s+bấy\s+giờ|khi\s+đó|"
    r"thời\s+điểm\s+ký|thời\s+điểm\s+xảy\s+ra|lúc\s+xảy\s+ra)\b",
    re.IGNORECASE,
)
RE_RETRO_EVENT = re.compile(
    r"\b(?:ký\s+hợp\s+đồng|giao\s+kết|chuyển\s+nhượng|mua\s+bán|mở\s+thừa\s+kế|qua\s+đời|"
    r"tử\s+vong|ly\s+hôn|kết\s+hôn|vi\s+phạm|khởi\s+công|nghiệm\s+thu|đấu\s+thầu|"
    r"dịch\s+covid|giãn\s+cách\s+xã\s+hội|tai\s+nạn|sa\s+thải|chấm\s+dứt\s+hợp\s+đồng|"
    r"đã\s+nộp|đã\s+đóng|đã\s+hưởng|đã\s+cấp|được\s+cấp|xảy\s+ra)\b",
    re.IGNORECASE,
)


def normalize_pub_date(published_at: str | None, default: str = "2026-08-01") -> str:
    if not published_at:
        return default
    s = str(published_at).strip()
    if len(s) >= 10:
        cand = s[:10]
        try:
            datetime.strptime(cand, "%Y-%m-%d")
            return cand
        except ValueError:
            pass
    return default


def _mask_non_event_spans(text: str) -> str:
    masked = RE_DOC_IDENTITY.sub(lambda m: " " * len(m.group(0)), text)
    masked = RE_BIRTH_FULL_DMY.sub(lambda m: " " * len(m.group(0)), masked)
    masked = RE_BIRTH_YEAR.sub(lambda m: " " * len(m.group(0)), masked)
    return masked


def _valid_iso_date(y: int, m: int, d: int) -> str | None:
    if not (1975 <= y <= 2035):
        return None
    try:
        return datetime(y, m, d).strftime("%Y-%m-%d")
    except ValueError:
        return None


def _overlaps(span: tuple[int, int], occupied: list[tuple[int, int]]) -> bool:
    s, e = span
    return any(not (e <= os_ or s >= oe_) for os_, oe_ in occupied)


def _quarter_to_int(q_str: str) -> int | None:
    u = q_str.strip().upper()
    return {"1": 1, "I": 1, "2": 2, "II": 2, "3": 3, "III": 3, "4": 4, "IV": 4}.get(u)


class RuleBasedTemporalResolver:
    """Independent test-time temporal resolver using ONLY (query_text, published_at).

    Never accesses original_question, answer, or oracle target_time.
    """

    name = "rule_based_v1"

    def extract_candidate_dates(self, query_text: str, pub_iso: str) -> list[dict]:
        pub_year = int(pub_iso[:4])
        masked = _mask_non_event_spans(query_text or "")
        occupied: list[tuple[int, int]] = []
        candidates: list[dict] = []

        # Tier 1: Explicit DD/MM/YYYY
        for pat in (RE_VN_DMY, RE_NUM_DMY):
            for m in pat.finditer(masked):
                span = m.span()
                if _overlaps(span, occupied):
                    continue
                d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
                iso = _valid_iso_date(y, mo, d)
                if iso and iso <= pub_iso:
                    occupied.append(span)
                    candidates.append({"iso": iso, "granularity": "day", "span": span, "text": m.group(0)})

        # Tier 2: Month/Year & Quarter/Year
        for pat in (RE_VN_MY, RE_NUM_MY):
            for m in pat.finditer(masked):
                span = m.span()
                if _overlaps(span, occupied):
                    continue
                mo, y = int(m.group(1)), int(m.group(2))
                if not (1 <= mo <= 12 and 1975 <= y <= pub_year):
                    continue
                ym = f"{y:04d}-{mo:02d}"
                iso = pub_iso if pub_iso.startswith(ym) else f"{ym}-15"
                if iso <= pub_iso:
                    occupied.append(span)
                    candidates.append({"iso": iso, "granularity": "month", "span": span, "text": m.group(0)})

        for m in RE_QUARTER_Y.finditer(masked):
            span = m.span()
            if _overlaps(span, occupied):
                continue
            q_num = _quarter_to_int(m.group(1))
            y = int(m.group(2))
            if q_num is None or not (1975 <= y <= pub_year):
                continue
            mid_month = {1: 2, 2: 5, 3: 8, 4: 11}[q_num]
            iso = f"{y:04d}-{mid_month:02d}-15"
            if iso <= pub_iso:
                occupied.append(span)
                candidates.append({"iso": iso, "granularity": "quarter", "span": span, "text": m.group(0)})

        # Tier 3: Contextual Year
        for m in RE_YEAR_CUE.finditer(masked):
            span = m.span()
            if _overlaps(span, occupied):
                continue
            y = int(m.group(1))
            if not (1975 <= y <= pub_year):
                continue
            iso = pub_iso if pub_iso.startswith(str(y)) else f"{y:04d}-07-01"
            if iso <= pub_iso:
                occupied.append(span)
                candidates.append({"iso": iso, "granularity": "year", "span": span, "text": m.group(0)})

        candidates.sort(key=lambda c: c["span"][0])
        return candidates

    def resolve(self, query_text: str, published_at: str | None) -> dict:
        pub_iso = normalize_pub_date(published_at)
        q_low = (query_text or "").lower()
        cands = self.extract_candidate_dates(query_text or "", pub_iso)
        past_cands = [c for c in cands if c["iso"] < pub_iso]

        if not past_cands:
            return {
                "predicted_target_time": pub_iso,
                "predicted_target_time_type": "query_time",
                "resolver": self.name,
                "extracted_dates": [c["iso"] for c in cands],
            }

        strong_present = bool(RE_STRONG_PRESENT.search(q_low))
        proc_cue = bool(RE_PROCEDURAL_CUE.search(q_low))
        retro_validity = bool(RE_RETRO_VALIDITY.search(q_low))
        retro_event = bool(RE_RETRO_EVENT.search(q_low))

        # If asking about current procedure/regulation without retro validity judgment, use query_time.
        if (strong_present or proc_cue) and not retro_validity:
            if strong_present and proc_cue:
                return {
                    "predicted_target_time": pub_iso,
                    "predicted_target_time_type": "query_time",
                    "resolver": self.name,
                    "extracted_dates": [c["iso"] for c in cands],
                }
            if strong_present and not retro_event:
                return {
                    "predicted_target_time": pub_iso,
                    "predicted_target_time_type": "query_time",
                    "resolver": self.name,
                    "extracted_dates": [c["iso"] for c in cands],
                }

        # Select latest past operative event date (triggering act)
        chosen = max(past_cands, key=lambda c: (c["iso"], c["granularity"] == "day", c["span"][0]))
        return {
            "predicted_target_time": chosen["iso"],
            "predicted_target_time_type": "event_time",
            "resolver": self.name,
            "extracted_dates": [c["iso"] for c in cands],
        }


class _LLMResolveSchema(BaseModel):
    predicted_target_time_type: Literal["query_time", "event_time"]
    predicted_target_time: str = Field(description="Normalized date YYYY-MM-DD")
    rationale: str = Field(description="Short rationale based strictly on query and published_at")


class LLMTemporalResolver:
    """Optional API-backed test-time resolver strictly consuming ONLY (query_text, published_at)."""

    name = "llm_independent_v1"

    def __init__(
        self,
        api_key: str,
        model_name: str = "gemini-3.1-flash-lite",
        prompt_path: Path | None = None,
        cache_path: Path | None = None,
    ):
        from google import genai  # Lazy import so offline runs have zero dependency

        self.genai = genai
        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name
        p_path = prompt_path or (Path(__file__).resolve().parent / "prompt" / "temporal_resolve.md")
        self.system_instruction = p_path.read_text(encoding="utf-8") if p_path.exists() else ""
        self.cache_path = cache_path
        self.cache: dict[str, dict] = {}
        if cache_path and cache_path.exists():
            try:
                self.cache = json.loads(cache_path.read_text(encoding="utf-8"))
            except Exception:
                self.cache = {}
        self._fallback = RuleBasedTemporalResolver()

    def resolve(self, query_text: str, published_at: str | None, cache_key: str | None = None) -> dict:
        pub_iso = normalize_pub_date(published_at)
        key = cache_key or f"{pub_iso}::{query_text[:120]}"
        if key in self.cache:
            return self.cache[key]

        prompt = f"published_at: {pub_iso}\nquery: {query_text}"
        try:
            resp = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=self.genai.types.GenerateContentConfig(
                    system_instruction=self.system_instruction,
                    response_mime_type="application/json",
                    response_schema=_LLMResolveSchema,
                    temperature=0.0,
                ),
            )
            if hasattr(resp, "parsed") and resp.parsed:
                data = resp.parsed.model_dump()
                pred_iso = normalize_pub_date(data.get("predicted_target_time"), default=pub_iso)
                out = {
                    "predicted_target_time": pub_iso if data["predicted_target_time_type"] == "query_time" else pred_iso,
                    "predicted_target_time_type": data["predicted_target_time_type"],
                    "resolver": self.name,
                    "rationale": data.get("rationale", ""),
                }
                self.cache[key] = out
                if self.cache_path:
                    tmp = self.cache_path.with_suffix(".tmp")
                    tmp.write_text(json.dumps(self.cache, ensure_ascii=False, indent=2), encoding="utf-8")
                    tmp.replace(self.cache_path)
                return out
        except Exception:
            pass
        return self._fallback.resolve(query_text, pub_iso)


def perturb_date(date_str: str, delta_days: int) -> str:
    """Deterministically shift YYYY-MM-DD by delta_days (positive or negative)."""
    iso = normalize_pub_date(date_str)
    dt = datetime.strptime(iso, "%Y-%m-%d") + timedelta(days=int(delta_days))
    return dt.strftime("%Y-%m-%d")


def build_perturbed_times(oracle_times: list[str], delta_days: int, seed: int = 42) -> list[str]:
    """Perturb oracle target dates by +/- delta_days with balanced seeded random signs."""
    if delta_days == 0:
        return [normalize_pub_date(t) for t in oracle_times]
    rng = random.Random(seed + abs(int(delta_days)))
    out = []
    for t in oracle_times:
        sign = rng.choice((-1, 1))
        out.append(perturb_date(t, sign * abs(int(delta_days))))
    return out
