---
title: Object-oriented Python
priority: 1
jd: Python, OOP and design patterns, Automation framework design
---
## Keywords to say
encapsulation, inheritance, polymorphism, abstraction · duck typing · composition over inheritance · `classmethod` as second constructor · `property` · MRO, C3 order, `super()` · abstract base class or `Protocol` · dataclass · `__slots__` · special methods

## 30-second answer
Python has classes with multiple inheritance, but relies on **duck typing**: what counts is which methods an object has, not its type. I use inheritance only for a real "is a" relation and **composition** otherwise, for example a page object that **has** a header component. An abstract base class or a `Protocol` describes an interface. Data without much behaviour becomes a `dataclass`. Special methods such as `__eq__`, `__len__` and `__enter__` let my objects work with the language itself.

## Learn
### The four principles, with a test framework
| Principle | Example |
|---|---|
| Encapsulation | The page object hides its locators and offers `login(user)` |
| Abstraction | `Browser` promises `open` and `click`, not how |
| Inheritance | `AdminUser` is a `User` |
| Polymorphism | The same test runs with a local and with a remote browser |

### One class with the usual parts
{{code: oop.py#account}}

### Interface: abstract class or protocol
{{code: oop.py#interface}}

An **abstract class** must be inherited, and creating an incomplete child fails. A **protocol** needs no inheritance: whatever has the right methods fits, and a type checker verifies it.

### Order of methods (MRO)
With several parents Python searches in the order of `Class.__mro__` (C3): children before parents, parents from left to right, each once. `super()` means **the next one in this order**, not simply "my parent".

{{code: oop.py#mro}}

### Dataclass
{{code: oop.py#dataclass}}

## Interview questions
### What is `self`?
The instance on which the method was called. `obj.f(1)` is `Class.f(obj, 1)`. It is a normal parameter, only the name is a convention.

### Instance, class and static method?
An instance method gets the object. A **class method** gets the class, and is the usual second constructor: `Config.from_file(path)`. A **static method** gets neither, it is a function that belongs to the subject.

### Class variable or instance variable?
A class variable is shared by all objects. A mutable one, `items = []` in the class body, is a classic bug: all instances fill the same list.

### Does Python have private attributes?
By agreement. `_name` means "internal". `__name` is renamed to `_Class__name` to avoid clashes in subclasses. It is not a protection.

### `__new__` or `__init__`?
`__new__` creates the object, `__init__` fills it. `__new__` is needed for subclasses of immutable types, or for a singleton.

### How do you write a singleton, and should you?
Simplest: a module with one object, because modules are loaded once. Or `lru_cache` on a function without arguments. In tests a singleton is a problem, because state survives. A session fixture is better.

### Overloading and overriding?
Overriding: a child replaces a method. Overloading by parameter types does not exist: the last definition wins. Use default values, or `functools.singledispatch`.

### What is the diamond problem?
D inherits from B and C, which both inherit from A. The MRO makes sure that A is visited once and after B and C. It works if every class calls `super()`.

### `__str__` or `__repr__`?
`__repr__` is for developers and should be unambiguous. It appears in lists, in the debugger and in pytest failures. `__str__` is for users, and falls back to `__repr__`.

### If you define `__eq__`, what else?
`__hash__` becomes `None`, so objects cannot be dict keys. Equal objects need equal hashes. A `frozen=True` dataclass does both.

### What are `__slots__`?
A fixed list of attributes and no `__dict__` per object. It saves memory with millions of objects, and it finds typing mistakes in attribute names.

### What is a metaclass?
The class of a class. It can change classes while they are created, as in some ORMs. Normally `__init_subclass__` or a class decorator is enough, for example to register all checks of a plugin.

### Which design patterns does your framework use?
Page object, factory for the driver, strategy for environments, builder for test data, decorator for retry, singleton or fixture for the configuration. Say why, not only the name.

## Traps
- Deep inheritance: `BasePage`, `BaseWebPage`, `BaseLoggedInPage`. Nobody knows where a method comes from.
- Forgetting `super().__init__()`.
- A dataclass with `items: list = []` is refused. Use `field(default_factory=list)`.
- `type(x) == User` ignores subclasses. Use `isinstance`.

## Lead angle
In a code review of a framework I look at the base class first. If it has 60 methods, everything depends on it. I split it into components, such as waits, API client and reports, that are handed in as fixtures. New people then understand a test from its parameters.
