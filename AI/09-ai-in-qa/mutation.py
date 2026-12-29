"""Mutation testing in a few lines: change the code, and see whether the tests notice."""
import ast

SOURCE = '''
def discount(total):
    if total >= 5000:
        return total * 0.15
    if total >= 1000:
        return total * 0.10
    return 0
'''
SWAP = {ast.GtE: ast.Gt, ast.Gt: ast.GtE, ast.Mult: ast.Add, ast.Add: ast.Sub}


# @@ mutate
def mutants(source):
    """One small change at a time: >= becomes >, * becomes +, and each number grows by one."""
    count = sum(1 for _ in ast.walk(ast.parse(source)))
    for i in range(count):
        tree = ast.parse(source)
        node = list(ast.walk(tree))[i]
        if isinstance(node, ast.Compare) and type(node.ops[0]) in SWAP:
            node.ops[0] = SWAP[type(node.ops[0])]()
        elif isinstance(node, ast.BinOp) and type(node.op) in SWAP:
            node.op = SWAP[type(node.op)]()
        elif isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            node.value += 1
        else:
            continue
        yield ast.unparse(tree)


def survivors(source, test):
    """Mutants that the test did not notice. Each one is a missing check."""
    alive = []
    for changed in mutants(source):
        space = {}
        exec(changed, space)
        try:
            test(space["discount"])
            alive.append(changed)
        except AssertionError:
            pass
    return alive
# @@ end


def weak_test(discount):                       # typical generated test: runs everything, checks little
    assert discount(6000) > 0
    assert discount(2000) > 0
    assert discount(10) is not None


def strong_test(discount):                     # expected values come from the business rule
    for total, expected in [(0, 0), (999, 0), (1000, 100), (4999, 499.9), (5000, 750), (6000, 900)]:
        assert abs(discount(total) - expected) < 1e-6


if __name__ == "__main__":
    space = {}
    exec(SOURCE, space)
    weak_test(space["discount"])
    strong_test(space["discount"])             # both pass on correct code
    total = len(list(mutants(SOURCE)))
    assert total == 9
    assert len(survivors(SOURCE, weak_test)) == 9, "the weak test notices nothing"
    assert survivors(SOURCE, strong_test) == []
