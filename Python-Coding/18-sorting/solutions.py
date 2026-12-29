import random


# @@ merge-sort
def merge_sort(a, key=lambda x: x):
    if len(a) < 2:
        return a[:]
    middle = len(a) // 2
    left, right = merge_sort(a[:middle], key), merge_sort(a[middle:], key)
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(right[j]) < key(left[i]):
            out.append(right[j])
            j += 1
        else:                                   # equal: the left one first, so it is stable
            out.append(left[i])
            i += 1
    return out + left[i:] + right[j:]


# @@ quick-sort
def quick_sort(a, low=0, high=None):
    high = len(a) - 1 if high is None else high
    while low < high:
        pivot = a[random.randint(low, high)]
        i, left, right = low, low, high         # [low, left) smaller, (right, high] larger
        while i <= right:
            if a[i] < pivot:
                a[i], a[left] = a[left], a[i]
                i, left = i + 1, left + 1
            elif a[i] > pivot:
                a[i], a[right] = a[right], a[i]
                right -= 1
            else:
                i += 1
        if left - low < high - right:           # recursion on the small side only
            quick_sort(a, low, left - 1)
            low = right + 1
        else:
            quick_sort(a, right + 1, high)
            high = left - 1


# @@ quick-select
def kth_smallest(a, k):
    pivot = random.choice(a)
    smaller = [x for x in a if x < pivot]
    equal = sum(x == pivot for x in a)
    if k <= len(smaller):
        return kth_smallest(smaller, k)
    if k <= len(smaller) + equal:
        return pivot
    return kth_smallest([x for x in a if x > pivot], k - len(smaller) - equal)


# @@ sort-colors
def sort_colors(a):
    i, zeros, twos = 0, 0, len(a) - 1
    while i <= twos:
        if a[i] == 0:
            a[i], a[zeros] = a[zeros], a[i]
            i, zeros = i + 1, zeros + 1
        elif a[i] == 2:
            a[i], a[twos] = a[twos], a[i]       # i stays: the new value is not checked yet
            twos -= 1
        else:
            i += 1
# @@ end


if __name__ == "__main__":
    random.seed(1)
    samples = [[random.randint(-9, 9) for _ in range(random.randint(0, 20))] for _ in range(200)]
    for a in samples + [list(range(3000)), list(range(3000, 0, -1)), [7] * 3000]:
        want = sorted(a)
        assert merge_sort(a) == want
        if a:
            k = random.randint(1, len(a))
            assert kth_smallest(a, k) == want[k - 1]
        b = a[:]
        quick_sort(b)
        assert b == want
        c = [x % 3 for x in a]
        d = sorted(c)
        sort_colors(c)
        assert c == d
    pairs = [(random.randint(0, 3), n) for n in range(50)]
    assert merge_sort(pairs, key=lambda p: p[0]) == sorted(pairs, key=lambda p: p[0])      # stable
