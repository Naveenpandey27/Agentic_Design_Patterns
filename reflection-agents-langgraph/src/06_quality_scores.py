"""
Example 6 — Quality scores and evaluation criteria (runs offline, no API key).

"Is it good?" is too vague for a critic. Break quality into CRITERIA — each scored
separately — and combine them into one number the loop can act on. This offline demo
scores a draft on three criteria and shows how the weighted total drives the stop/go
decision. Swap the fake scorer for an LLM critic to grade real drafts.

Run:
    python src/06_quality_scores.py
"""
from dataclasses import dataclass

# Each criterion has a weight; the weighted average is the overall score.
CRITERIA = {
    "clarity": 0.4,       # is it easy to understand?
    "accuracy": 0.4,      # is it correct?
    "engagement": 0.2,    # is it interesting to read?
}
PASS_BAR = 8.0


@dataclass
class Scores:
    clarity: float
    accuracy: float
    engagement: float

    def overall(self) -> float:
        return round(sum(getattr(self, k) * w for k, w in CRITERIA.items()), 2)


def decide(scores: Scores) -> str:
    total = scores.overall()
    verdict = "PASS" if total >= PASS_BAR else "REFINE"
    print(f"  clarity={scores.clarity} accuracy={scores.accuracy} "
          f"engagement={scores.engagement}")
    print(f"  weighted overall = {total}  -> {verdict}")
    return verdict


if __name__ == "__main__":
    print("\nScoring drafts on weighted criteria:\n")
    print("Draft A (weak clarity):")
    decide(Scores(clarity=5, accuracy=9, engagement=7))
    print("\nDraft B (strong all round):")
    decide(Scores(clarity=9, accuracy=9, engagement=8))
    print("\nBreaking 'quality' into weighted criteria gives the loop a clear signal.")
