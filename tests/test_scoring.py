from internet_why.analysis.scoring import score_to_percentage


def test_score_to_percentage_basic() -> None:
    assert score_to_percentage(6, 10) == 60


def test_score_to_percentage_bounds() -> None:
    assert score_to_percentage(0, 0) == 0
    assert score_to_percentage(999, 1) == 100
