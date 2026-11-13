from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class TimeExpression(BaseModel):
    text: str = Field(description='Copy the time string verbatim from the question')
    kind: Literal['absolute', 'relative', 'other'] = Field(description='Classification: absolute (specific dates/times), relative (relative to the time of the query), other (duration, age)')
    role: Literal["event", "query_context", "other"] = Field(description='Role: event (associated event), query_context (time of inquiry), other (other)')

class EventTime(BaseModel):
    has_event_time: bool = Field(description='True if the question involves a specific legal event from the past')
    event_expression: Optional[str] = Field(None, description='Original expression of the timing of the key event')
    time: Optional[str] = Field(None, description='Anchor timestamp in the format dd/mm/yyyy, mm/yyyy, or yyyy')
    operator: Optional[Literal['exact', 'before', 'after', 'between']] = Field(None, description='Temporal relation operator for an event relative to an anchor point')


class ExtractOutput(BaseModel):
    time_expressions: list[TimeExpression] = Field(default_factory=list, description='All time expressions in the question')
    query_time: Optional[str] = Field(None, description='Time of asking the question (yyyy, mm/yyyy, dd/mm/yyyy, or null)')
    event_time: EventTime = Field(description='Timeline information for key legal events')
    target_time_type: Literal['event_time', 'query_time'] = Field(description='Applying the law based on the time of a past event versus the time of the current inquiry')
    target_time: Optional[str] = Field(None, description='The reference timestamp for matching legal provisions (or null)')
    rationale: str = Field(description='Provide a brief explanation (1-3 sentences) for the basis of the choice')