"""Rules of HTTP that a test client needs: what may be repeated, and is a paged list complete?"""


# @@ retry
IDEMPOTENT = {"GET", "HEAD", "OPTIONS", "PUT", "DELETE"}


def may_retry(method, status=None, has_idempotency_key=False):
    """status None: no answer arrived, so we do not know whether the server did the work."""
    repeatable = method in IDEMPOTENT or has_idempotency_key
    if status is None or status >= 500:   # the work may have been done before the error
        return repeatable
    return status == 429                  # refused before any work: wait for Retry-After, then repeat


def read_all(get_page):
    """Follow cursors to the end. Fails on repeated items and on endless paging."""
    items, cursor, seen = [], None, set()
    while True:
        page = get_page(cursor)
        items += page["items"]
        cursor = page.get("next")
        if cursor is None:
            break
        assert cursor not in seen, "paging runs in a circle"
        seen.add(cursor)
    assert len(items) == len(set(items)), "an item came twice"
    return items
# @@ end


if __name__ == "__main__":
    assert may_retry("GET", 500) and may_retry("DELETE") and not may_retry("POST")
    assert may_retry("POST", has_idempotency_key=True)
    assert may_retry("POST", 429) and not may_retry("POST", 503) and not may_retry("GET", 400) and not may_retry("PUT", 409)

    data = list(range(1, 8))

    def by_cursor(cursor, size=3):
        rest = [x for x in data if x > (cursor or 0)][:size]
        return {"items": rest, "next": rest[-1] if len(rest) == size else None}

    assert read_all(by_cursor) == data
    # Offset paging, and somebody inserts a new first item between two pages: item 3 comes twice.
    rows = data[:]

    def by_offset(cursor, size=3):
        start = cursor or 0
        page = rows[start:start + size]
        if start == 0:
            rows.insert(0, 0)
        return {"items": page, "next": start + size if start + size < len(rows) else None}

    try:
        read_all(by_offset)
        raise SystemExit("the repeated item was not noticed")
    except AssertionError as e:
        assert "twice" in str(e)
