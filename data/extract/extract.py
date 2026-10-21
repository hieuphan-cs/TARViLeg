import json
import google.genai as genai


class Extraction:
    def __init__(self, api_key, model_name, system_prompt):
        self.api_key = api_key
        self.model_name = model_name
        self.system_prompt = system_prompt

    def generate(self, question):
        client = genai.Client(api_key=self.api_key)
        
        response = client.models.generate_content(
            model=self.model_name,
            config=genai.types.GenerateContentConfig(
                system_instruction=self.system_prompt,
                response_mime_type='application/json',
                response_schema={}
            )
        )

        return response.text




