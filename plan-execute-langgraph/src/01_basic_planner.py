"""
Example 1 — A basic plan-and-execute agent in plain Python.

The core idea with no framework: first make a PLAN (a list of steps), then EXECUTE
each step in order, carrying results forward, and finally combine them into an answer.
Planning and doing are two separate phases — that's the whole point.

Run:
    python src/01_basic_planner.py
"""
from llm import get_llm

llm = get_llm()


def plan(goal: str) -> list[str]:
    """PLAN phase: break the goal into ordered steps."""
    out = llm.invoke(
        f"Break this goal into 3-4 short, ordered steps (one per line, no numbers):\n{goal}"
    ).content
    return [line.strip("-• ").strip() for line in out.splitlines() if line.strip()]


def execute(step: str, notes: str) -> str:
    """EXECUTE phase: carry out one step, using what we've learned so far."""
    return llm.invoke(
        f"Notes so far:\n{notes or '(none)'}\n\nNow do this step and report the result "
        f"in 2 sentences:\n{step}"
    ).content.strip()


def run(goal: str) -> str:
    steps = plan(goal)                       # 1. plan up front
    print(f"PLAN ({len(steps)} steps):")
    for i, s in enumerate(steps, 1):
        print(f"  {i}. {s}")

    notes = ""
    for i, step in enumerate(steps, 1):      # 2. execute each in order
        result = execute(step, notes)
        notes += f"\nStep {i} ({step}): {result}"
        print(f"\n[done step {i}] {result}")

    # 3. final answer from everything gathered
    return llm.invoke(f"Goal: {goal}\n\nNotes:\n{notes}\n\nWrite the final answer.").content.strip()


if __name__ == "__main__":
    goal = "Compare REST and GraphQL and recommend one for a mobile app backend"
    print(f"GOAL: {goal}\n")
    print(f"\n=== FINAL ANSWER ===\n{run(goal)}")
