"""The N+1 problem and its cure, with the queries counted."""


class Database:
    def __init__(self):
        self.queries = 0
        self.customers = {i: f"customer {i}" for i in range(10)}

    def orders(self, n):
        self.queries += 1
        return [{"id": i, "customer_id": i % 10} for i in range(n)]

    def customers_by_id(self, ids):
        self.queries += 1
        return {i: self.customers[i] for i in ids}


# @@ loader
class Loader:
    """Collects keys first and asks the database once. Lives for one request only, so it never leaks data."""

    def __init__(self, fetch_many):
        self.fetch_many, self.waiting, self.cache = fetch_many, set(), {}

    def want(self, key):
        if key not in self.cache:
            self.waiting.add(key)
        return lambda: self.get(key)

    def get(self, key):
        if self.waiting:
            self.cache |= self.fetch_many(sorted(self.waiting))
            self.waiting = set()
        return self.cache[key]


def orders_slow(db, n):
    return [(o["id"], db.customers_by_id([o["customer_id"]])[o["customer_id"]]) for o in db.orders(n)]


def orders_fast(db, n):
    loader = Loader(db.customers_by_id)
    promised = [(o["id"], loader.want(o["customer_id"])) for o in db.orders(n)]   # collect
    return [(order_id, customer()) for order_id, customer in promised]            # then ask once
# @@ end


if __name__ == "__main__":
    def queries(resolve, n):
        db = Database()
        resolve(db, n)
        return db.queries

    assert orders_slow(Database(), 50) == orders_fast(Database(), 50)
    assert (queries(orders_slow, 10), queries(orders_slow, 50)) == (11, 51)
    assert (queries(orders_fast, 10), queries(orders_fast, 50)) == (2, 2)     # this is the test to write
