class Solution:
    def moveZeroes(self, nums: list[int]) -> None:
        # a1 = 0
        # a2 = 0
        # d = len(nums)
        # while a1 < d:
        #     if nums[a1] != 0:
        #         nums[a2] = nums[a1]
        #         a2 += 1
        #     a1 += 1
        # k = d - a2
        # for i in range(1, k+1):
        #     nums[-i] = 0
        left = 0
        for right in range(len(nums)):
            if nums[right] != 0:
                nums[right], nums[left] = nums[left], nums[right]
                left += 1
