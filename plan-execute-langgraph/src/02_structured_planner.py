"""
Example 2 — Designing the planner: structured execution plans.

A plan made of free text is hard to execute reliably. Force a structured Plan (a clean
list of steps) with Pydantic, so the executor gets a tidy, ordered to-do list every time.

Run:
    python src/02_structured_planner.py
"""
from llm import get_llm
from schemas import Plan

# with_structured_output makes the planner return a validated Plan.
planner_llm = get_llm(temperature=0).with_structured_output(Plan)


def make_plan(goal: str) -> Plan:
    return planner_llm.invoke(
        "You are a planner. Break the goal into 3-6 ordered steps. "
        "Each step must be ONE concrete action that moves toward the goal.\n"
        f"Goal: {goal}"
    )


if __name__ == "__main__":
    for goal in [
        "Write a launch announcement for a new note-taking app",
        "Figure out whether to migrate a service from AWS to GCP",
    ]:
        p = make_plan(goal)
        print(f"\nGOAL: {goal}")
        print(f"PLAN ({len(p.steps)} steps):")
        for i, step in enumerate(p.steps, 1):
            print(f"  {i}. {step}")
