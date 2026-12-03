"""
Example 8 — A real-world multi-step research agent.

Plan-and-execute shines on research: plan the angles to investigate, execute each
(with a search tool), replan as findings come in, and write a final answer when the
goal is met. This ties together the planner, a tool-using executor, and the replanner.

    plan -> execute (with tools) -> replan -> (done? write answer : next step) ...

Run:
    python src/08_research_agent.py
"""
from typing import TypedDict, List

from langchain.agents import create_agent
from langchain_core.tools import tool
from langgraph.graph import StateGraph, START, END

from llm import get_llm, MODEL
from schemas import Plan, Replan

llm = get_llm()
planner_llm = get_llm(temperature=0).with_structured_output(Plan)
replanner_llm = get_llm(temperature=0).with_structured_output(Replan)

MAX_STEPS = 6


@tool
def web_search(query: str) -> str:
    """Search the web for information (demo: canned snippets)."""
    data = {
        "electric": "EV sales grew ~30% year over year; battery cost keeps falling.",
        "charging": "Public charging networks are expanding but remain uneven by region.",
        "battery": "Solid-state batteries promise higher density but aren't mass-produced yet.",
        "policy": "Several governments offer EV purchase incentives and emissions targets.",
    }
    for k, v in data.items():
        if k in query.lower():
            return v
    return "No specific data; summarize from general knowledge."


executor = create_agent(
    model=MODEL, tools=[web_search],
    system_prompt="Carry out one research step. Use web_search for facts. Be concise.",
)


class State(TypedDict):
    goal: str
    plan: List[str]
    past_steps: List[str]
    answer: str
    count: int


def plan_node(state: State) -> dict:
    p = planner_llm.invoke(f"Make a 3-5 step research plan for: {state['goal']}")
    print(f"[plan] {p.steps}")
    return {"plan": p.steps, "past_steps": [], "count": 0}


def execute_node(state: State) -> dict:
    step = state["plan"][0]
    done = "\n".join(state["past_steps"]) or "(nothing yet)"
    out = executor.invoke({"messages": [{"role": "user",
        "content": f"Goal: {state['goal']}\nDone:\n{done}\n\nDo this step:\n{step}"}]})
    result = out["messages"][-1].content.strip()
    print(f"[exec] {step}")
    return {"past_steps": state["past_steps"] + [f"{step}: {result}"],
            "count": state["count"] + 1}


def replan_node(state: State) -> dict:
    done = "\n".join(state["past_steps"])
    r = replanner_llm.invoke(
        f"Goal: {state['goal']}\n\nFindings so far:\n{done}\n\n"
        f"Remaining plan: {state['plan'][1:]}\n\n"
        "If you have enough to answer, set done=true and write final_answer. "
        "Otherwise give the remaining_steps."
    )
    if r.done:
        print("[replan] goal met -> writing answer")
        return {"answer": r.final_answer, "plan": []}
    print(f"[replan] continue: {r.remaining_steps}")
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
    goal = "Summarize the state of electric vehicle adoption and its main blockers"
    print(f"GOAL: {goal}\n")
    result = graph.invoke({"goal": goal})
    print(f"\n=== FINAL ANSWER ===\n{result.get('answer') or result['past_steps'][-1]}")
