import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE source (id INTEGER PRIMARY KEY, city TEXT, updated_at INT);
CREATE TABLE target (id INTEGER PRIMARY KEY, city TEXT, updated_at INT);
CREATE TABLE history (id INT, city TEXT, valid_from INT, valid_to INT);
""")


def rows(sql, *values):
    return db.execute(sql, values).fetchall()


# @@ load
def load(overlap=0):
    """Loads what has changed since the last run. Can be repeated without harm."""
    last = rows("SELECT COALESCE(MAX(updated_at), 0) FROM target")[0][0]
    db.execute("""
        INSERT INTO target SELECT * FROM source WHERE updated_at >= ?
        ON CONFLICT (id) DO UPDATE SET city = excluded.city, updated_at = excluded.updated_at
        WHERE excluded.updated_at >= target.updated_at""", (last - overlap,))
# @@ end


db.executemany("INSERT INTO source VALUES (?, ?, ?)", [(1, "Pune", 100), (2, "Delhi", 105)])

# @@ rerun
load()
load()                                                          # a retry must not create duplicates
assert rows("SELECT * FROM target") == rows("SELECT * FROM source")

db.execute("INSERT INTO source VALUES (3, 'Goa', 103)")         # arrives late: older than the watermark 105
load()
assert rows("SELECT COUNT(*) FROM target") == [(2,)]            # silently lost!
load(overlap=10)                                                # look back a little on each run
assert rows("SELECT COUNT(*) FROM target") == [(3,)]
# @@ end


# @@ scd2
def update_history(day):
    db.execute("""UPDATE history SET valid_to = ? WHERE valid_to IS NULL
                  AND city IS NOT (SELECT city FROM source s WHERE s.id = history.id)""", (day,))     # close
    db.execute("""INSERT INTO history SELECT id, city, ?, NULL FROM source s
                  WHERE NOT EXISTS (SELECT 1 FROM history h WHERE h.id = s.id AND h.valid_to IS NULL)""", (day,))


update_history(day=1)
db.execute("UPDATE source SET city = 'Mumbai' WHERE id = 1")
update_history(day=2)
update_history(day=3)                                           # nothing changed: no new rows
assert rows("SELECT city, valid_from, valid_to FROM history WHERE id = 1") == [("Pune", 1, 2), ("Mumbai", 2, None)]
assert rows("SELECT id FROM history WHERE valid_to IS NULL GROUP BY id HAVING COUNT(*) <> 1") == []   # one current row
overlaps = rows("""SELECT 1 FROM history a JOIN history b ON a.id = b.id AND a.rowid < b.rowid
                   WHERE a.valid_from < COALESCE(b.valid_to, 999) AND b.valid_from < COALESCE(a.valid_to, 999)""")
assert overlaps == []
# @@ end
print("all checks passed")
