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

from data.transform.transform_format import TransformOutput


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


class Transformation:
    """Transformation stage: Rewrites questions into temporal queries while removing data leakage."""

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
                            response_schema=TransformOutput,
                            temperature=0.3,
                        ),
                    )
                    if hasattr(response, "parsed") and response.parsed:
                        return response.parsed.model_dump()
                    res = clean_json(response.text)
                    if res:
                        return res

                except Exception as e:
                    err_msg = str(e)
                    print(f"[Transform API {model} Attempt {attempt}/{self.retry}]: {err_msg[:100]}")

                    # If daily quota exhausted or model not found, disable model and switch immediately
                    if "per day limit exceeded" in err_msg or "404" in err_msg:
                        print(f"[Transform] Model {model} exceeded daily quota / not found. Disabling for session.")
                        self.DISABLED_MODELS.add(model)
                        break

                    delay = self.delay * (2 ** (attempt - 1))
                    if "429" in err_msg:
                        delay = max(delay, 5.0)  # Pacing on rate limit
                    if attempt < self.retry:
                        time.sleep(delay)
                    else:
                        break  # Try next model

        return None


if __name__ == "__main__":
    with open("data/transform/prompt/transform.md", "r", encoding="utf-8") as f:
        instruction = f.read()

    transformer = Transformation(model_name="gemini-3.1-flash-lite", system_instruction=instruction)

    test_prompt = """CÂU HỎI GỐC:
    Tháng 8/2023 tôi bị kết án 3 năm tù nhưng cho hưởng án treo. Tháng 3/2026 tôi chấp hành xong thời gian thử thách. Đến ngày 06/02/2026 tôi có hành vi trộm cắp tài sản trị giá 4 triệu đồng. Vậy tôi có phạm tội không và áp dụng quy định nào?

    TIÊU ĐỀ: Phạm tội mới trong thời gian thử thách của án treo

    BIỂU THỨC THỜI GIAN PHẢI GIỮ:
    Tháng 8/2023, Tháng 3/2026, ngày 06/02/2026, ngày 31/8/2023"""

    result = transformer.generate(test_prompt)
    print(json.dumps(result, ensure_ascii=False, indent=2))
