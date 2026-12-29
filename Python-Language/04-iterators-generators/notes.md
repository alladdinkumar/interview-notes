---
title: Iterators and generators
priority: 1
jd: Python
---
## Keywords to say
iterable has `__iter__` · iterator has `__next__` · `StopIteration` · lazy · `yield` pauses · used once · constant memory · generator pipeline · `yield from` · itertools · fixture with `yield`

## 30-second answer
An **iterable** can be looped over, an **iterator** delivers the next value and remembers its position. A **generator** is the easy way to write an iterator: a function with `yield`, which pauses and continues at the next request. Values are made **one by one**, so I can process a 50 GB log with constant memory. The price is that it can be used only once, and it has no length. In pytest, a fixture with `yield` is a generator: setup before, cleanup after.

## Learn
### What a for loop does
```python
it = iter(items)            # calls items.__iter__()
while True:
    try:
        x = next(it)        # calls it.__next__()
    except StopIteration:
        break
```

### Iterator by hand and as a generator
{{code: generators.py#countdown}}

### A pipeline for large logs
Each stage takes an iterable and yields. Nothing runs until the end asks for a value, and only one line is in memory at a time.

{{code: generators.py#pipeline}}

### Useful from itertools
| Function | Does |
|---|---|
| `islice(it, 10)` | the first ten |
| `chain(a, b)` | one after the other |
| `batched(it, 100)` | groups of 100 (3.12) |
| `pairwise(it)` | neighbours: (a, b), (b, c) |
| `groupby(it, key)` | groups of **neighbours**, so sort first |
| `product(a, b)` | all combinations, useful for test matrices |
| `count()`, `cycle()` | endless |

## Interview questions
### Iterable or iterator?
A list is iterable: each `iter(list)` starts a new iteration. An iterator is one running iteration, and `iter(it)` returns itself. That is why a second loop over a generator finds nothing.

### `yield` or `return`?
`return` ends the function. `yield` hands out a value and **pauses**: local variables stay and the next `next()` continues there. `return x` inside a generator ends it, and x becomes the value of the `StopIteration`.

### List comprehension or generator expression?
Square brackets build everything now. Round brackets build on demand. `sum(x * x for x in data)` needs no list. Use a list when you need the length, an index or several passes.

### How do you read a file that does not fit into memory?
`for line in file` reads line by line, because the file object is an iterator. For binary data read blocks: `iter(lambda: f.read(65536), b"")`.

### What does `yield from` do?
It passes on all values of another iterable, and it also forwards `send`, `throw` and the return value. Good for recursion, such as walking a tree.

### What are `send`, `throw` and `close`?
`send(x)` continues and makes x the result of `yield`. `throw` raises an exception at the `yield`. `close` raises `GeneratorExit` there, so `finally` blocks run.

### How does a pytest fixture with yield work?
pytest calls the generator up to the `yield` and gives the value to the test. After the test it continues, and the code after `yield` cleans up, also if the test failed. If the setup **before** the yield fails, the code after it never runs.

### Is a generator faster than a list?
Often slightly slower per item, but it starts at once and needs almost no memory. If the loop stops early, it wins, because the rest is never made.

### What happens if you use a generator twice?
The second time it is empty, without an error. Typical bug: `any(gen)` and then a loop over `gen`, where the first values are missing.

## Traps
- `len(generator)` and `generator[0]` do not exist.
- Returning a generator from inside `with open(...)`: the file is closed when somebody reads.
- `groupby` without sorting.
- An error in a generator shows up where it is **used**, not where it was created.

## Lead angle
For log analysis after a load test, one generator pipeline replaces a tool that dies at 2 GB. It is easy to test too: each stage gets a short list and gives a list.
