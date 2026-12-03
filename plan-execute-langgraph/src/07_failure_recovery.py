"""
Example 7 — Handling failed tasks, retries, and recovery (runs offline, no API key).

A step can fail. A good plan-and-execute agent doesn't crash — it retries the step, and
if it still fails, it either routes around it (replan) or records the failure and moves
on. This offline demo simulates flaky steps and shows retry + recover-and-continue.

Run:
    python src/07_failure_recovery.py
"""
import random
from typing import TypedDict, List

from langgraph.graph import StateGraph, START, END

MAX_RETRIES = 3


class State(TypedDict):
    plan: List[str]
    results: List[str]
    count: int


def try_step(step: str) -> str:
    """Simulate a step that sometimes fails."""
    if random.random() < 0.5:
        raise RuntimeError("step failed")
    return f"ok: {step}"


def execute_node(state: State) -> dict:
    step = state["plan"][0]
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            result = try_step(step)
            print(f"  [{step}] succeeded on attempt {attempt}")
            return {"plan": state["plan"][1:], "results": state["results"] + [result],
                    "count": state["count"] + 1}
        except Exception as exc:  # noqa: BLE001
            print(f"  [{step}] attempt {attempt} failed ({exc})")
    # retries exhausted -> record failure, skip, keep going (don't crash the whole plan)
    print(f"  [{step}] giving up -> recording failure and moving on")
    return {"plan": state["plan"][1:],
            "results": state["results"] + [f"FAILED: {step}"],
            "count": state["count"] + 1}


def more(state: State) -> str:
    return "execute" if state["plan"] else "end"


builder = StateGraph(State)
builder.add_node("execute", execute_node)
builder.add_edge(START, "execute")
builder.add_conditional_edges("execute", more, {"execute": "execute", "end": END})
graph = builder.compile()


if __name__ == "__main__":
    random.seed(2)
    plan = ["load data", "clean data", "run model", "save results"]
    print(f"\nPlan: {plan}\n")
    result = graph.invoke({"plan": plan, "results": [], "count": 0})
    print("\nOutcome of each step:")
    for r in result["results"]:
        print(f"  - {r}")
    failed = [r for r in result["results"] if r.startswith("FAILED")]
    print(f"\n{len(result['results']) - len(failed)} ok, {len(failed)} failed — "
          "the plan finished anyway.")
