import random

import pytest

from lc217 import (
    contains_duplicate_np,
    contains_duplicate_set,
    contains_duplicate_sorted,
    contains_duplicate_two_cycle,
)

SOLUTIONS = [
    contains_duplicate_np,
    contains_duplicate_set,
    contains_duplicate_sorted,
    contains_duplicate_two_cycle,
]


@pytest.mark.parametrize("solution", SOLUTIONS, ids=lambda f: f.__name__)
@pytest.mark.parametrize(
    "nums, expected",
    [
        pytest.param([1, 2, 3, 1], True, id="example_true"),
        pytest.param([1, 2, 3, 4], False, id="example_false"),
        pytest.param([], False, id="empty"),
        pytest.param([1], False, id="single"),
        pytest.param([7, 7], True, id="two_equal"),
        pytest.param([7, 8], False, id="two_different"),
        pytest.param([1, 2, 3, 5, 5], True, id="dup_adjacent_at_end"),
        pytest.param([1, 2, 3, 4, 1], True, id="dup_first_and_last"),
        pytest.param([1, 1, 2, 3, 4], True, id="dup_at_start"),
        pytest.param([5, 5, 5, 5], True, id="all_equal"),
        pytest.param([-1, 0, -1], True, id="negative_dup"),
        pytest.param([-3, -2, -1, 0], False, id="negative_no_dup"),
    ],
)
def test_contains_duplicate(solution, nums, expected):
    original = list(nums)
    result = solution(original)
    assert result == expected
    assert type(result) is bool, f"{solution.__name__} вернул {type(result)}"
    assert original == nums


@pytest.mark.parametrize("seed", range(500))
def test_stress(seed):
    rng = random.Random(seed)

    n = rng.randint(0, 30)
    m = max(1, round(0.72 * n * n))
    nums = [rng.randint(-m, m) for _ in range(n)]

    expected = contains_duplicate_two_cycle(list(nums))

    for solution in SOLUTIONS:
        result = solution(list(nums))
        assert result == expected, (
            f"{solution.__name__}: вход={nums}, "
            f"получено {result}, ожидалось {expected}, seed={seed}"
        )