"""
Example 7 — Stopping conditions and iteration limits (runs offline, no API key).

A reflection loop MUST know when to stop — otherwise it runs forever (and costs
forever). There are three good reasons to stop, and a robust agent checks all of them:
  1. the critic passed the draft (quality bar met)
  2. the max round limit is hit (safety cap)
  3. the score stopped improving (diminishing returns)

Run:
    python src/07_stopping_conditions.py
"""

PASS_BAR = 8.0
MAX_ROUNDS = 5
MIN_GAIN = 0.3   # if a round improves the score by less than this, stop


def should_stop(score: float, rounds: int, history: list) -> tuple[bool, str]:
    """Return (stop?, reason). Checks all three stopping conditions."""
    if score >= PASS_BAR:
        return True, f"quality bar met (score {score} >= {PASS_BAR})"
    if rounds >= MAX_ROUNDS:
        return True, f"round limit reached ({rounds})"
    if len(history) >= 2 and (history[-1] - history[-2]) < MIN_GAIN:
        return True, f"diminishing returns (last gain {history[-1] - history[-2]:.2f} < {MIN_GAIN})"
    return False, "keep refining"


if __name__ == "__main__":
    # Simulated score trajectories showing each stop reason.
    print("\nCase 1 — reaches the quality bar:")
    for r, s in enumerate([6.0, 7.2, 8.1]):
        stop, why = should_stop(s, r, [6.0, 7.2, 8.1][: r + 1])
        print(f"  round {r}: score {s} -> {why}")
        if stop:
            break

    print("\nCase 2 — stalls (diminishing returns):")
    hist = [5.0, 6.8, 7.0, 7.1]
    for r, s in enumerate(hist):
        stop, why = should_stop(s, r, hist[: r + 1])
        print(f"  round {r}: score {s} -> {why}")
        if stop:
            break

    print("\nAlways check all three: quality, a hard round cap, and no-improvement.")
