from google import genai
import time
from pathlib import Path
import json
try:
    from .transform_format import TransformOutput
except ImportError:
    from transform_format import TransformOutput

class Transformation:
    def __init__(
        self,
        api_key: str,
        model_name: str = 'gemini-3.1-flash-lite',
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

    def generate(self, content):
        for attempt in range(1, self.retry + 1):
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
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
                raise ValueError("Output does not match TransformOutput schema")
            except Exception as e:
                delay = self.delay * (2 ** (attempt - 1))
                print(f"[Attempt {attempt}/{self.retry}] Transform API error: {e}. Retrying in {delay}s...")
                time.sleep(delay)

        return None  


if __name__ == "__main__":
    prompt_path =  Path("prompt/transform.md")
    prompt_text = prompt_path.read_text(encoding="utf-8") if prompt_path.exists() else ""
    transformer = Transformation(
        api_key="",
        system_instruction=prompt_text,
    )
    test_q = "Chị A được cấp giấy chứng nhận sở hữu bất động sản vào tháng 4/2012. Tháng 1/2013 sáp nhập tài sản."
    res = transformer.generate(test_q)
    print("Test extract result:", json.dumps(res, ensure_ascii=False, indent=2))  