import numpy as np


def contains_duplicate_two_cycle(nums: list[int]) -> bool:
    # Время - О(n^2) Память - O(1)
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] == nums[j]:
                return True
    return False


def contains_duplicate_sorted(nums: list[int]) -> bool:
    # Время - O(n*log(n)) Память - O(n)
    a = sorted(nums)
    for i in range(len(a) - 1):
        if a[i] == a[i + 1]:
            return True
    return False


def contains_duplicate_set(nums: list[int]) -> bool:
    # Время - O(n) Память - O(n)
    a = set()
    for x in nums:
        if x in a:
            return True
        a.add(x)
    return False


def contains_duplicate_np(nums: list[int]) -> bool:
    # Время - O(n) Память - O(n)
    data = np.asarray(nums)
    return np.size(np.unique_values(data)) != np.size(data)
