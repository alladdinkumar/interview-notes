import sqlite3
from time import perf_counter

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INT, created TEXT, amount INT)")
db.executemany("INSERT INTO orders (customer_id, created, amount) VALUES (?, ?, ?)",
               ((i * 7919 % 5000, f"2026-{i % 12 + 1:02}-{i % 28 + 1:02}", i % 900) for i in range(200_000)))


def plan(sql):
    return " + ".join(row[3] for row in db.execute("EXPLAIN QUERY PLAN " + sql))


def ms(sql, repeat=5):
    times = []
    for _ in range(repeat):
        start = perf_counter()
        db.execute(sql).fetchall()
        times.append((perf_counter() - start) * 1000)
    return min(times)


# @@ plans
query = "SELECT amount FROM orders WHERE customer_id = 7 AND created >= '2026-06-01' ORDER BY created"
assert plan(query) == "SCAN orders + USE TEMP B-TREE FOR ORDER BY"          # reads all 200,000 rows
slow = ms(query)

db.execute("CREATE INDEX by_customer ON orders (customer_id, created)")
assert plan(query) == "SEARCH orders USING INDEX by_customer (customer_id=? AND created>?)"  # and no sorting
fast = ms(query)

db.execute("CREATE INDEX covering ON orders (customer_id, created, amount)")
assert "USING COVERING INDEX covering" in plan(query)                       # the table is not read at all

# These cannot use the index to search:
assert plan("SELECT amount FROM orders WHERE created = '2026-06-01'").startswith("SCAN")     # first column missing
assert plan("SELECT amount FROM orders WHERE customer_id + 0 = 7").startswith("SCAN")        # calculation on it
# @@ end
print(f"without index {slow:.2f} ms, with index {fast:.3f} ms, factor {slow / fast:.0f}")
assert slow > 5 * fast
