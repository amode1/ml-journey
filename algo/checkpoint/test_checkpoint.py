import random

import pytest
from lc1 import twoSum
from lc88 import merge
from lc977 import sortedSquares


@pytest.mark.parametrize(
    "nums, target, expected",
    [
        pytest.param([2, 7, 11, 15], 9, [0, 1], id="example1"),
        pytest.param([3, 2, 4], 6, [1, 2], id="example2"),
        pytest.param([3, 3], 6, [0, 1], id="duplicates"),
        pytest.param([-3, 4, 3, 90], 0, [0, 2], id="negatives"),
        pytest.param([0, 4, 3, 0], 0, [0, 3], id="zeros"),
        pytest.param([1, 5, 9, 2], 11, [2, 3], id="pair_at_end"),
        pytest.param([1, 2, 3], 100, [], id="no_solution"),
        pytest.param([], 5, [], id="empty"),
        pytest.param([5], 10, [], id="single_element_not_used_twice"),
    ],
)
def test_twoSum(nums, target, expected):
    assert twoSum(nums, target) == expected


@pytest.mark.parametrize(
    "nums1, m, nums2, n, expected",
    [
        pytest.param(
            [1, 2, 3, 0, 0, 0], 3, [2, 5, 6], 3, [1, 2, 2, 3, 5, 6], id="example1"
        ),
        pytest.param([1], 1, [], 0, [1], id="nums2_empty"),
        pytest.param([0], 0, [1], 1, [1], id="nums1_empty"),
        pytest.param(
            [4, 5, 6, 0, 0, 0],
            3,
            [1, 2, 3],
            3,
            [1, 2, 3, 4, 5, 6],
            id="nums2_all_smaller",
        ),
        pytest.param(
            [1, 2, 3, 0, 0, 0],
            3,
            [4, 5, 6],
            3,
            [1, 2, 3, 4, 5, 6],
            id="nums2_all_larger",
        ),
        pytest.param([2, 2, 0, 0], 2, [2, 2], 2, [2, 2, 2, 2], id="all_equal"),
        pytest.param([-5, -1, 0, 0], 2, [-3, 2], 2, [-5, -3, -1, 2], id="negatives"),
        pytest.param([1, 0, 0, 0], 1, [0, 1, 2], 3, [0, 1, 1, 2], id="interleaved"),
    ],
)
def test_merge(nums1, m, nums2, n, expected):
    result = merge(nums1, m, nums2, n)
    assert result is None
    assert nums1 == expected


@pytest.mark.parametrize(
    "nums, expected",
    [
        pytest.param([-4, -1, 0, 3, 10], [0, 1, 9, 16, 100], id="example1"),
        pytest.param([-7, -3, 2, 3, 11], [4, 9, 9, 49, 121], id="example2"),
        pytest.param([-3, -2, -1], [1, 4, 9], id="all_negative"),
        pytest.param([1, 2, 3], [1, 4, 9], id="all_positive"),
        pytest.param([-2, 2], [4, 4], id="equal_abs"),
        pytest.param([0, 0, 0], [0, 0, 0], id="all_zeros"),
        pytest.param([-5], [25], id="single"),
        pytest.param([], [], id="empty"),
    ],
)
def test_sortedSquares(nums, expected):
    assert sortedSquares(nums) == expected


def test_sortedSquares_random():
    rng = random.Random(42)
    for _ in range(200):
        nums = sorted(rng.randint(-100, 100) for _ in range(rng.randint(0, 30)))
        assert sortedSquares(nums) == sorted(x * x for x in nums)
