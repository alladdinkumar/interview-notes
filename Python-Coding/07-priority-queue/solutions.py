import heapq
import random
from collections import Counter


# @@ heap
class MinHeap:
    def __init__(self):
        self.a = []

    def push(self, x):
        a, i = self.a, len(self.a)
        a.append(x)
        while i and a[(i - 1) // 2] > x:        # sift up: pull larger parents down
            a[i] = a[(i - 1) // 2]
            i = (i - 1) // 2
        a[i] = x

    def pop(self):
        a = self.a
        top, x = a[0], a.pop()                  # x, the last item, needs a new place
        if a:
            i = 0
            while (child := 2 * i + 1) < len(a):
                if child + 1 < len(a) and a[child + 1] < a[child]:
                    child += 1                  # the smaller child
                if a[child] >= x:
                    break
                a[i] = a[child]
                i = child
            a[i] = x
        return top


# @@ kth-largest
def kth_largest(nums, k):
    heap = nums[:k]
    heapq.heapify(heap)
    for x in nums[k:]:
        if x > heap[0]:
            heapq.heapreplace(heap, x)          # the weakest of the best k goes
    return heap[0]


# @@ top-k-frequent
def top_k_frequent(nums, k):
    count = Counter(nums)
    return heapq.nlargest(k, count, key=count.get)


# @@ merge-k
class ListNode:
    def __init__(self, val, next=None):
        self.val, self.next = val, next


def merge_k_lists(lists):
    heap = [(node.val, i, node) for i, node in enumerate(lists) if node]
    heapq.heapify(heap)                         # i decides ties, nodes are never compared
    dummy = tail = ListNode(0)
    while heap:
        _, i, node = heap[0]
        tail.next = tail = node
        if node.next:
            heapq.heapreplace(heap, (node.next.val, i, node.next))
        else:
            heapq.heappop(heap)
    return dummy.next


# @@ median-stream
class MedianFinder:
    def __init__(self):
        self.low, self.high = [], []            # low is a max-heap: values are negated

    def add(self, x):
        heapq.heappush(self.high, -heapq.heappushpop(self.low, -x))
        if len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))

    def median(self):
        if len(self.low) > len(self.high):
            return -self.low[0]
        return (self.high[0] - self.low[0]) / 2
# @@ end


if __name__ == "__main__":
    random.seed(1)
    for _ in range(200):
        a = [random.randint(-9, 9) for _ in range(random.randint(1, 12))]
        heap, stream = MinHeap(), MedianFinder()
        for n, x in enumerate(a, 1):
            heap.push(x)
            stream.add(x)
            s = sorted(a[:n])
            assert stream.median() == (s[(n - 1) // 2] + s[n // 2]) / 2
        assert [heap.pop() for _ in a] == sorted(a)
        k = random.randint(1, len(a))
        assert kth_largest(a, k) == sorted(a)[-k]
    assert sorted(top_k_frequent([1, 1, 1, 2, 2, 3], 2)) == [1, 2]

    def make(values):
        head = None
        for v in reversed(values):
            head = ListNode(v, head)
        return head

    node, out = merge_k_lists([make([1, 4, 5]), make([1, 3, 4]), None, make([2, 6])]), []
    while node:
        out.append(node.val)
        node = node.next
    assert out == [1, 1, 2, 3, 4, 4, 5, 6] and merge_k_lists([]) is None
