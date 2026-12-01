class Solution:
    def removeDuplicates(self, nums: list[int]) -> int:
        """nums[:] = sorted(list(set(nums)))
        return len(nums)"""
        a1 = 1
        k = 0
        while a1 < len(nums):
            if nums[k] != nums[a1]:
                k += 1
                nums[k] = nums[a1]
            a1 += 1
        return k + 1
