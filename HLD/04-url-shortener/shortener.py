import threading
import time

# @@ base62
ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def encode(number):
    code = ""
    while True:
        number, rest = divmod(number, 62)
        code = ALPHABET[rest] + code
        if number == 0:
            return code
# @@ end


# @@ service
class Counter:                                  # one for all instances, called only once per 1,000 links
    def __init__(self):
        self.next, self.lock = 1_000_000, threading.Lock()

    def take_range(self, size=1000):
        with self.lock:
            start, self.next = self.next, self.next + size
            return iter(range(start, start + size))


class Shortener:
    def __init__(self, counter, table):
        self.counter, self.table, self.range = counter, table, iter(())
        self.cache, self.clicks, self.lock = {}, [], threading.Lock()

    def create(self, url, alias=None, expires=None):
        if not url.startswith(("http://", "https://")):
            return 400, None
        if alias:
            entry = self.table.setdefault(alias, (url, expires))    # in the database: INSERT with a unique key
            return (201, alias) if entry == (url, expires) else (409, None)
        with self.lock:
            number = next(self.range, None)
            if number is None:
                self.range = self.counter.take_range()
                number = next(self.range)
        code = encode(number)
        self.table[code] = (url, expires)
        return 201, code

    def open(self, code, now=None):
        entry = self.cache.get(code) or self.table.get(code)
        if entry is None:
            return 404, None
        url, expires = entry
        if expires and expires <= (now or time.time()):
            return 410, None
        self.cache[code] = entry
        self.clicks.append(code)                # stands for the queue
        return 302, url
# @@ end


assert encode(0) == "0" and encode(61) == "Z" and encode(62) == "10" and encode(62**7 - 1) == "Z" * 7

table, counter = {}, Counter()
instances = [Shortener(counter, table) for _ in range(4)]
codes, guard = [], threading.Lock()


def many(service):
    mine = [service.create(f"https://shop.example/{i}")[1] for i in range(2500)]
    with guard:
        codes.extend(mine)


threads = [threading.Thread(target=many, args=(s,)) for s in instances for _ in range(2)]
[t.start() for t in threads], [t.join() for t in threads]
assert len(codes) == len(set(codes)) == 20_000              # 4 instances, 8 threads, no duplicate

one = instances[0]
assert one.create("https://shop.example/sale", alias="sale") == (201, "sale")
assert one.create("https://other.example", alias="sale") == (409, None)
assert one.create("javascript:alert(1)") == (400, None)
assert instances[1].open("sale") == (302, "https://shop.example/sale")
assert one.open("nothing") == (404, None)
_, old = one.create("https://shop.example/x", expires=100)
assert one.open(old, now=50)[0] == 302 and one.open(old, now=100)[0] == 410
print("all checks passed")
