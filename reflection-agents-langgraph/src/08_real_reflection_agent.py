"""
Example 8 — A real-world reflection agent: a self-improving writer.

Puts everything together on a real task — writing a short blog intro. The agent drafts,
a structured critic scores it on criteria, and the refiner fixes the exact issues, with
three stopping conditions (passed / round cap / no improvement). It keeps a score
history so you can see the quality climb.

    generate -> critic -> (stop?) --no--> refine -> critic ...
                                  --yes-> END

Run:
    python src/08_real_reflection_agent.py
"""
import operator
from typing import TypedDict, Annotated

from langgraph.graph import StateGraph, START, END

from llm import get_llm
from schemas import Critique

llm = get_llm(temperature=0.7)
critic_llm = get_llm(temperature=0).with_structured_output(Critique)

PASS_BAR = 8.0
MAX_ROUNDS = 4
MIN_GAIN = 0.3


class State(TypedDict):
    task: str
    draft: str
    critique: Critique
    rounds: int
    scores: Annotated[list, operator.add]


def generate(state: State) -> dict:
    draft = llm.invoke(
        f"Write an engaging 4-sentence blog introduction about: {state['task']}"
    ).content.strip()
    return {"draft": draft, "rounds": 0}


def critic(state: State) -> dict:
    c = critic_llm.invoke(
        "You are a sharp writing editor. Score the intro 0-10 on clarity, hook, and "
        f"flow. Pass only if 8+. List specific fixes.\nTopic: {state['task']}\n\n"
        f"Intro:\n{state['draft']}"
    )
    print(f"  round {state['rounds']}: score={c.score} passed={c.passed}")
    return {"critique": c, "scores": [c.score]}


def refine(state: State) -> dict:
    issues = "\n".join(f"- {i}" for i in state["critique"].issues)
    draft = llm.invoke(
        f"Topic: {state['task']}\n\nIntro:\n{state['draft']}\n\n"
        f"Fix each issue and rewrite:\n{issues}"
    ).content.strip()
    return {"draft": draft, "rounds": state["rounds"] + 1}


def should_continue(state: State) -> str:
    c, rounds, scores = state["critique"], state["rounds"], state["scores"]
    if c.passed:
        print("  -> passed."); return "stop"
    if rounds >= MAX_ROUNDS:
        print("  -> round cap."); return "stop"
    if len(scores) >= 2 and (scores[-1] - scores[-2]) < MIN_GAIN:
        print("  -> no improvement."); return "stop"
    return "refine"


builder = StateGraph(State)
builder.add_node("generate", generate)
builder.add_node("critic", critic)
builder.add_node("refine", refine)
builder.add_edge(START, "generate")
builder.add_edge("generate", "critic")
builder.add_conditional_edges("critic", should_continue, {"refine": "refine", "stop": END})
builder.add_edge("refine", "critic")
graph = builder.compile()


if __name__ == "__main__":
    task = "why reflection makes AI agents produce better work"
    print(f"TASK: {task}\n")
    result = graph.invoke({"task": task, "scores": []})
    print(f"\nscore history: {result['scores']}")
    print(f"\n=== FINAL INTRO ===\n{result['draft']}")
