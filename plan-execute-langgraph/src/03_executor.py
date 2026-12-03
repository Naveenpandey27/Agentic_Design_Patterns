"""
Example 3 — Building the executor.

The executor takes ONE step at a time and carries it out. It's a small focused agent
with tools. Crucially, it sees the goal and what's been done so far, so each step builds
on the last. Here the executor has a (fake) search tool it can call.

Run:
    python src/03_executor.py
"""
from langchain.agents import create_agent
from langchain_core.tools import tool

from llm import MODEL


@tool
def web_search(query: str) -> str:
    """Look something up on the web (demo: returns canned facts)."""
    facts = {
        "graphql": "GraphQL lets clients request exactly the fields they need in one call.",
        "rest": "REST uses fixed endpoints; clients often over- or under-fetch data.",
        "mobile": "Mobile apps care about payload size and round-trips on slow networks.",
    }
    for k, v in facts.items():
        if k in query.lower():
            return v
    return "No specific data found; use general knowledge."


# The executor is a focused ReAct agent with its own tool.
executor = create_agent(
    model=MODEL,
    tools=[web_search],
    system_prompt="You execute one step of a plan. Use web_search when facts help. "
                  "Report the result concisely.",
)


def execute_step(goal: str, step: str, done_so_far: list[str]) -> str:
    context = "\n".join(f"- {d}" for d in done_so_far) or "(nothing yet)"
    msg = f"Goal: {goal}\n\nDone so far:\n{context}\n\nNow carry out this step:\n{step}"
    result = executor.invoke({"messages": [{"role": "user", "content": msg}]})
    return result["messages"][-1].content.strip()


if __name__ == "__main__":
    goal = "Recommend REST or GraphQL for a mobile backend"
    steps = ["Research how GraphQL handles data fetching",
             "Research REST's fetching trade-offs for mobile"]
    done = []
    for step in steps:
        print(f"\n[step] {step}")
        r = execute_step(goal, step, done)
        print(f"  -> {r}")
        done.append(f"{step}: {r}")
