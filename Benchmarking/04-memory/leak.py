import gc
import tracemalloc


class Session:
    def __init__(self, user):
        self.user, self.data = user, bytearray(1000)


class Service:
    def __init__(self):
        self.last_errors = []                       # forgotten: grows for ever
        self.cache = {}                             # limited: grows, then stays level

    def handle(self, i):
        session = Session(i)
        self.cache[i % 100] = session
        if i % 10 == 0:
            self.last_errors.append(session)


# @@ leak
def growth(service, requests, rounds=4):
    """Memory after each round of the same load, at the low point after garbage collection."""
    sizes = []
    for r in range(rounds):
        for i in range(requests):
            service.handle(r * requests + i)
        gc.collect()
        sizes.append(tracemalloc.get_traced_memory()[0])
    return [b - a for a, b in zip(sizes, sizes[1:])]


tracemalloc.start()
service = Service()
steps = growth(service, 2000)
assert all(step > 150_000 for step in steps)        # the same growth again and again: a leak

before = tracemalloc.take_snapshot()
growth(service, 2000)
worst = tracemalloc.take_snapshot().compare_to(before, "lineno")[0]     # which line has grown most?
assert "bytearray" in worst.traceback.format()[-1]
holders = [type(h).__name__ for h in gc.get_referrers(service.last_errors[0])]      # who holds it?
assert "list" in holders

service.last_errors = []
service.handle = lambda i: service.cache.__setitem__(i % 100, Session(i))           # the repair
growth(service, 2000, rounds=2)
assert all(abs(step) < 20_000 for step in growth(service, 2000))        # same load: level now
# @@ end
print("growth per round before the repair:", steps)
