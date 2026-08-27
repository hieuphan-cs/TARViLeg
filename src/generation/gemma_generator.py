"""
Google GenAI (Gemma / Gemini) Generator for TARViLeg.
"""

import time
import warnings
from typing import List, Optional

# Suppress cosmetic SDK warnings
warnings.filterwarnings("ignore", message=".*automatic function calling.*")

from google import genai
from google.genai import types

from src.core.config import AppSettings, settings
from src.core.exceptions import AuthenticationError, GenerationError
from src.core.logger import logger
from src.generation.context_builder import LegalContextBuilder
from src.generation.prompt_manager import PromptManager
from src.schemas.response import Citation, LLMAnswer, RetrievedDocument


class GemmaLegalGenerator:
    """
    LLM Generator using Google GenAI SDK.
    """

    def __init__(
        self,
        config: Optional[AppSettings] = None,
        prompt_manager: Optional[PromptManager] = None,
        context_builder: Optional[LegalContextBuilder] = None
    ):
        self.config = config or settings
        self.prompt_manager = prompt_manager or PromptManager()
        self.context_builder = context_builder or LegalContextBuilder()
        
        api_key = self.config.google_api_key
        if not api_key:
            logger.warning("GOOGLE_API_KEY is not set. Generation will fail unless configured.")
            self.client = None
        else:
            self.client = genai.Client(api_key=api_key)

    def generate(
        self,
        query: str,
        retrieved_docs: List[RetrievedDocument]
    ) -> LLMAnswer:
        """
        Generate answer based on retrieved documents context.
        """
        if not self.client:
            raise AuthenticationError(
                "GOOGLE_API_KEY chưa được thiết lập. Vui lòng cập nhật file .env hoặc biến môi trường."
            )

        start_time = time.perf_counter()

        # Build Context & Prompt
        context_str = self.context_builder.build_context(retrieved_docs)
        prompt_str = self.prompt_manager.build_rag_prompt(query=query, context=context_str)

        gen_cfg = self.config.generator
        model_name = gen_cfg.model_name

        try:
            logger.info(f"Calling GenAI Generator ([cyan]{model_name}[/cyan])...")
            
            chat = self.client.chats.create(
                model=model_name,
                config=types.GenerateContentConfig(
                    system_instruction=self.prompt_manager.system_instruction,
                    temperature=gen_cfg.temperature,
                    top_p=gen_cfg.top_p,
                    top_k=gen_cfg.top_k,
                    max_output_tokens=gen_cfg.max_output_tokens,
                )
            )

            response = chat.send_message(prompt_str)

            # Extract pure non-thought text parts
            text_parts = []
            if response.candidates:
                candidate = response.candidates[0]
                if candidate.content and candidate.content.parts:
                    for part in candidate.content.parts:
                        if not getattr(part, "thought", False) and part.text:
                            text_parts.append(part.text)

            answer_text = "".join(text_parts).strip()

            # Fallback if text_parts was empty
            if not answer_text and response.candidates:
                candidate = response.candidates[0]
                if candidate.content and candidate.content.parts:
                    for part in candidate.content.parts:
                        if part.text:
                            text_parts.append(part.text)
                    answer_text = "".join(text_parts).strip()

            if not answer_text:
                answer_text = "Mô hình không trả về nội dung câu trả lời."

        except Exception as e:
            logger.error(f"GenAI API Call failed: {e}")
            raise GenerationError(f"Lỗi khi gọi API Gemma/Gemini: {e}")

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0

        # Extract structured citations from retrieved documents
        citations: List[Citation] = []
        for doc in retrieved_docs:
            meta = doc.metadata
            citations.append(
                Citation(
                    document_title=meta.document_title or "Không rõ",
                    doc_identity=meta.doc_identity,
                    article_number=str(meta.article_number) if meta.article_number is not None else None,
                    clause_number=str(meta.clause_number) if meta.clause_number is not None else None,
                    effect_date=meta.effect_date,
                    effect_status_name=meta.effect_status_name
                )
            )

        return LLMAnswer(
            query=query,
            answer=answer_text,
            context=context_str,
            retrieved_documents=retrieved_docs,
            citations=citations,
            model_name=model_name,
            generation_time_ms=elapsed_ms
        )
