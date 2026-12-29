"""Each function is one quiz question. The end of the file runs them and compares the output."""
import contextlib
import io


def q_default():
    # @@ default
    def add(x, items=[]):
        items.append(x)
        return items

    print(add(1))
    print(add(2))
    # @@ end


def q_lambdas():
    # @@ lambdas
    functions = [lambda: i for i in range(3)]
    print([f() for f in functions])
    # @@ end


def q_rows():
    # @@ rows
    grid = [[0, 0]] * 3
    grid[0][0] = 1
    print(grid)
    # @@ end


def q_plus():
    # @@ plus
    a = b = [1, 2]
    b += [3]
    print(a, b)
    b = b + [4]
    print(a, b)
    # @@ end


def q_tuple_list():
    # @@ tuple_list
    t = ([1],)
    try:
        t[0] += [2]
    except TypeError:
        print("TypeError", t)
    # @@ end


def q_class_attribute():
    # @@ class_attribute
    class A:
        n = 1
        items = []

    a, b = A(), A()
    a.n = 5
    a.items.append(7)
    print(a.n, b.n, A.n)
    print(b.items, A.items)
    # @@ end


def q_finally_wins():
    # @@ finally_wins
    def f():
        try:
            return "try"
        finally:
            return "finally"

    print(f())
    # @@ end


def q_chain():
    # @@ chain
    print(1 < 2 == True, False == False in [False])
    # @@ end


def q_rounding():
    # @@ rounding
    print(round(0.5), round(1.5), round(2.5))
    print(round(2.675, 2))
    # @@ end


x = 1


def q_local():
    # @@ local
    def show():
        print(x)
        x = 2

    try:
        show()
    except UnboundLocalError:
        print("UnboundLocalError")
    # @@ end


def q_generator():
    # @@ generator
    numbers = (n for n in [1, 2, 3])
    print(sum(numbers), sum(numbers))
    # @@ end


def q_removing():
    # @@ removing
    numbers = [1, 1, 2, 3, 3, 4]
    for n in numbers:
        if n % 2:
            numbers.remove(n)
    print(numbers)
    # @@ end


def q_keys():
    # @@ keys
    print({1: "a", 1.0: "b", True: "c"})
    # @@ end


def q_strings():
    # @@ strings
    print("3" * 2, [1, 2] * 2, -7 // 2, 7 % -2)
    # @@ end


def q_or_and():
    # @@ or_and
    print("" or "qa", 0 and "x", None or [])
    # @@ end


def q_except_name():
    # @@ except_name
    try:
        try:
            1 / 0
        except ZeroDivisionError as error:
            pass
        print(error)
    except NameError:
        print("NameError")
    # @@ end


EXPECTED = {
    "default": "[1]\n[1, 2]", "lambdas": "[2, 2, 2]", "rows": "[[1, 0], [1, 0], [1, 0]]",
    "plus": "[1, 2, 3] [1, 2, 3]\n[1, 2, 3] [1, 2, 3, 4]", "tuple_list": "TypeError ([1, 2],)",
    "class_attribute": "5 1 1\n[7] [7]", "finally_wins": "finally", "chain": "False True",
    "rounding": "0 2 2\n2.67", "local": "UnboundLocalError", "generator": "6 0", "removing": "[1, 2, 3, 4]",
    "keys": "{1: 'c'}", "strings": "33 [1, 2, 1, 2] -4 -1", "or_and": "qa 0 []", "except_name": "NameError",
}

if __name__ == "__main__":
    questions = {name[2:]: f for name, f in list(globals().items()) if name.startswith("q_")}
    assert questions.keys() == EXPECTED.keys()
    for name, f in questions.items():
        with contextlib.redirect_stdout(io.StringIO()) as out:
            f()
        assert out.getvalue().strip() == EXPECTED[name], (name, out.getvalue())
    print(len(questions), "outputs checked")
