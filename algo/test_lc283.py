import pytest
from lc283 import Solution


@pytest.mark.parametrize(
    "nums, expected",
    [
        pytest.param([0, 1, 0, 3, 12], [1, 3, 12, 0, 0], id="example"),
        pytest.param([0, 0, 1, 3, 12], [1, 3, 12, 0, 0], id="zeros_first"),
        pytest.param([1, 3, 12, 0, 0], [1, 3, 12, 0, 0], id="zeros_last"),
        pytest.param([1, 2, 3], [1, 2, 3], id="no_zeros"),
        pytest.param([0, 0, 0], [0, 0, 0], id="all_zeros"),
        pytest.param([0], [0], id="single_zero"),
        pytest.param([5], [5], id="single_nonzero"),
        pytest.param([], [], id="empty"),
        pytest.param([-1, 0, -2, 0], [-1, -2, 0, 0], id="negatives"),
    ],
)
def test_move_zeroes(nums, expected):
    Solution().moveZeroes(nums)
    assert nums == expected
