from __future__ import annotations


def score_to_percentage(top_score: float, total_score: float) -> int:
    if total_score <= 0:
        return 0
    pct = int(round((top_score / total_score) * 100))
    return max(0, min(100, pct))
