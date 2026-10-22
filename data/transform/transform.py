from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

load_dotenv(ROOT / ".env")

from data.transform.transform_format import TransformOutput


def clean_json(text: str) -> dict | None:
    if not text:
        return None
    cleaned = text.strip()
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    elif cleaned.startswith("```"):
        cleaned = cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
    try:
        return json.loads(cleaned.strip())
    except json.JSONDecodeError:
        return None


class Transformation:
    """Transformation stage: Rewrites questions into temporal queries while removing data leakage."""

    def __init__(
        self,
        api_key: str | None = None,
        model_name: str = "gemini-2.5-flash",
        system_instruction: str = "",
        retry: int = 3,
        delay: float = 2.0,
    ):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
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
                        response_schema=TransformOutput,
                        temperature=0.3,
                    ),
                )
                if hasattr(response, "parsed") and response.parsed:
                    return response.parsed.model_dump()
                return clean_json(response.text)

            except Exception as e:
                delay = self.delay * (2 ** (attempt - 1))
                print(f"[Attempt {attempt}/{self.retry}] Transform API error: {e}. Retrying in {delay:.1f}s...")
                time.sleep(delay)

        return None


def main():
    prompt_file = ROOT / "data" / "transform" / "prompt" / "transform.md"
    system_instruction = prompt_file.read_text(encoding="utf-8") if prompt_file.exists() else ""

    transformer = Transformation(
        model_name="gemini-2.5-flash",
        system_instruction=system_instruction,
        retry=3,
        delay=2.0,
    )

    qa_file = ROOT / "data" / "QA" / "QA1.json"
    if not qa_file.exists():
        print(f"File {qa_file} not found.")
        return

    with open(qa_file, "r", encoding="utf-8") as f:
        qa_data = json.load(f)

    print(f"Loaded {len(qa_data)} items for transform test (running first 3 items)...")
    results = []
    for item in qa_data[:3]:
        content = (
            f"CÂU HỎI GỐC:\n{item.get('question')}\n\n"
            f"TIÊU ĐỀ: {item.get('title', '')}"
        )
        res = transformer.generate(content)
        results.append({
            "id": item.get("id"),
            "original_question": item.get("question"),
            "transform_result": res,
        })
        print(f"Processed item {item.get('id')}")

    out_file = ROOT / "data" / "transform" / "transform_results_sample.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"Done. Saved sample to: {out_file}")


if __name__ == "__main__":
    main()
