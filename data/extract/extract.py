import json
import re
import time
from pathlib import Path
import google.genai as genai

try:
    from .extract_format import ExtractOutput
except ImportError:
    from extract_format import ExtractOutput


def clean_json(s: str) -> dict | None:
    if not s:
        return None
    cleaned = re.sub(r"^```(?:json)?\s*", "", s.strip(), flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned.strip())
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


class Extraction:
    def __init__(
        self,
        api_key: str,
        model_name: str = "gemini-3.8-flash",
        system_instruction: str = "",
        retry: int = 3,
        delay: int = 3,
    ):
        self.api_key = api_key
        self.model_name = model_name
        self.system_instruction = system_instruction
        self.retry = retry
        self.delay = delay
        self.client = genai.Client(api_key=self.api_key)

    def generate(self, content: str) -> dict | None:
        for attempt in range(1, self.retry + 1):
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=content,
                    config=genai.types.GenerateContentConfig(
                        system_instruction=self.system_instruction,
                        response_mime_type="application/json",
                        response_schema=ExtractOutput,
                        temperature=0.1,
                    ),
                )
                if hasattr(response, "parsed") and response.parsed:
                    return response.parsed.model_dump()
                return clean_json(response.text)

            except Exception as e:
                delay = self.delay * (2 ** (attempt - 1))
                print(f"[Extract API Error {attempt}/{self.retry}]: {e}")
                if attempt < self.retry:
                    time.sleep(delay)
                else:
                    return None
        return None


if __name__ == "__main__":
    prompt_path = Path(__file__).parent / "prompt" / "extract.md"
    prompt_text = prompt_path.read_text(encoding="utf-8") if prompt_path.exists() else ""
    extractor = Extraction(
        api_key="AIzaSyD7gmnWonl8NSANcSQBRPwR26Ir5BBsQCY",
        model_name="gemini-3.8-flash",
        system_instruction=prompt_text,
    )
    test_q = "Chị A được cấp giấy chứng nhận sở hữu bất động sản vào tháng 4/2012. Tháng 1/2013 sáp nhập tài sản."
    res = extractor.generate(test_q)
    print("Test extract result:", json.dumps(res, ensure_ascii=False, indent=2))
