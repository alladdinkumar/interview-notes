import random


# @@ two-sum-sorted
def two_sum_sorted(a, target):
    left, right = 0, len(a) - 1
    while left < right:
        total = a[left] + a[right]
        if total == target:
            return [left + 1, right + 1]        # the question counts from 1
        if total < target:
            left += 1
        else:
            right -= 1
    return []


# @@ three-sum
def three_sum(nums):
    a, out = sorted(nums), []
    for i, first in enumerate(a):
        if first > 0:
            break                               # three positive numbers never give 0
        if i and first == a[i - 1]:
            continue                            # this first number was already done
        left, right = i + 1, len(a) - 1
        while left < right:
            total = first + a[left] + a[right]
            if total < 0:
                left += 1
            elif total > 0:
                right -= 1
            else:
                out.append([first, a[left], a[right]])
                left += 1
                while left < right and a[left] == a[left - 1]:
                    left += 1
    return out


# @@ most-water
def most_water(h):
    left, right, best = 0, len(h) - 1, 0
    while left < right:
        best = max(best, (right - left) * min(h[left], h[right]))
        if h[left] < h[right]:
            left += 1                           # only the shorter wall can improve
        else:
            right -= 1
    return best


# @@ remove-duplicates
def remove_duplicates(a):
    write = 0
    for x in a:
        if write == 0 or x != a[write - 1]:
            a[write] = x
            write += 1
    return write                                # a[:write] is the result


# @@ trap-water
def trap(h):
    left, right = 0, len(h) - 1
    max_left = max_right = water = 0
    while left < right:
        if h[left] < h[right]:                  # the right side is high enough
            max_left = max(max_left, h[left])
            water += max_left - h[left]
            left += 1
        else:
            max_right = max(max_right, h[right])
            water += max_right - h[right]
            right -= 1
    return water
# @@ end


if __name__ == "__main__":
    assert two_sum_sorted([2, 7, 11, 15], 9) == [1, 2] and two_sum_sorted([1, 2], 9) == []
    assert three_sum([-1, 0, 1, 2, -1, -4]) == [[-1, -1, 2], [-1, 0, 1]] and three_sum([0] * 4) == [[0, 0, 0]]
    assert most_water([1, 8, 6, 2, 5, 4, 8, 3, 7]) == 49 and most_water([5]) == 0
    a = [0, 0, 1, 1, 1, 2, 2, 3]
    assert a[:remove_duplicates(a)] == [0, 1, 2, 3] and remove_duplicates([]) == 0
    assert trap([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]) == 6 and trap([]) == 0
    random.seed(1)
    for _ in range(300):                        # compare with the simple, slow versions
        h = [random.randint(0, 6) for _ in range(random.randint(1, 9))]
        assert trap(h) == sum(min(max(h[:i + 1]), max(h[i:])) - h[i] for i in range(len(h)))
        assert most_water(h) == max((j - i) * min(h[i], h[j]) for i in range(len(h)) for j in range(i, len(h)))
        z = [x - 3 for x in h]
        slow = {tuple(sorted((z[i], z[j], z[k]))) for i in range(len(z)) for j in range(i) for k in range(j) if z[i] + z[j] + z[k] == 0}
        assert sorted(map(tuple, three_sum(z))) == sorted(slow)
