"""
Structured type for the critic.

Making the critic return a structured Critique — a score, a pass/fail, and concrete
issues — is what lets the loop decide whether to stop and gives the refiner something
specific to act on.
"""
from typing import List

from pydantic import BaseModel, Field


class Critique(BaseModel):
    """The critic's verdict on one draft."""

    score: float = Field(
        ge=0.0, le=10.0,
        description="Overall quality score from 0 to 10.",
    )
    passed: bool = Field(
        description="True if the draft is good enough to stop refining.",
    )
    issues: List[str] = Field(
        default_factory=list,
        description="Specific, actionable problems to fix. Empty if it passed.",
    )
