def sortedSquares(nums: list[int]) -> list[int]:
    l = len(nums)
    result = [0] * l
    left = 0
    right = l - 1
    for i in range(l - 1, -1, -1):
        if abs(nums[left]) >= abs(nums[right]):
            result[i] = nums[left] ** 2
            left += 1
        else:
            result[i] = nums[right] ** 2
            right -= 1
    return result
