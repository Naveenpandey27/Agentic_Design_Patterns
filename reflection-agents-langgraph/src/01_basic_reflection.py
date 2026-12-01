"""
Example 1 — A basic reflection loop in plain Python.

The whole idea in one place: a GENERATOR writes a draft, a CRITIC points out what's
wrong, and a REFINER rewrites it using that feedback. Repeat until it's good enough.
No framework — just a loop you can read top to bottom.

Run:
    python src/01_basic_reflection.py
"""
from llm import get_llm

llm = get_llm()


def generate(task: str) -> str:
    """Write the first draft."""
    return llm.invoke(f"Write a short, clear paragraph: {task}").content.strip()


def critique(task: str, draft: str) -> str:
    """Point out what could be better."""
    return llm.invoke(
        f"You are a tough editor. The task was: {task}\n\n"
        f"Draft:\n{draft}\n\n"
        "List 2-3 specific things to improve. If it's already great, reply exactly: GOOD."
    ).content.strip()


def refine(task: str, draft: str, feedback: str) -> str:
    """Rewrite the draft using the feedback."""
    return llm.invoke(
        f"Task: {task}\n\nCurrent draft:\n{draft}\n\n"
        f"Editor feedback:\n{feedback}\n\nRewrite the draft, fixing every point."
    ).content.strip()


def run(task: str, max_rounds: int = 3) -> str:
    draft = generate(task)
    for i in range(1, max_rounds + 1):
        feedback = critique(task, draft)
        print(f"\n--- round {i} feedback ---\n{feedback}")
        if feedback.upper().startswith("GOOD"):
            print("  critic is happy — stopping.")
            break
        draft = refine(task, draft, feedback)   # improve and loop
    return draft


if __name__ == "__main__":
    task = "explain what a vector database is, for a beginner"
    print(f"TASK: {task}")
    final = run(task)
    print(f"\n=== FINAL DRAFT ===\n{final}")
