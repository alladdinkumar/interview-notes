"""Runs every .sql file of this folder in SQLite. Rows after "-- = " are the expected result."""
import sqlite3
import sys
from pathlib import Path


def run(file):
    db, statement, expected, checks = sqlite3.connect(":memory:"), "", None, 0
    rows = []

    def compare():
        nonlocal checks
        if expected is not None:
            assert rows == expected, f"{file.name}: got {rows}, expected {expected}"
            checks += 1

    for line in file.read_text(encoding="utf-8").splitlines() + [""]:
        if line.startswith("-- = "):
            expected = (expected or []) + [line[5:].rstrip()]
            continue
        if line.startswith("--") or (not line.strip() and not statement):
            continue
        if not statement:                       # a new statement starts: check the one before
            compare()
            expected = None
        statement += line + "\n"
        if sqlite3.complete_statement(statement):
            rows = [" | ".join("NULL" if v is None else str(v) for v in row) for row in db.execute(statement)]
            statement = ""
    compare()
    assert not statement, f"{file.name}: the last statement has no semicolon"
    return checks


if __name__ == "__main__":
    for file in sorted(Path(__file__).parent.glob("*/*.sql")):
        n = run(file)
        assert n, f"{file.name} checks nothing"
        print(file.name, n, "results checked")
    sys.exit(0)
