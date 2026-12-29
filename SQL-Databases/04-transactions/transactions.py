import sqlite3
import tempfile
from pathlib import Path

folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
file = Path(folder.name) / "shop.db"


def connect():
    db = sqlite3.connect(file, isolation_level=None, timeout=0.1)       # we write BEGIN and COMMIT ourselves
    db.execute("PRAGMA journal_mode=WAL")
    return db


a, b = connect(), connect()                                             # two users
a.execute("CREATE TABLE accounts (name TEXT PRIMARY KEY, money INT CHECK (money >= 0))")
a.execute("INSERT INTO accounts VALUES ('Asha', 100), ('Ravi', 0)")
a.execute("CREATE TABLE stock (item TEXT PRIMARY KEY, n INT, version INT DEFAULT 1)")
a.execute("INSERT INTO stock (item, n) VALUES ('pen', 10)")


# @@ transfer
def transfer(db, source, target, amount):
    db.execute("BEGIN IMMEDIATE")
    try:
        db.execute("UPDATE accounts SET money = money + ? WHERE name = ?", (amount, target))
        db.execute("UPDATE accounts SET money = money - ? WHERE name = ?", (amount, source))   # may break the rule
        db.execute("COMMIT")
    except sqlite3.Error:
        db.execute("ROLLBACK")                  # the first change disappears too
        raise
# @@ end


transfer(a, "Asha", "Ravi", 30)
try:
    transfer(a, "Asha", "Ravi", 500)
    raise SystemExit("must fail")
except sqlite3.IntegrityError:
    pass
assert dict(b.execute("SELECT * FROM accounts")) == {"Asha": 70, "Ravi": 30}


def stock(db):
    return db.execute("SELECT n FROM stock WHERE item = 'pen'").fetchone()[0]


# @@ lost
# Two buyers read, calculate in the application, and write. One sale is lost.
seen_by_a, seen_by_b = stock(a), stock(b)
a.execute("UPDATE stock SET n = ?", (seen_by_a - 1,))
b.execute("UPDATE stock SET n = ?", (seen_by_b - 1,))
assert stock(a) == 9                            # two sold, only one counted

# Repair 1: let the database calculate, with the rule in the condition
sell = "UPDATE stock SET n = n - 1 WHERE item = 'pen' AND n > 0"
assert a.execute(sell).rowcount == 1 and b.execute(sell).rowcount == 1
assert stock(a) == 7

# Repair 2: optimistic, with a version. Whoever is late changes 0 rows and must read again
save = "UPDATE stock SET n = ?, version = version + 1 WHERE item = 'pen' AND version = ?"
version = a.execute("SELECT version FROM stock").fetchone()[0]
assert a.execute(save, (6, version)).rowcount == 1
assert b.execute(save, (6, version)).rowcount == 0
# @@ end

# Isolation: b does not see what a has not committed
a.execute("BEGIN IMMEDIATE")
a.execute("UPDATE stock SET n = 0")
assert stock(b) == 6
b.execute("BEGIN")
assert stock(b) == 6                            # the snapshot of b starts here
a.execute("COMMIT")
assert stock(b) == 6                            # repeatable read inside the transaction
b.execute("COMMIT")
assert stock(b) == 0
a.close(), b.close()
print("all checks passed")
