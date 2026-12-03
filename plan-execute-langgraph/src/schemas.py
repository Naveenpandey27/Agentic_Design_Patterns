"""
Structured types for planning.

The planner returns a Plan — an ordered list of Steps. Making this structured (not
free text) is what lets the executor walk the steps one by one and lets the replanner
decide what's left to do.
"""
from typing import List

from pydantic import BaseModel, Field


class Step(BaseModel):
    """One step in an execution plan."""

    task: str = Field(description="A single, concrete action to carry out.")


class Plan(BaseModel):
    """An ordered list of steps that together accomplish the goal."""

    steps: List[str] = Field(
        description="3 to 6 ordered steps. Each is one concrete action.",
    )


class Replan(BaseModel):
    """The replanner's decision after a step finishes."""

    done: bool = Field(description="True if the goal is now fully met.")
    final_answer: str = Field(
        default="",
        description="The answer to return, if done is True.",
    )
    remaining_steps: List[str] = Field(
        default_factory=list,
        description="The updated list of steps still to do, if not done.",
    )
