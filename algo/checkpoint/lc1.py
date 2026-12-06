def twoSum(nums: list[int], target: int) -> list[int]:
    num = {}
    for i, x in enumerate(nums):
        y = target - x
        if y in num:
            return [num[y], i]
        num[x] = i
    return []
