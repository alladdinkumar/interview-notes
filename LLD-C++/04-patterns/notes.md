---
title: Design patterns
priority: 1
jd: OOP and design patterns, Automation framework design
---
## Keywords to say
creational: factory, builder, singleton · structural: adapter, decorator, facade, proxy, composite · behavioural: strategy, observer, command, state, template method, chain · problem first, then name · in testing: page object, factory for drivers, builder for data · C++: often a lambda is enough

## 30-second answer
A pattern is a proven solution with a name, so that a team can talk about it quickly. I know them by their **problem**. Creation depends on a value: **factory**. Many optional parameters: **builder**. Behaviour is exchangeable: **strategy**. Others must be informed: **observer**. Additional behaviour around an object: **decorator**. A foreign interface does not fit: **adapter**. In test frameworks I use factory (driver), builder (test data), strategy (waiting, environment), and decorator (logging, retry) every day. **Singleton** I avoid, since it makes tests depend on each other.

## Learn
### Which pattern for which problem?
| Problem | Pattern | In test automation |
|---|---|---|
| Kind of object known only at run time | Factory | driver by browser name |
| Many optional parameters | Builder | `UserBuilder().admin().build()` |
| Exactly one instance | Singleton | better: pass it in |
| Foreign interface does not fit | Adapter | same interface for Selenium and Appium |
| Additional behaviour | Decorator | retry, logging around the client |
| Simple entrance to something complicated | Facade | `shop.buy("lamp")` |
| Access under control | Proxy | element found only on use |
| Tree of the same kind | Composite | suite contains tests and suites |
| Behaviour exchangeable | Strategy | way of waiting, comparison |
| Inform others | Observer | listener for reports |
| Undo, queue | Command | recorded steps |
| Behaviour depends on the state | State | vending machine |
| Fixed order, steps vary | Template method | `setup → test → teardown` |

### Creation
{{code: creation.cpp#factory}}

{{code: creation.cpp#builder}}

{{code: creation.cpp#singleton}}

### Structure
{{code: structure.cpp#decorator}}

{{code: structure.cpp#adapter}}

{{code: structure.cpp#composite}}

### Behaviour
{{code: behaviour.cpp#strategy}}

{{code: behaviour.cpp#observer}}

{{code: behaviour.cpp#command}}

## Interview questions
### Factory method or abstract factory?
Factory method creates **one** product by type. Abstract factory creates a **family** that fits together, for example button and window for Windows or Mac.

### How do you write a thread-safe singleton in C++?
Local `static` variable (Meyers singleton): since C++11 initialised exactly once, even with several threads.

### Why is singleton often considered harmful?
Hidden dependency, global state, tests influence each other, order at the end of the program. Alternative: create once in `main` and pass on.

### What problem does the builder solve?
Constructors with eight parameters, of which nobody knows the order. In tests it also gives sensible defaults: a test names only what matters to it.

### Decorator or inheritance?
With inheritance, retry + logging + cache in all combinations needs eight classes. Decorators are combined at run time, each does one thing.

### Adapter, decorator, facade, proxy: what is the difference?
Adapter: **other** interface. Decorator: same interface, **more** behaviour. Facade: **simpler** interface for several classes. Proxy: same interface, **controls access**.

### Strategy or state?
Same structure. With strategy the caller chooses. With state the object changes itself, depending on what happens.

### What are the pitfalls of the observer?
Observers already destroyed (use `weak_ptr` or sign off), changes to the list during notification, slow observers block, order not defined, endless loops.

### How do you implement undo and redo?
Command with `execute` and `undo`, two stacks. A new command empties the redo stack.

### Which patterns are in a good UI framework?
Page object, factory for drivers, builder for data, strategy for environments, facade for flows, observer for reports. And equally important: say which you left out on purpose.

### Which patterns has modern C++ made simpler?
Strategy and command: `std::function` or a lambda. Visitor: `std::variant` with `std::visit`. Iterator: ranges.

## Traps
- Pattern first, problem afterwards.
- "I use singleton for the driver": then nothing runs in parallel.
- Explaining the diagram from the book instead of your own use.

## Lead angle
When asked "which pattern did you use?", answer in the form: problem, pattern, benefit **with a number**. "Every test created users by hand. With a builder the preparation went from 15 lines to 1, and a new mandatory field cost one change instead of 200."
