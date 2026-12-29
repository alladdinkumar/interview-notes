"""How IAM decides, reduced to its core: denied by default, explicit deny wins, one allow is enough."""
from fnmatch import fnmatchcase


# @@ decide
def is_allowed(statements, action, resource):
    allowed = False
    for s in statements:
        matches = (any(fnmatchcase(action.lower(), a.lower()) for a in s["Action"])
                   and any(fnmatchcase(resource, r) for r in s["Resource"]))
        if matches and s["Effect"] == "Deny":
            return False                       # final, whatever the others say
        allowed = allowed or matches           # an Allow is remembered, but a later Deny can still win
    return allowed
# @@ end


if __name__ == "__main__":
    policy = [
        {"Effect": "Allow", "Action": ["s3:GetObject", "s3:PutObject"], "Resource": ["arn:aws:s3:::reports/*"]},
        {"Effect": "Allow", "Action": ["sqs:*"], "Resource": ["arn:aws:sqs:ap-south-1:123456789012:orders"]},
        {"Effect": "Deny", "Action": ["*"], "Resource": ["arn:aws:s3:::reports/salary/*"]},
    ]
    checks = [
        ("s3:GetObject", "arn:aws:s3:::reports/june.csv", True),
        ("s3:DeleteObject", "arn:aws:s3:::reports/june.csv", False),       # never mentioned, so denied
        ("s3:GetObject", "arn:aws:s3:::reports/salary/june.csv", False),   # allowed AND denied: denied
        ("s3:GetObject", "arn:aws:s3:::other/june.csv", False),
        ("sqs:SendMessage", "arn:aws:sqs:ap-south-1:123456789012:orders", True),
    ]
    for action, resource, expected in checks:
        assert is_allowed(policy, action, resource) is expected, (action, resource)
