import random
from collections import Counter


# @@ subarray-sum
def subarray_sum(a, k):
    seen, total, count = Counter({0: 1}), 0, 0  # the empty prefix
    for x in a:
        total += x
        count += seen[total - k]
        seen[total] += 1
    return count


# @@ product-except-self
def product_except_self(a):
    out, left = [], 1
    for x in a:
        out.append(left)                        # product of everything before x
        left *= x
    right = 1
    for i in reversed(range(len(a))):
        out[i] *= right                         # times everything after it
        right *= a[i]
    return out


# @@ balanced-array
def longest_balanced(bits):
    first, total, best = {0: -1}, 0, 0          # sum -> first index with it
    for i, bit in enumerate(bits):
        total += 1 if bit else -1
        if total in first:
            best = max(best, i - first[total])
        else:
            first[total] = i                    # only the first one: longest range
    return best


# @@ car-pooling
def car_pooling(trips, capacity):
    change = Counter()
    for people, start, end in trips:
        change[start] += people
        change[end] -= people                   # they leave before others get in
    on_board = 0
    for place in sorted(change):
        on_board += change[place]
        if on_board > capacity:
            return False
    return True
# @@ end


if __name__ == "__main__":
    assert subarray_sum([1, 1, 1], 2) == 2 and subarray_sum([1, -1, 0], 0) == 3
    assert product_except_self([1, 2, 3, 4]) == [24, 12, 8, 6] and product_except_self([0, 4, 0]) == [0, 0, 0]
    assert longest_balanced([0, 1, 0]) == 2 and longest_balanced([1, 1]) == 0
    assert not car_pooling([[2, 1, 5], [3, 3, 7]], 4) and car_pooling([[2, 1, 5], [3, 5, 7]], 3)
    random.seed(1)
    for _ in range(300):
        a = [random.randint(-2, 2) for _ in range(random.randint(1, 8))]
        ranges = [a[i:j] for i in range(len(a)) for j in range(i + 1, len(a) + 1)]
        assert subarray_sum(a, 1) == sum(sum(r) == 1 for r in ranges)
        bits = [x > 0 for x in a]
        parts = [bits[i:j] for i in range(len(a)) for j in range(i + 1, len(a) + 1)]
        assert longest_balanced(bits) == max((len(p) for p in parts if 2 * sum(p) == len(p)), default=0)
