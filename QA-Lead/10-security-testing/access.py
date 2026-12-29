"""Role-based access checked as a table. A new endpoint without a row fails the build."""

ROLES = ("anonymous", "member", "admin")

# @@ matrix
EXPECTED = {   # endpoint:              anonymous  member  admin
    "GET /products":                      (200,     200,    200),
    "GET /orders/{other_user}":           (401,     404,    200),   # 404 hides that the order exists
    "DELETE /users/{id}":                 (401,     403,    204),
}


def check_access(call, endpoints):
    """call(role, endpoint) -> status code. Returns every problem, not only the first."""
    problems = [f"{e}: no rule in the matrix" for e in endpoints if e not in EXPECTED]
    for endpoint, row in EXPECTED.items():
        for role, want in zip(ROLES, row):
            got = call(role, endpoint)
            if got != want:
                problems.append(f"{role} {endpoint}: expected {want}, got {got}")
    return problems
# @@ end


if __name__ == "__main__":
    def good(role, endpoint):
        return EXPECTED[endpoint][ROLES.index(role)]

    def leaky(role, endpoint):
        return 200 if "orders" in endpoint and role == "member" else good(role, endpoint)

    assert check_access(good, EXPECTED) == []
    assert check_access(leaky, EXPECTED) == ["member GET /orders/{other_user}: expected 404, got 200"]
    assert check_access(good, [*EXPECTED, "POST /refunds"]) == ["POST /refunds: no rule in the matrix"]
