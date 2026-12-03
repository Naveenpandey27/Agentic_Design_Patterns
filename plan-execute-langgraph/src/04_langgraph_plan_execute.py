"""
Example 4 — The full plan-and-execute loop in LangGraph.

The classic shape: PLAN once, then EXECUTE the first step, then REPLAN (decide what's
left or whether we're done), and loop. The replanner is what makes this adaptive —
after each step it looks at the result and updates the remaining plan.

    plan -> execute -> replan -> (done? END : execute next) ...

Run:
    python src/04_langgraph_plan_execute.py
"""
from typing import TypedDict, List

from langgraph.graph import StateGraph, START, END

from llm import get_llm
from schemas import Plan, Replan

llm = get_llm()
planner_llm = get_llm(temperature=0).with_structured_output(Plan)
replanner_llm = get_llm(temperature=0).with_structured_output(Replan)

MAX_STEPS = 6


class State(TypedDict):
    goal: str
    plan: List[str]
    past_steps: List[str]
    answer: str
    count: int


def plan_node(state: State) -> dict:
    p = planner_llm.invoke(f"Make a 3-5 step plan for: {state['goal']}")
    print(f"  [plan] {p.steps}")
    return {"plan": p.steps, "past_steps": [], "count": 0}


def execute_node(state: State) -> dict:
    step = state["plan"][0]                       # do the first remaining step
    done = "\n".join(state["past_steps"]) or "(nothing yet)"
    result = llm.invoke(
        f"Goal: {state['goal']}\nDone:\n{done}\n\nCarry out this step in 2 sentences:\n{step}"
    ).content.strip()
    print(f"  [exec] {step} -> {result[:70]}...")
    return {"past_steps": state["past_steps"] + [f"{step}: {result}"],
            "count": state["count"] + 1}


def replan_node(state: State) -> dict:
    done = "\n".join(state["past_steps"])
    r = replanner_llm.invoke(
        f"Goal: {state['goal']}\n\nSteps done:\n{done}\n\n"
        f"Original remaining plan: {state['plan'][1:]}\n\n"
        "If the goal is met, set done=true and give final_answer. "
        "Otherwise list the remaining_steps still needed."
    )
    if r.done:
        return {"answer": r.final_answer, "plan": []}
    return {"plan": r.remaining_steps}


def should_end(state: State) -> str:
    if state.get("answer") or not state["plan"] or state["count"] >= MAX_STEPS:
        return "end"
    return "execute"


builder = StateGraph(State)
builder.add_node("plan", plan_node)
builder.add_node("execute", execute_node)
builder.add_node("replan", replan_node)
builder.add_edge(START, "plan")
builder.add_edge("plan", "execute")
builder.add_edge("execute", "replan")
builder.add_conditional_edges("replan", should_end, {"execute": "execute", "end": END})
graph = builder.compile()


if __name__ == "__main__":
    goal = "Recommend a database for a small analytics dashboard and justify it"
    print(f"GOAL: {goal}\n")
    result = graph.invoke({"goal": goal})
    print(f"\n=== FINAL ANSWER ===\n{result.get('answer') or result['past_steps'][-1]}")
