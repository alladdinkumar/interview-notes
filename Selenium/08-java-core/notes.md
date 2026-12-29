---
title: Core Java for test engineers
priority: 1
jd: Java, OOP and design patterns
---
## Keywords to say
JVM, JRE, JDK · `==` identity, `equals` value · `equals` and `hashCode` together · String is immutable, `StringBuilder` · HashMap: buckets, list, tree from 8 · checked and unchecked exceptions · interface or abstract class · generics · streams · `final`, `finally` · `synchronized`, `volatile`, `ConcurrentHashMap` · records

## 30-second answer
Java is compiled to **bytecode**, which the JVM runs and compiles further while running. The questions for test engineers are nearly always the same: `==` compares references and `equals` values, and whoever overrides `equals` must override `hashCode`, or a HashMap does not find the object. Strings are immutable, so I build long ones with `StringBuilder`. Checked exceptions must be declared or handled, runtime exceptions not. I choose the collection by its use: `ArrayList` for lists, `HashMap` for lookup, `LinkedHashMap` when order matters, `ConcurrentHashMap` with several threads.

## Learn
### The classics in one program
{{code: JavaCore.java#core}}

### Collections
| Type | Order | Null | Cost |
|---|---|---|---|
| `ArrayList` | index | yes | get O(1), insert in the middle O(n) |
| `LinkedList` | index | yes | rarely the better choice |
| `HashSet`, `HashMap` | none | one null key | O(1) on average |
| `LinkedHashMap` | insertion | yes | O(1) |
| `TreeMap` | sorted | no null key | O(log n) |
| `ConcurrentHashMap` | none | no | thread-safe |

### Java next to Python
| Python | Java |
|---|---|
| `[x for x in a if x > 1]` | `a.stream().filter(x -> x > 1).toList()` |
| `with open(...)` | `try (var in = ...)` |
| `@dataclass(frozen=True)` | `record User(String name) {}` |
| `None` | `null`, `Optional` as a return type |
| `is` / `==` | `==` / `equals` |
| duck typing | interfaces |

## Interview questions
### JDK, JRE, JVM?
The JVM runs bytecode. The JRE is the JVM plus the standard library. The JDK adds the compiler and tools.

### Why is String immutable?
Safe as a key and between threads, literals can be shared in the **string pool**, and the hash can be stored. `new String("a") == "a"` is false, `equals` is true.

### `String`, `StringBuilder`, `StringBuffer`?
The first cannot be changed. The builder can, and is fast. The buffer is the old, synchronised version.

### How does a HashMap work?
`hashCode` gives the bucket, `equals` finds the key in it. Several keys in one bucket form a list, and from 8 entries, in a table of at least 64, a tree. The table doubles at 75% load.

### What happens if you override `equals` but not `hashCode`?
Equal objects land in different buckets. `map.get(equalKey)` returns null, and a `HashSet` holds duplicates.

### Checked or unchecked exceptions?
Checked, such as `IOException`: the compiler demands handling or `throws`. Unchecked, subclasses of `RuntimeException`: programming errors such as `NullPointerException`. All Selenium exceptions are unchecked.

### `final`, `finally`, `finalize`?
`final`: a variable, method or class that cannot be changed, overridden or extended. `finally`: a block that always runs. `finalize`: an old method for cleanup, deprecated, do not use it.

### `throw` or `throws`?
`throw` raises one exception now. `throws` in the signature says which ones may come.

### Interface or abstract class?
An interface is a contract, and a class can implement many. It can have default methods, but no state. An abstract class can have fields and constructors, and only one can be extended. In Selenium, `WebDriver` is an interface, therefore `WebDriver driver = new ChromeDriver()` works for all browsers.

### Overloading or overriding?
Overloading: same name, other parameters, decided by the compiler. Overriding: a subclass replaces a method, decided at run time.

### What does `static` mean?
It belongs to the class, not to an object. A `static WebDriver` is the classic reason why parallel tests disturb each other. Use `ThreadLocal<WebDriver>`.

### `Comparable` or `Comparator`?
`Comparable`: the natural order, inside the class. `Comparator`: any other order, outside: `Comparator.comparing(User::age).thenComparing(User::name)`.

### `synchronized` or `volatile`?
`volatile`: all threads see the latest value, but `count++` is still not safe. `synchronized`: only one thread at a time in the block, and it also makes changes visible. For counters use `AtomicInteger`.

### What are streams?
A pipeline over data: source, intermediate steps such as `filter` and `map` (lazy), one final step such as `toList` or `count`. A stream can be used once.

### How does garbage collection work?
Objects that cannot be reached from the roots (stacks, static fields) are removed. Young objects are collected often, old ones rarely. G1 is the default, ZGC has very short pauses. A leak is still possible: a static collection that grows.

### Which newer features do you use?
`var` (10), text blocks (15), records and `instanceof` patterns (16), pattern `switch` and **virtual threads** (21). 21 and 25 are long-term versions.

## Traps
- `Integer a = 127, b = 127`: `a == b` is true. With 128 it is false, because only −128 to 127 are cached.
- `list.remove(1)` removes at the **index** 1, `list.remove(Integer.valueOf(1))` the value.
- Changing a list in a for-each loop: `ConcurrentModificationException`. Use `removeIf`.
- `Arrays.asList` has a fixed size, `List.of` cannot be changed.

## Lead angle
If your daily language is Python and the role asks for Java, say so directly, then show that you read Java fluently: explain this page and one TestNG class. Leads are asked to **review** Java, not to win a syntax contest.
