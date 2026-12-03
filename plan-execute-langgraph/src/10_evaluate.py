"""
Example 10 — Evaluating a plan-and-execute agent (runs offline, no API key).

Two phases, two things to measure:
  1. PLAN QUALITY   — was the plan sensible? (right steps, right order, no gaps)
  2. EXECUTION      — did the steps actually succeed, and how many did it take?

A great plan executed badly fails; a bad plan executed perfectly also fails. You need
both. This harness scores recorded runs; swap in an LLM judge to grade real plans.

Run:
    python src/10_evaluate.py
"""

# (goal, plan_quality_0to10, steps_planned, steps_succeeded, replans)
RUNS = [
    ("compare REST vs GraphQL", 9.0, 4, 4, 0),
    ("research EV adoption",     8.0, 5, 4, 1),   # one step failed, one replan
    ("pick a database",         6.0, 6, 5, 2),   # weaker plan, needed 2 replans
]


def evaluate() -> None:
    print(f"{'goal':28} plan  steps  success  replans")
    plan_scores, success_rates = [], []
    for goal, pq, planned, ok, replans in RUNS:
        rate = ok / planned
        plan_scores.append(pq)
        success_rates.append(rate)
        print(f"{goal:28} {pq:4.1f}  {planned:5}  {rate:6.0%}   {replans}")

    avg_plan = sum(plan_scores) / len(plan_scores)
    avg_success = sum(success_rates) / len(success_rates)
    print(f"\navg plan quality:   {avg_plan:.1f} / 10")
    print(f"avg execution rate: {avg_success:.0%} of steps succeeded")
    print("\nWatch both: a high plan score with low execution = good plan, weak doing.")
    print("Lots of replans = the planner is guessing; invest in the planner prompt.")


if __name__ == "__main__":
    evaluate()
