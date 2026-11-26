from google import genai
import time
try:
    from .review_format import ReviewOutput
except ImportError:
    from review_format import ReviewOutput


class Review:
    def __init__(
        self, 
        api_key: str,
        model_name: str = 'gemini-3.5-flash-lite',
        system_instruction: str = '',
        retry: int = 3,
        delay: int = 3
    ):
        self.api_key = api_key
        self.model_name = model_name
        self.system_instruction = system_instruction
        self.retry = retry
        self.delay = delay
        self.client = genai.Client(api_key=self.api_key)

    def generate(self, content: str):
        for attempt in range(1, self.retry + 1):
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=content,
                    config=genai.types.GenerateContentConfig(
                        system_instruction=self.system_instruction,
                        response_mime_type="application/json",
                        response_schema=ReviewOutput,
                        temperature=0.1,
                    )
                )
                if hasattr(response, "parsed") and response.parsed:
                    return response.parsed.model_dump()
                raise ValueError("Output does not match ReviewOutput schema")
            except Exception as e:
                delay = self.delay * (2 ** (attempt - 1))
                print(f"[Attempt {attempt}/{self.retry}] Review API error: {e}. Retrying in {delay}s...")
                time.sleep(delay)
        return None