"""
Example 4 — Managing state across reflection iterations (runs offline, no API key).

A reflection agent loops over the same state again and again. You need to track the
current draft, the round number, and ideally the HISTORY of scores so you can see
whether it's actually improving. This offline demo shows that state evolving across
iterations with deterministic (non-LLM) nodes.

Run:
    python src/04_state_iterations.py
"""
import operator
from typing import TypedDict, Annotated

from langgraph.graph import StateGraph, START, END

MAX_ROUNDS = 4


class State(TypedDict):
    draft: str
    rounds: int
    score_history: Annotated[list, operator.add]   # keep every round's score


def critic(state: State) -> dict:
    # Simulated: quality climbs a bit each round.
    score = round(5.0 + 1.3 * state.get("rounds", 0), 1)
    print(f"  round {state.get('rounds', 0)}: draft={state['draft']!r} -> score {score}")
    return {"score_history": [score]}


def refine(state: State) -> dict:
    r = state["rounds"] + 1
    return {"draft": f"draft-v{r}", "rounds": r}


def gate(state: State) -> str:
    last = state["score_history"][-1]
    if last >= 8.0 or state["rounds"] >= MAX_ROUNDS:
        return "stop"
    return "refine"


builder = StateGraph(State)
builder.add_node("critic", critic)
builder.add_node("refine", refine)
builder.add_edge(START, "critic")
builder.add_conditional_edges("critic", gate, {"refine": "refine", "stop": END})
builder.add_edge("refine", "critic")
graph = builder.compile()


if __name__ == "__main__":
    print("\nWatch the draft, round, and score history evolve each iteration:\n")
    result = graph.invoke({"draft": "draft-v0", "rounds": 0, "score_history": []})
    print(f"\nscore history: {result['score_history']}")
    print(f"final draft: {result['draft']} after {result['rounds']} rounds")
