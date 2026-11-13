from typing import List, Literal
from pydantic import BaseModel, Field


Technique = Literal[
    "paraphrase",
    "structural_rewriting",
    "fact_reordering",
    "question_reformulation",
    "perspective_transformation",
]

class TransformOutput(BaseModel):
    transformed_query: str = Field(description='The question has been rewritten, with its original meaning and all timeframes fully preserved')
    techniques_applied: List[Technique] = Field(description='List of rewriting techniques used')
    notes: str = Field(description='Brief notes on key changes')