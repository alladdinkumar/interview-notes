---
title: SOLID
priority: 1
jd: OOP and design patterns, Automation framework design
---
## Keywords to say
single responsibility: one reason to change · open for extension, closed for modification · Liskov: replaceable without surprise · interface segregation: small interfaces · dependency inversion: depend on abstractions, pass in from outside · cohesion, coupling · square and rectangle · DRY, KISS, YAGNI

## 30-second answer
Five rules for code that is easy to change. **S**: a class has one reason to change. **O**: new behaviour through a new class, not a new `if` in the old one. **L**: a derived class keeps the promises of its base. **I**: many small interfaces rather than a large one. **D**: business logic knows only interfaces, and concrete parts come in **from outside**. For me as a tester D is the most important: only then can I replace database, clock and network in a test. But they are guidelines. Splitting everything for its own sake makes code worse.

## Learn
### Before and after
{{code: solid.cpp#before}}

{{code: solid.cpp#after}}

### In a test framework
| Letter | Bad | Good |
|---|---|---|
| S | page object that also writes reports and reads the database | page object only operates the page |
| O | `if (browser == "chrome") … else if` in twenty places | one driver factory |
| L | `AdminPage` throws on `logout()` | everything a page promises works everywhere |
| I | `IPage` with 40 methods | `Searchable`, `Sortable` |
| D | test creates `ChromeDriver` itself | test receives a driver |

## Interview questions
### Explain single responsibility with an example of a violation.
A class `Invoice` that calculates, prints and saves. Tax law, layout and database change for different reasons and by different people. So three classes. "One thing" means: one reason to change, not one method.

### How do you apply open-closed in practice?
Look for a `switch` over types that grows with each request. Replace it by an interface with one class per case. If the cases never change, leave the `switch`.

### What is the square-rectangle problem?
Mathematically a square is a rectangle. But a rectangle promises that width and height can be set independently, and the square breaks this. Code that works with rectangles gives wrong results. Solution: common interface `Shape` with `area()`, no inheritance between the two.

### How do you recognise a violation of Liskov?
Overridden method that throws "not supported", does nothing, demands more or delivers less than the base. Or callers that check the type with `dynamic_cast`.

### What is the difference between dependency inversion and dependency injection?
Inversion is the **principle**: depend on the abstraction. Injection is a **technique**: hand over the object, usually in the constructor. Containers such as Spring only automate this.

### Which rule do you break most often, and why?
Honest answer: interfaces with one implementation I leave out at first. I add one when the second comes or a test needs it.

### How do you test whether a class follows these rules?
Try a unit test. If I need five prepared objects or a network, responsibility or dependencies are wrong. Difficulty in testing is the best signal.

### What do cohesion and coupling mean?
Cohesion: things in a class belong together (high is good). Coupling: how much classes know about each other (low is good). SOLID aims at both.

### Do the rules cost performance?
A virtual call costs about a nanosecond and may prevent inlining. Irrelevant for business logic, relevant in an inner loop with billions of rounds. There use templates.

### DRY can be harmful. When?
If two pieces look the same by chance but change for different reasons. The joint function then receives more and more switches. In tests I accept some repetition, since each test should be readable alone.

## Traps
- Reciting the five names without an example of your own.
- An interface for every class.
- Calling everything "manager": a sign of missing responsibility.

## Lead angle
In reviews I do not say "this violates SRP" but "if the report format changes, we must touch the login test. Can we separate that?" Reason instead of rule: people learn from it and do not feel corrected.
