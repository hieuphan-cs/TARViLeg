"""
Generation package for TARViLeg.
"""

from src.generation.context_builder import LegalContextBuilder
from src.generation.gemma_generator import GemmaLegalGenerator
from src.generation.prompt_manager import PromptManager

__all__ = [
    "PromptManager",
    "LegalContextBuilder",
    "GemmaLegalGenerator",
]
