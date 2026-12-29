import gc
import sys
import tracemalloc
import weakref


class Node:
    other = None


# @@ cycle
a = Node()
watch = weakref.ref(a)                  # does not count as a reference
del a
assert watch() is None                  # count 0: freed at once

a, b = Node(), Node()
a.other, b.other = b, a                 # a circle
watch = weakref.ref(a)
gc.disable()                            # only for this demonstration
del a, b
assert watch() is not None              # both counts are still 1
gc.enable()
gc.collect()
assert watch() is None                  # the collector found the circle
# @@ end

# @@ leak
history = []                            # the mistake: grows forever


def handle(request):
    history.append(request * 100)
    return len(request)


tracemalloc.start()
handle("warm up")
before = tracemalloc.take_snapshot()
for n in range(1000):
    handle(f"request {n}")
after = tracemalloc.take_snapshot()

worst = after.compare_to(before, "lineno")[0]       # the line with the largest growth
print(f"line {worst.traceback[0].lineno}: +{worst.size_diff} bytes in {worst.count_diff} objects")
# @@ end
source = open(__file__, encoding="utf-8").read().splitlines()
assert "history.append" in source[worst.traceback[0].lineno - 1]
assert worst.size_diff > 500_000

assert sys.getsizeof([]) < 100 and sys.getsizeof([[0] * 1000]) < 100      # without the elements
print("int:", sys.getsizeof(1), "bytes")
