def merge(nums1: list[int], m: int, nums2: list[int], n: int) -> None:
    right1 = m
    right2 = n
    tochka = m + n - 1
    while right2 > 0:
        if right1 > 0 and nums1[right1 - 1] >= nums2[right2 - 1]:
            nums1[tochka] = nums1[right1 - 1]
            right1 -= 1
        else:
            nums1[tochka] = nums2[right2 - 1]
            right2 -= 1
        tochka -= 1
