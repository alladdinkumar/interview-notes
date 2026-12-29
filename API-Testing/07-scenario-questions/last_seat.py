"""Two clients, one seat. The barrier makes the race happen every time, so the test is reliable."""
import sqlite3
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def connect(path):
    return sqlite3.connect(path, timeout=10, isolation_level=None)


# @@ race
def book_wrong(db, barrier):
    free = db.execute("SELECT free FROM seats WHERE id = 1").fetchone()[0]
    barrier.wait()                                          # the test hook: both have read by now
    if free > 0:
        db.execute("UPDATE seats SET free = free - 1 WHERE id = 1")
        return 201
    return 409


def book_right(db, barrier):
    barrier.wait()
    changed = db.execute("UPDATE seats SET free = free - 1 WHERE id = 1 AND free > 0").rowcount
    return 201 if changed else 409                          # check and change in ONE statement
# @@ end


def race(book, clients=8):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "seats.db"
        db = connect(path)
        db.execute("CREATE TABLE seats (id INTEGER PRIMARY KEY, free INTEGER)")
        db.execute("INSERT INTO seats VALUES (1, 1)")
        barrier = threading.Barrier(clients)

        def client(_):
            own = connect(path)                             # one connection for each client, as in real life
            try:
                return book(own, barrier)
            finally:
                own.close()

        with ThreadPoolExecutor(clients) as pool:
            results = sorted(pool.map(client, range(clients)))
        free = db.execute("SELECT free FROM seats").fetchone()[0]
        db.close()
        return results, free


if __name__ == "__main__":
    results, free = race(book_wrong)
    assert results == [201] * 8 and free == -7, (results, free)     # eight people, one seat
    results, free = race(book_right)
    assert results == [201] + [409] * 7 and free == 0, (results, free)
