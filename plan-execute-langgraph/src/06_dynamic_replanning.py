"""
Example 6 — Dynamic replanning (runs offline, no API key).

The feature that separates plan-and-execute from a fixed checklist: after each step,
the agent can CHANGE the plan based on what it learned. A step might reveal that another
step is unnecessary, or that a new step is needed. This offline demo simulates a
replanner that reacts to step results — dropping and adding steps as it goes.

Run:
    python src/06_dynamic_replanning.py
"""
from typing import TypedDict, List

from langgraph.graph import StateGraph, START, END


class State(TypedDict):
    plan: List[str]
    past_steps: List[str]
    count: int


def execute_node(state: State) -> dict:
    step = state["plan"][0]
    print(f"  [exec] {step}")
    return {"past_steps": state["past_steps"] + [step], "count": state["count"] + 1}


def replan_node(state: State) -> dict:
    """Simulated replanner: adapt the remaining plan based on what just happened."""
    remaining = state["plan"][1:]
    last = state["past_steps"][-1]

    # Example adaptations a real LLM replanner would decide:
    if last == "check if cache already has the answer":
        # the cache hit means we can skip the expensive fetch
        remaining = [s for s in remaining if s != "fetch from slow API"]
        print("    replan: cache hit -> dropping 'fetch from slow API'")
    if last == "analyze data" and "double-check outliers" not in remaining:
        # analysis revealed we need an extra verification step
        remaining = ["double-check outliers"] + remaining
        print("    replan: found outliers -> adding 'double-check outliers'")

    return {"plan": remaining}


def should_continue(state: State) -> str:
    if not state["plan"] or state["count"] >= 8:
        return "end"
    return "execute"


builder = StateGraph(State)
builder.add_node("execute", execute_node)
builder.add_node("replan", replan_node)
builder.add_edge(START, "execute")
builder.add_edge("execute", "replan")
builder.add_conditional_edges("replan", should_continue, {"execute": "execute", "end": END})
graph = builder.compile()


if __name__ == "__main__":
    plan = ["check if cache already has the answer", "fetch from slow API",
            "analyze data", "write report"]
    print(f"\nInitial plan: {plan}\n")
    result = graph.invoke({"plan": plan, "past_steps": [], "count": 0})
    print(f"\nActually executed: {result['past_steps']}")
    print("Note: the plan changed mid-run — that's dynamic replanning.")
