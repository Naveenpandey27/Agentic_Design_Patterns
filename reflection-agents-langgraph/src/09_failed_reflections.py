"""
Example 9 — Failed reflections and infinite loops (runs offline, no API key).

Reflection can go wrong in two ways this example guards against:
  1. INFINITE LOOP — the critic never passes the draft. Fix: a hard round cap.
  2. OSCILLATION / NO PROGRESS — the score bounces or flatlines without improving.
     Fix: detect stagnation and stop, keeping the BEST draft seen (not just the last).

Run:
    python src/09_failed_reflections.py
"""

MAX_ROUNDS = 6
MIN_GAIN = 0.3


def reflect(score_trajectory: list, label: str) -> None:
    """Simulate a loop over a given score trajectory with full safety checks."""
    print(f"\n{label}")
    best_score, best_round = -1.0, -1
    prev = None
    for r, score in enumerate(score_trajectory):
        # track the best draft seen, so a late bad round can't lose our good work
        if score > best_score:
            best_score, best_round = score, r

        reason = None
        if score >= 8.0:
            reason = "passed quality bar"
        elif r >= MAX_ROUNDS - 1:
            reason = "hit round cap (never passed — avoided infinite loop)"
        elif prev is not None and (score - prev) < MIN_GAIN:
            reason = "stagnated (no real improvement)"

        print(f"  round {r}: score {score}"
              + (f"  -> STOP: {reason}" if reason else ""))
        if reason:
            break
        prev = score

    print(f"  best draft was round {best_round} (score {best_score}) — return THAT, not the last.")


if __name__ == "__main__":
    # never passes -> saved by the round cap
    reflect([5.0, 5.4, 5.6, 5.9, 6.1, 6.2, 6.3], "Case 1 — critic never satisfied:")
    # improves then gets worse -> keep the best, not the last
    reflect([6.0, 8.2, 7.1], "Case 2 — a later round makes it worse:")
    # flatlines early -> stagnation stop
    reflect([6.0, 6.1, 6.1], "Case 3 — stalls with no progress:")
