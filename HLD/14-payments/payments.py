# @@ pay
class Conflict(Exception):
    pass


class Payments:
    def __init__(self, provider):
        self.provider, self.by_key, self.ledger = provider, {}, []

    def pay(self, key, customer, amount):               # amount in the smallest unit, as an integer
        if type(amount) is not int or amount <= 0:
            raise ValueError("amount")
        p = self.by_key.get(key)
        if p and (p["customer"], p["amount"]) != (customer, amount):
            raise Conflict("same key, other content")
        if p is None:                                   # store BEFORE calling the provider
            p = self.by_key[key] = {"customer": customer, "amount": amount, "state": "unknown"}
        if p["state"] == "unknown":
            try:
                self.settle(key, self.provider(key, amount))        # the provider gets the same key
            except TimeoutError:
                pass                                    # stays unknown: ask again later
        return p["state"]

    def settle(self, key, result):                      # answer or webhook, whichever comes first
        p = self.by_key[key]
        if p["state"] != "unknown":
            return                                      # already decided: do not book again
        p["state"] = "paid" if result == "ok" else "declined"
        if result == "ok":
            fee = (p["amount"] * 3 + 99) // 100         # 3 per cent, rounded up
            self.ledger += [(key, p["customer"], -p["amount"]), (key, "merchant", p["amount"] - fee),
                            (key, "fees", fee)]         # in the same transaction as the state
# @@ end


# @@ check
class Provider:
    """Charges, but loses the first answer: the nastiest case."""
    def __init__(self):
        self.charged, self.calls = {}, 0

    def __call__(self, key, amount):
        self.calls += 1
        self.charged.setdefault(key, amount)            # it is idempotent as well
        if self.calls == 1:
            raise TimeoutError
        return "ok"


provider = Provider()
shop = Payments(provider)
assert shop.pay("order-1", "asha", 1999) == "unknown"               # NOT failed: the money is gone
assert shop.pay("order-1", "asha", 1999) == "paid"                  # repeated with the same key
assert shop.pay("order-1", "asha", 1999) == "paid" and provider.calls == 2      # stored answer
shop.settle("order-1", "ok")                                        # late webhook: no effect

assert provider.charged == {"order-1": 1999}
assert [amount for _, _, amount in shop.ledger] == [-1999, 1939, 60]
assert sum(amount for _, _, amount in shop.ledger) == 0             # the invariant
try:
    shop.pay("order-1", "asha", 5000)
    raise SystemExit("must fail")
except Conflict:
    pass
missing = set(provider.charged) - {key for key, _, _ in shop.ledger}
assert not missing                                                  # reconciliation
# @@ end

declined = Payments(lambda key, amount: "no")
assert declined.pay("order-2", "ravi", 100) == "declined" and declined.ledger == []
for wrong in (0, -5, 19.99):
    try:
        shop.pay("x", "asha", wrong)
        raise SystemExit("must fail")
    except ValueError:
        pass
print("all checks passed")
