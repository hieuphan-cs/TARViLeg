from typing import Literal
from pydantic import BaseModel, Field


class Criterion(BaseModel):
    passed: bool = Field(description='True if criteria are met, False if not met')
    reason: str = Field(description='Detailed reasons')

class ReviewOutput(BaseModel):
    time_extraction_correct: Criterion
    target_time_correct: Criterion
    query_date_plausible: Criterion = Field(alias='query_data_plausible')
    meaning_preserved: Criterion
    time_preserved: Criterion
    leakage_reduced: Criterion
    fluency: Criterion
    verdict: Literal["yes", "no"] = Field(description='yes if all criteria are met; otherwise, no')
    feedback_extract: str = Field(description='Provide specific feedback if the extraction is not accurate')
    feedback_transform: str = Field(description='Provide specific feedback if the transform is not accurate')