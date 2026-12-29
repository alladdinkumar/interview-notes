"""Turn an access log into a workload model, and do the arithmetic that checks a result."""
import math
from collections import Counter


# @@ mix
def workload(log_lines):
    """Lines like '10:15:03 POST /orders'. Returns peak requests per second and the mix in percent."""
    per_second, actions = Counter(), Counter()
    for line in log_lines:
        when, method, path = line.split()[:3]
        per_second[when] += 1
        actions[f"{method} {path.split('?')[0]}"] += 1
    total = sum(actions.values())
    return max(per_second.values()), {a: round(100 * n / total) for a, n in actions.most_common()}


def users_needed(rate, response_s, think_s=0.0):
    """Little's Law: people in the system = arrivals per second x seconds each one stays."""
    return math.ceil(rate * (response_s + think_s) - 1e-9)


def pacing(users, iterations_per_hour):
    return users * 3600 / iterations_per_hour
# @@ end


if __name__ == "__main__":
    log = ["10:15:03 GET /products?page=1", "10:15:03 GET /products?page=2", "10:15:03 POST /orders", "10:15:04 GET /products"]
    assert workload(log) == (3, {"GET /products": 75, "POST /orders": 25})
    assert users_needed(200, 0.25) == 50
    assert users_needed(1000, 0.2) == 200 and users_needed(1000, 0.2, 5) == 5200
    assert users_needed(100, 30) == 3000
    assert pacing(100, 6000) == 60 and pacing(50, 3000) == 60
    assert 500 / (2 + 8) == 50 and 4 / 0.020 == 200 and 200 / 4.2 > 47
