"""
Example 5 — Iterative refinement: feeding issues back in.

The refiner shouldn't just "try again" — it should fix the EXACT problems the critic
named. The quality of reflection comes from this tight feedback loop: critic lists
specific issues, refiner addresses each one. This script prints each round so you can
watch the draft improve against the feedback.

Run:
    python src/05_iterative_refinement.py
"""
from llm import get_llm
from schemas import Critique

llm = get_llm()
critic_llm = get_llm(temperature=0).with_structured_output(Critique)

MAX_ROUNDS = 3


def run(task: str) -> str:
    draft = llm.invoke(f"Write a 3-sentence product pitch: {task}").content.strip()
    print(f"[draft v0]\n{draft}\n")

    for r in range(1, MAX_ROUNDS + 1):
        c: Critique = critic_llm.invoke(
            f"Strict editor. Score 0-10, pass only if 8+, list specific issues.\n"
            f"Task: {task}\n\nDraft:\n{draft}"
        )
        print(f"[critic round {r}] score={c.score} passed={c.passed}")
        for i in c.issues:
            print(f"   - {i}")

        if c.passed:
            print("   -> passed, stopping.\n")
            break

        # Feed the SPECIFIC issues back into the rewrite.
        issues = "\n".join(f"- {i}" for i in c.issues)
        draft = llm.invoke(
            f"Task: {task}\n\nDraft:\n{draft}\n\nFix each issue:\n{issues}\n\nRewrite."
        ).content.strip()
        print(f"\n[draft v{r}]\n{draft}\n")

    return draft


if __name__ == "__main__":
    final = run("a password manager for families")
    print(f"=== FINAL ===\n{final}")
