import itertools
import re
import tracemalloc


# @@ countdown
class Countdown:                                # by hand
    def __init__(self, n):
        self.n = n

    def __iter__(self):
        return self

    def __next__(self):
        if self.n == 0:
            raise StopIteration
        self.n -= 1
        return self.n + 1


def countdown(n):                               # the same as a generator
    while n:
        yield n
        n -= 1


assert list(Countdown(3)) == list(countdown(3)) == [3, 2, 1]


# @@ pipeline
def parse(lines):
    for line in lines:
        if m := re.fullmatch(r"(\S+) (\d{3}) (\d+)ms", line.strip()):
            yield m[1], int(m[2]), int(m[3])


def slow(records, limit):
    return (r for r in records if r[2] > limit)     # a generator expression


def first_slow(lines, limit=1000, n=3):
    return list(itertools.islice(slow(parse(lines), limit), n))     # stops after n hits


# @@ end
def endless_log():
    for i in itertools.count():
        yield f"/orders/{i} 200 {i % 1500}ms\n"


if __name__ == "__main__":
    assert first_slow(endless_log()) == [("/orders/1001", 200, 1001), ("/orders/1002", 200, 1002), ("/orders/1003", 200, 1003)]
    g = countdown(2)
    assert list(g) == [2, 1] and list(g) == []      # used only once
    tracemalloc.start()
    sum(n for n in range(200_000))
    lazy = tracemalloc.get_traced_memory()[1]
    tracemalloc.reset_peak()
    sum([n for n in range(200_000)])
    eager = tracemalloc.get_traced_memory()[1]
    assert eager > 100 * lazy, (eager, lazy)
    print(f"peak memory: generator {lazy} bytes, list {eager} bytes")
    log = []

    def fixture():
        log.append("setup")
        try:
            yield "value"
        finally:
            log.append("cleanup")

    f = fixture()
    assert next(f) == "value" and log == ["setup"]
    f.close()
    assert log == ["setup", "cleanup"]
