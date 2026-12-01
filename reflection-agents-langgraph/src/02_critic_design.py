"""
Example 2 — Designing the critic.

The critic is the heart of reflection. A vague critic ("make it better") is useless.
A good critic returns a STRUCTURED verdict — a score, a pass/fail, and specific issues
— so the loop can decide whether to stop and the refiner knows exactly what to fix.

Run:
    python src/02_critic_design.py
"""
from llm import get_llm
from schemas import Critique

# with_structured_output forces a clean Critique object every time.
critic_llm = get_llm(temperature=0).with_structured_output(Critique)


def critique(task: str, draft: str) -> Critique:
    return critic_llm.invoke(
        "You are a strict, fair editor. Judge the draft against the task.\n"
        "Score it 0-10. Pass it only if it's genuinely good (8+). "
        "List specific, actionable issues.\n\n"
        f"Task: {task}\n\nDraft:\n{draft}"
    )


if __name__ == "__main__":
    task = "write a one-line tagline for a note-taking app"
    weak = "An app for your notes and stuff."
    strong = "Capture every thought. Find it in seconds."

    for label, draft in [("WEAK draft", weak), ("STRONG draft", strong)]:
        c = critique(task, draft)
        print(f"\n{label}: {draft!r}")
        print(f"  score={c.score}  passed={c.passed}")
        for issue in c.issues:
            print(f"  - {issue}")
