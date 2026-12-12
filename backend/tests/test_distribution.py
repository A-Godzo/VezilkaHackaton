import pytest
from app.services.distribution import calculate_distribution

P = {"single_choice": 0.6, "multiple_choice": 0.3, "true_false": 0.1}


@pytest.mark.parametrize("n", range(3, 21))
def test_sums_and_representation(n):
    d = calculate_distribution(n, P)
    assert sum(d.values()) == n
    assert all(v >= 1 for v in d.values())


def test_skewed_proportions_still_cover_all_types():
    d = calculate_distribution(3, {"single_choice": 1, "multiple_choice": 0, "true_false": 0})
    assert d == {"single_choice": 1, "multiple_choice": 1, "true_false": 1}


def test_too_few():
    with pytest.raises(ValueError):
        calculate_distribution(2, P)
