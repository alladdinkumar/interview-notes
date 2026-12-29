import operator


# @@ valid-parentheses
def is_valid(s):
    opening = {")": "(", "]": "[", "}": "{"}
    stack = []
    for c in s:
        if c not in opening:
            stack.append(c)
        elif not stack or stack.pop() != opening[c]:
            return False
    return not stack                      # nothing left open


# @@ min-stack
class MinStack:
    def __init__(self):
        self._items = []                  # (value, minimum so far)

    def push(self, x):
        low = min(x, self._items[-1][1]) if self._items else x
        self._items.append((x, low))

    def pop(self):
        return self._items.pop()[0]

    def top(self):
        return self._items[-1][0]

    def get_min(self):
        return self._items[-1][1]


# @@ daily-temperatures
def daily_temperatures(temps):
    answer, waiting = [0] * len(temps), []        # indexes of days still waiting
    for i, t in enumerate(temps):
        while waiting and temps[waiting[-1]] < t:
            day = waiting.pop()
            answer[day] = i - day
        waiting.append(i)
    return answer


# @@ largest-rectangle
def largest_rectangle(heights):
    best, stack = 0, []
    for i, h in enumerate([*heights, 0]):         # the 0 flushes the stack at the end
        while stack and heights[stack[-1]] >= h:
            height = heights[stack.pop()]
            left = stack[-1] if stack else -1     # first shorter bar on the left
            best = max(best, height * (i - left - 1))
        stack.append(i)
    return best


# @@ eval-rpn
def eval_rpn(tokens):
    ops = {"+": operator.add, "-": operator.sub, "*": operator.mul,
           "/": lambda a, b: int(a / b)}          # truncate towards zero
    stack = []
    for t in tokens:
        if t in ops:
            b, a = stack.pop(), stack.pop()       # right operand comes off first
            stack.append(ops[t](a, b))
        else:
            stack.append(int(t))
    return stack[-1]
# @@ end


if __name__ == "__main__":
    assert is_valid("()[]{}") and is_valid("") and not is_valid("(]") and not is_valid("(") and not is_valid(")")
    m = MinStack()
    for x in (2, 0, 0):
        m.push(x)
    assert m.get_min() == 0
    m.pop(); assert m.get_min() == 0
    m.pop(); assert m.get_min() == 2 == m.top()
    assert daily_temperatures([73, 74, 75, 71, 69, 72, 76, 73]) == [1, 1, 4, 2, 1, 1, 0, 0]
    assert daily_temperatures([]) == []
    assert largest_rectangle([2, 1, 5, 6, 2, 3]) == 10 and largest_rectangle([2, 2, 2]) == 6 and largest_rectangle([]) == 0
    assert eval_rpn(["2", "1", "+", "3", "*"]) == 9 and eval_rpn(["7", "-3", "/"]) == -2
