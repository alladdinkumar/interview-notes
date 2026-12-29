---
title: Core: types, names and copies
priority: 1
jd: Python
---
## Keywords to say
names point to objects · mutable and immutable · `==` value, `is` identity · shallow and deep copy · hashable · dict is a hash table that keeps insertion order · truthy and falsy · comprehension · unpacking · dynamic but strong typing

## 30-second answer
In Python a variable is a **name that points to an object**. Assignment never copies. Objects are either **mutable**, like list, dict and set, or **immutable**, like int, str and tuple. Most surprises come from this: two names for one list, a default argument that remembers, a shallow copy that shares its inner lists. `==` compares values, `is` asks whether it is the same object, so I use `is` only for `None`. Typing is dynamic, because types belong to objects, and strong, because `"1" + 1` is an error.

## Learn
### The built-in containers
| Type | Order | Changeable | Search | Typical use |
|---|---|---|---|---|
| `list` | yes | yes | O(n) | sequence, append at the end O(1) |
| `tuple` | yes | no | O(n) | fixed record, key of a dict |
| `set` | no | yes | O(1) | unique values, membership |
| `frozenset` | no | no | O(1) | a set as a key |
| `dict` | insertion order | yes | O(1) | key to value |
| `deque` | yes | yes | O(n) | O(1) at both ends |

### Names, not boxes
```python
a = [1, 2]
b = a           # a second name for the same list
b.append(3)     # a is [1, 2, 3] too
b = b + [4]     # a NEW list, a stays [1, 2, 3]
```
`b += [4]` is different again: for a list it changes the object in place.

### Copies
{{code: core.py#copies}}

### How a dict works
A dict is a **hash table**. `hash(key)` leads to a slot in an index table, and the index points into a compact array of entries, which is why order is kept. On a collision it probes further slots. When the table gets about two thirds full, it grows. So lookup is O(1) on average. A key must be **hashable**: its hash must not change, and equal objects must have equal hashes.

### Useful syntax
{{code: core.py#syntax}}

### Versions worth knowing
| Version | News |
|---|---|
| 3.10 | `match`, `X \| Y` types, better error messages |
| 3.11 | much faster, exception groups, `TaskGroup`, `tomllib` |
| 3.12 | cleaner f-strings, `type` statement |
| 3.13 | new interactive shell, first builds without the GIL |
| 3.14 | free-threaded builds supported, annotations evaluated late, template strings |
| 3.15 | `lazy import`, `frozendict`, UTF-8 as the default encoding |

## Interview questions
### What is the difference between a list and a tuple?
A list can change, a tuple cannot. So a tuple can be a dict key if everything in it is hashable, and it is slightly smaller. The meaning differs too: a list is many things of one kind, a tuple is one record with fields.

### Is a tuple really immutable?
The tuple itself, yes: its references are fixed. But an object inside can change: `t = ([],); t[0].append(1)` works. Such a tuple is not hashable.

### `==` or `is`?
`==` calls `__eq__` and compares values. `is` compares identity. Small integers and some strings are shared by CPython, so `is` sometimes seems to work and then fails in production. Use it for `None` and other single objects.

### Shallow or deep copy?
A shallow copy makes a new outer container with the **same** inner objects. `copy.deepcopy` copies everything below as well, handles cycles, and is slow. For test data I prefer a function that builds fresh data.

### Is Python call by value or by reference?
Neither. The function gets a new **name for the same object** ("call by sharing"). Changing a passed list is visible outside, assigning a new list to the parameter is not.

### Why are strings immutable?
They can be dict keys, be shared safely, and their hash can be stored. The price: adding in a loop copies each time, so use `"".join(parts)`.

### What is falsy?
`None`, `False`, `0`, `0.0`, `""`, and empty containers. So `if not value:` treats 0 and "missing" the same. Write `if value is None:` when 0 is allowed.

### Is Python compiled or interpreted?
Both. The source is compiled to bytecode (`.pyc`), and a virtual machine runs it. Newer versions specialise hot bytecode while running and contain an experimental JIT.

### What does `*` do in a call and in an assignment?
In a call it unpacks a sequence into arguments, `**` a mapping. In an assignment, `first, *rest = items` collects the remaining ones.

### What is the difference between `sort` and `sorted`?
`list.sort` changes the list and returns `None`. `sorted` takes any iterable and returns a new list. Both are stable.

### How do you remove duplicates and keep the order?
`list(dict.fromkeys(items))`.

### Why is `0.1 + 0.2 != 0.3`?
Floats are binary fractions, and 0.1 has no exact binary form. Compare with `math.isclose` or `pytest.approx`. For money use `Decimal` built from strings, or whole cents.

## Traps
- `[[0] * 3] * 3`: three times the **same** row.
- Changing a list or dict while looping over it.
- `x = my_list.sort()` gives `None`.
- `if value:` when 0 or `""` is a valid value.
- `isinstance(True, int)` is `True`. Check for `bool` first in a JSON validator.

## Lead angle
Shared mutable state is the most common reason why tests influence each other: a module-level dict of test data that one test changes. In reviews I look for global containers, and I ask for factory functions or fixtures that return fresh data.
