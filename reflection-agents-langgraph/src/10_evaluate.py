"""
Example 10 — Evaluating a reflection agent (runs offline, no API key).

The question reflection has to answer is simple: did it actually make things better,
and was it worth the extra cost? So measure two things across a test set:
  1. LIFT     — average score AFTER reflection minus BEFORE (the whole point).
  2. COST     — extra model calls per task (reflection isn't free).

This harness uses recorded before/after scores; swap in your real agent + LLM judge to
grade live output.

Run:
    python src/10_evaluate.py
"""

# (task, score_before_reflection, score_after_reflection, rounds_used)
RUNS = [
    ("vector db explainer", 6.0, 8.4, 2),
    ("api for beginners",   5.5, 8.1, 3),
    ("password manager pitch", 6.8, 8.6, 2),
    ("already-good draft",  8.2, 8.3, 1),   # little to gain — reflection barely helps
]

CALLS_PER_ROUND = 2   # roughly: one critic call + one refine call per round


def evaluate() -> None:
    lifts, total_extra_calls = [], 0
    print(f"{'task':28} before  after   lift   rounds")
    for task, before, after, rounds in RUNS:
        lift = round(after - before, 2)
        lifts.append(lift)
        total_extra_calls += rounds * CALLS_PER_ROUND
        print(f"{task:28} {before:5.1f}  {after:5.1f}  {lift:+5.2f}   {rounds}")

    avg_lift = sum(lifts) / len(lifts)
    print(f"\naverage quality lift: {avg_lift:+.2f} points")
    print(f"extra model calls spent: {total_extra_calls} across {len(RUNS)} tasks")
    print("\nWatch both: lift proves reflection helped; cost tells you if it was worth it.")
    print("Note the 'already-good draft' — reflection adds little when the draft starts strong.")


if __name__ == "__main__":
    evaluate()
