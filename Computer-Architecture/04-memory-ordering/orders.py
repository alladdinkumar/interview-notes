# @@ model
# Thread 0: x = 1; r0 = y      Thread 1: y = 1; r1 = x
PROGRAM = [[("write", "x"), ("read", "y")], [("write", "y"), ("read", "x")]]


def outcomes(store_buffer, fence=False):
    """All possible (r0, r1), found by trying every order of the steps."""
    results, seen = set(), set()

    def go(position, memory, buffers, read):
        state = (position, memory, buffers, read)
        if state in seen:
            return
        seen.add(state)
        if position == (2, 2):
            results.add(read)
        for t in (0, 1):
            other = 1 - t
            if buffers[t]:                                  # the buffer may empty itself at any time
                go(position, memory | {buffers[t]}, tuple("" if i == t else buffers[i] for i in (0, 1)), read)
            if position[t] == 2:
                continue
            kind, name = PROGRAM[t][position[t]]
            after = tuple(p + (i == t) for i, p in enumerate(position))
            if kind == "write" and store_buffer:            # goes into the buffer, not yet visible to others
                go(after, memory, tuple(name if i == t else buffers[i] for i in (0, 1)), read)
            elif kind == "write":
                go(after, memory | {name}, buffers, read)
            elif not (fence and buffers[t]):                # a fence waits until the own buffer is empty
                value = int(name in memory or buffers[t] == name)
                go(after, memory, buffers, tuple(value if i == t else read[i] for i in (0, other)) if t == 0
                   else (read[0], value))

    go((0, 0), frozenset(), ("", ""), (None, None))
    return results
# @@ end


# @@ result
assert outcomes(store_buffer=False) == {(0, 1), (1, 0), (1, 1)}             # one after another: never 0, 0
assert (0, 0) in outcomes(store_buffer=True)                                # real x86 and ARM: both read 0!
assert (0, 0) not in outcomes(store_buffer=True, fence=True)                # a fence forbids it
# @@ end
print("all checks passed")
