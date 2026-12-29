---
title: UML for interviews
priority: 2
jd: OOP and design patterns
---
## Keywords to say
class: name, fields, methods · + public, - private, # protected · inherits: hollow triangle · implements: dashed · composition: filled diamond, lives and dies with it · aggregation: hollow diamond · association, multiplicity 1..* · sequence: time from top to bottom · state diagram

## 30-second answer
In an interview I need three drawings. The **class diagram** shows structure: who inherits, who owns, who uses. The **sequence diagram** shows one scenario over time, and it is the best at revealing missing methods. The **state diagram** shows what is permitted when, for example for an order. The most important distinction: **composition** (filled diamond) means the part dies with the whole, **aggregation** (hollow) means it lives on. I draw only what explains the decision, not every getter.

## Learn
### All relations in one picture
{{diagram: relations}}

| Line | Meaning | In C++ |
|---|---|---|
| hollow triangle, solid | inherits | `class Car : public Vehicle` |
| hollow triangle, dashed | implements | class derives from a purely virtual one |
| filled diamond | owns, same lifetime | member, `unique_ptr`, `vector<Spot>` |
| hollow diamond | has, but does not own | pointer, reference |
| arrow | knows, uses | parameter, reference |

### Sequence diagram as text
Draws quickly in any editor, also without a tool:

```
Driver        Gate          ParkingLot       Spot
  |--enter()--->|                |              |
  |             |--park(car)---->|              |
  |             |                |--occupy()--->|
  |             |                |<---- ok -----|
  |             |<---ticket 17---|              |
  |<--opens-----|                |              |
```

### State diagram as a table
| State | Event | Next |
|---|---|---|
| Created | paid | Paid |
| Created | cancel | Cancelled |
| Paid | ship | Shipped |
| Shipped | cancel | **not permitted** |

As a tester I love this table: each cell is a test case, the empty ones as well.

{{code: relations.cpp#relations}}

## Interview questions
### What is the difference between aggregation and composition?
Lifetime. A lot without floors makes no sense: composition. Drivers continue to exist if the company is dissolved: aggregation. In C++: value or `unique_ptr` against a reference.

### Association or dependency?
Association: holds the other permanently (member). Dependency: uses it briefly (parameter, local variable), dashed arrow.

### What does 1..* mean?
Multiplicity: at least one, any number. `0..1` optional, `*` any number. It leads directly to the type: value, `optional`, `vector`.

### What does a sequence diagram show that a class diagram does not?
Order, who calls whom, where waiting occurs. Draw it for the main case and the most important error.

### Which other diagrams do you know?
Activity (procedures), use case (who wants what), component, deployment (what runs where). For system design the C4 model is usual: context, container, component, code.

### How do you use UML in everyday work?
As a sketch in the discussion, or as text in the repository (Mermaid, PlantUML), so that it is reviewed together with the code. Complete diagrams of the entire code become outdated at once.

### How do you derive tests from a state diagram?
Every state reached, every permitted transition once, every forbidden one tried, then pairs of transitions. Plus: the same event twice.

## Traps
- Diamond at the wrong end: it belongs to the **whole**.
- Arrow of inheritance drawn from the base to the derived class. It points to the base.
- Ten minutes of drawing without a method that does something.

## Lead angle
In requirement reviews I draw the state table together with the product owner. In half an hour it reveals more open questions than any reading, long before the first line of code.
