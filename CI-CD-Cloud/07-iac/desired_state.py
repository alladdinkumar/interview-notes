"""What Terraform and Kubernetes do at heart: compare desired with actual, then change only the difference."""

REPLACE = {"engine", "region"}                      # attributes that cannot be changed in place


# @@ plan
def plan(desired, actual):
    steps = []
    for name in desired.keys() - actual.keys():
        steps.append(("create", name))
    for name in actual.keys() - desired.keys():
        steps.append(("destroy", name))
    for name in desired.keys() & actual.keys():
        changed = {k for k in desired[name] if desired[name][k] != actual[name].get(k)}
        if changed:
            steps.append(("replace" if changed & REPLACE else "update", name))
    return sorted(steps)


def dangerous(steps, keep):
    """The check for the pipeline: resources with data must never be deleted by accident."""
    return [name for action, name in steps if action in ("destroy", "replace") and name in keep]
# @@ end


if __name__ == "__main__":
    actual = {"db": {"engine": "postgres", "size": 10}, "web": {"count": 2}, "old": {"count": 1}}
    desired = {"db": {"engine": "mysql", "size": 10}, "web": {"count": 3}, "cache": {"size": 1}}
    steps = plan(desired, actual)
    assert steps == [("create", "cache"), ("destroy", "old"), ("replace", "db"), ("update", "web")]
    assert dangerous(steps, keep={"db"}) == ["db"]
    assert plan(desired, desired) == []             # idempotent: the second run has nothing to do
