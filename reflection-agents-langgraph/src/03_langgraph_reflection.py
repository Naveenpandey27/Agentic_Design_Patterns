"""
Example 3 — The reflection loop in LangGraph.

The loop becomes a graph: generate once, then bounce between critic and refiner. A
conditional edge after the critic decides: good enough (or out of rounds)? -> END.
Otherwise -> refine, then back to the critic. That backward edge is the whole trick.

    generate -> critic -> (pass / out of rounds?) --no--> refine -> critic ...
                                                   --yes-> END

Run:
    python src/03_langgraph_reflection.py
"""
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from llm import get_llm
from schemas import Critique

llm = get_llm()
critic_llm = get_llm(temperature=0).with_structured_output(Critique)

MAX_ROUNDS = 3


class State(TypedDict):
    task: str
    draft: str
    critique: Critique
    rounds: int


def generate(state: State) -> dict:
    draft = llm.invoke(f"Write a short, clear paragraph: {state['task']}").content.strip()
    return {"draft": draft, "rounds": 0}


def critic(state: State) -> dict:
    c = critic_llm.invoke(
        f"Strict editor. Score 0-10, pass only if 8+, list issues.\n"
        f"Task: {state['task']}\n\nDraft:\n{state['draft']}"
    )
    print(f"  round {state['rounds']}: score={c.score} passed={c.passed}")
    return {"critique": c}


def refine(state: State) -> dict:
    issues = "\n".join(f"- {i}" for i in state["critique"].issues)
    draft = llm.invoke(
        f"Task: {state['task']}\n\nDraft:\n{state['draft']}\n\n"
        f"Fix these issues:\n{issues}\n\nRewrite it."
    ).content.strip()
    return {"draft": draft, "rounds": state["rounds"] + 1}


def should_continue(state: State) -> str:
    """Stop if the critic passed it OR we've hit the round limit."""
    if state["critique"].passed or state["rounds"] >= MAX_ROUNDS:
        return "stop"
    return "refine"


builder = StateGraph(State)
builder.add_node("generate", generate)
builder.add_node("critic", critic)
builder.add_node("refine", refine)
builder.add_edge(START, "generate")
builder.add_edge("generate", "critic")
builder.add_conditional_edges("critic", should_continue, {"refine": "refine", "stop": END})
builder.add_edge("refine", "critic")   # the reflection loop
graph = builder.compile()


if __name__ == "__main__":
    task = "explain what an API is, for a non-technical person"
    print(f"TASK: {task}\n")
    result = graph.invoke({"task": task})
    print(f"\n=== FINAL DRAFT (after {result['rounds']} refinements) ===\n{result['draft']}")
