"""
Example 5 — Managing state and execution progress (runs offline, no API key).

A plan-and-execute agent has to track three things as it runs:
  - the PLAN (steps still to do)
  - PAST_STEPS (what's been done, with results)
  - whether it's DONE

This offline demo walks a fixed plan with deterministic steps so you can watch the
state move from "all to do" to "all done", one step at a time.

Run:
    python src/05_state_progress.py
"""
from typing import TypedDict, List

from langgraph.graph import StateGraph, START, END


class State(TypedDict):
    plan: List[str]        # remaining steps
    past_steps: List[str]  # completed steps + results


def execute_node(state: State) -> dict:
    step = state["plan"][0]
    result = f"result of '{step}'"
    remaining = state["plan"][1:]
    print(f"  doing: {step}")
    print(f"    remaining after this: {remaining}")
    return {"plan": remaining, "past_steps": state["past_steps"] + [f"{step} -> {result}"]}


def more_to_do(state: State) -> str:
    return "execute" if state["plan"] else "end"


builder = StateGraph(State)
builder.add_node("execute", execute_node)
builder.add_edge(START, "execute")
builder.add_conditional_edges("execute", more_to_do, {"execute": "execute", "end": END})
graph = builder.compile()


if __name__ == "__main__":
    plan = ["gather data", "analyze it", "write summary"]
    print(f"\nStarting plan: {plan}\n")
    result = graph.invoke({"plan": plan, "past_steps": []})
    print("\nAll steps done:")
    for s in result["past_steps"]:
        print(f"  - {s}")
    print(f"\nremaining plan: {result['plan']} (empty = finished)")
