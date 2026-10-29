from __future__ import annotations

import json
import os
import re
import time
from typing import Optional
from google import genai
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

from data.review.review_format import ReviewOutput


def clean_json(text: str) -> dict | None:
    s = text.strip()
    s = re.sub(r"^```(?:json)?\s*", "", s)
    s = re.sub(r"\s*```$", "", s)
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        pass

    start = s.find("{")
    end = s.rfind("}")
    if start != -1 and end != -1 and end > start:
        cleaned = s[start : end + 1]
    else:
        cleaned = s

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"(\{.*\})", s, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except Exception:
                pass
    return None


class Review:
    """Review stage: Evaluates quality and temporal consistency of transformed questions."""

    FALLBACK_MODELS = ["gemini-3.1-flash-lite", "gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-3-flash-preview"]
    DISABLED_MODELS: set[str] = set()

    def __init__(
        self,
        api_key: str | None = None,
        model_name: str = "gemini-3.1-flash-lite",
        system_instruction: str = "",
        retry: int = 3,
        delay: float = 2.0,
    ):
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        self.model_name = model_name
        self.system_instruction = system_instruction
        self.retry = retry
        self.delay = delay
        self.client = genai.Client(api_key=self.api_key)

    def generate(self, content: str) -> dict | None:
        models_to_try = [self.model_name] + [m for m in self.FALLBACK_MODELS if m != self.model_name]
        models_to_try = [m for m in models_to_try if m not in self.DISABLED_MODELS]

        for model in models_to_try:
            for attempt in range(1, self.retry + 1):
                try:
                    response = self.client.models.generate_content(
                        model=model,
                        contents=content,
                        config=genai.types.GenerateContentConfig(
                            system_instruction=self.system_instruction,
                            response_mime_type="application/json",
                            response_schema=ReviewOutput,
                            temperature=0.1,
                        ),
                    )
                    if hasattr(response, "parsed") and response.parsed:
                        return response.parsed.model_dump()
                    res = clean_json(response.text)
                    if res:
                        return res

                except Exception as e:
                    err_msg = str(e)
                    print(f"[Review API {model} Attempt {attempt}/{self.retry}]: {err_msg[:100]}")

                    if "per day limit exceeded" in err_msg or "404" in err_msg:
                        print(f"[Review] Model {model} exceeded daily quota / not found. Disabling for session.")
                        self.DISABLED_MODELS.add(model)
                        break

                    delay = self.delay * (2 ** (attempt - 1))
                    if "429" in err_msg:
                        delay = max(delay, 5.0)
                    if attempt < self.retry:
                        time.sleep(delay)
                    else:
                        break  # Try next model

        return None


if __name__ == "__main__":
    with open("data/review/prompt/review.md", "r", encoding="utf-8") as f:
        instruction = f.read()

    reviewer = Review(model_name="gemini-3.1-flash-lite", system_instruction=instruction)

    test_prompt = """CÂU HỎI GỐC (Q1):
    Tháng 8/2023 tôi bị kết án 3 năm tù nhưng cho hưởng án treo. Tháng 3/2026 tôi chấp hành xong thời gian thử thách. Đến ngày 06/02/2026 tôi có hành vi trộm cắp tài sản trị giá 4 triệu đồng. Vậy tôi có phạm tội không và áp dụng quy định nào?

    THỜI GIAN ĐƯỢC TRÍCH XUẤT:
    - insert_time: 06/02/2026
    - time_expressions: Tháng 8/2023, Tháng 3/2026, ngày 06/02/2026

    CÂU HỎI BIẾN ĐỔI (Q2):
    Một người bị tuyên phạt 3 năm tù cho hưởng án treo từ Tháng 8/2023, dự kiến hoàn thành thời gian thử thách vào Tháng 3/2026. Tuy nhiên, vào ngày 06/02/2026, người này lại thực hiện hành vi trộm cắp tài sản trị giá 4 triệu đồng. Căn cứ quy định pháp luật hình sự, hành vi này có cấu thành tội phạm mới trong thời gian thử thách không?"""

    result = reviewer.generate(test_prompt)
    print(json.dumps(result, ensure_ascii=False, indent=2))
