from itertools import product


# @@ binary-search
def lower_bound(a, target):
    left, right = 0, len(a)
    while left < right:
        mid = (left + right) // 2               # no overflow in Python
        if a[mid] >= target:
            right = mid                         # mid may be the answer
        else:
            left = mid + 1
    return left


def search(a, target):
    i = lower_bound(a, target)
    return i if i < len(a) and a[i] == target else -1


# @@ first-last
def search_range(a, target):
    first = lower_bound(a, target)
    if first == len(a) or a[first] != target:
        return [-1, -1]
    return [first, lower_bound(a, target + 1) - 1]    # whole numbers: next larger value


# @@ rotated
def search_rotated(a, target):
    left, right = 0, len(a) - 1
    while left <= right:
        mid = (left + right) // 2
        if a[mid] == target:
            return mid
        if a[left] <= a[mid]:                   # the left half is sorted
            if a[left] <= target < a[mid]:
                right = mid - 1
            else:
                left = mid + 1
        elif a[mid] < target <= a[right]:       # the right half is sorted
            left = mid + 1
        else:
            right = mid - 1
    return -1


# @@ min-speed
def min_speed(piles, hours):
    def enough(speed):
        return sum((p + speed - 1) // speed for p in piles) <= hours    # rounded up

    left, right = 1, max(piles)
    while left < right:
        mid = (left + right) // 2
        if enough(mid):
            right = mid
        else:
            left = mid + 1
    return left
# @@ end


if __name__ == "__main__":
    for n in range(7):                          # every sorted array up to length 6 with values 0 to 3
        for a in product(range(4), repeat=n):
            if list(a) != sorted(a):
                continue
            for t in range(-1, 5):
                hits = [i for i, x in enumerate(a) if x == t]
                assert (search(a, t) in hits) if hits else search(a, t) == -1
                assert search_range(a, t) == ([hits[0], hits[-1]] if hits else [-1, -1])
    base = [0, 1, 2, 4, 5, 6, 7]
    for cut in range(len(base)):
        a = base[cut:] + base[:cut]
        for t in range(-1, 9):
            assert search_rotated(a, t) == (a.index(t) if t in a else -1)
    assert [min_speed([3, 6, 7, 11], 8), min_speed([30, 11, 23, 4, 20], 5), min_speed([30, 11, 23, 4, 20], 6)] == [4, 30, 23]
