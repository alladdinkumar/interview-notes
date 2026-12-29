class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next


# @@ reverse
def reverse(head):
    done = None
    while head:
        following = head.next                   # save it before the link is turned
        head.next = done
        done = head
        head = following
    return done


# @@ cycle-start
def cycle_start(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
        if slow is fast:                        # there is a cycle
            slow = head
            while slow is not fast:
                slow, fast = slow.next, fast.next
            return slow
    return None


# @@ merge-lists
def merge(a, b):
    dummy = tail = Node(0)
    while a and b:
        if a.value <= b.value:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b                          # the rest is already sorted
    return dummy.next


# @@ remove-nth
def remove_nth_from_end(head, n):
    dummy = Node(0, head)                       # the head itself may be removed
    lead, before = head, dummy
    for _ in range(n):
        lead = lead.next
    while lead:
        lead, before = lead.next, before.next
    before.next = before.next.next
    return dummy.next


# @@ palindrome
def is_palindrome(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    back = second = reverse(slow)               # second half, turned round
    same = True
    while second:
        same = same and head.value == second.value
        head, second = head.next, second.next
    reverse(back)                               # leave the list as it was
    return same
# @@ end


if __name__ == "__main__":
    def make(values):
        head = None
        for v in reversed(values):
            head = Node(v, head)
        return head

    def values(head):
        out = []
        while head:
            out.append(head.value)
            head = head.next
            assert len(out) < 100, "a cycle was created"
        return out

    for n in range(6):
        a = list(range(n))
        assert values(reverse(make(a))) == a[::-1]
        for k in range(1, n + 1):
            assert values(remove_nth_from_end(make(a), k)) == a[:n - k] + a[n - k + 1:]
        nodes = [Node(v) for v in a]
        for x, y in zip(nodes, nodes[1:]):
            x.next = y
        assert cycle_start(nodes[0] if nodes else None) is None
        for start in nodes:
            nodes[-1].next = start
            assert cycle_start(nodes[0]) is start
    assert values(merge(make([1, 2, 4]), make([1, 3, 4, 9]))) == [1, 1, 2, 3, 4, 4, 9] and merge(None, None) is None
    for text in ("", "a", "aa", "ab", "aba", "abba", "abca"):
        head = make(text)
        assert is_palindrome(head) == (text == text[::-1]) and values(head) == list(text)
