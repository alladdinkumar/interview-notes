---
title: How to run the class design round
priority: 1
jd: OOP and design patterns, C / C++
---
## Keywords to say
clarify, limit the scope · nouns become classes, verbs methods · who owns whom? · interface where something will change · one scenario from start to end · composition before inheritance · invariants · thread safety · inject clock and random · tests at the end

## 30-second answer
I first ask what must work and what may be left out. Then I look for the **nouns** (classes) and **verbs** (methods), draw the classes with their relations and say **who owns whom**. An interface comes only where the task will vary, for example prices or strategies. Then I write the core first: the one scenario that must run. After that: errors, several threads, extension. I finish with some tests, and for these I pass in **clock and random numbers from outside**. As a tester that is my strength: I state the invariants of the design and show how I would prove them.

## Learn
### Plan for 45 to 60 minutes
| Minutes | Step | You say |
|---|---|---|
| 0 to 5 | Clarify | "Several floors? Several threads? Payment too, or left out?" |
| 5 to 10 | Classes | "The nouns are lot, floor, spot, vehicle, ticket." |
| 10 to 15 | Diagram | "The lot owns the spots, the ticket only refers to one." |
| 15 to 40 | Code | "First park and leave. Prices behind an interface." |
| 40 to 50 | Threads, errors | "Two cars, one spot: this step must be atomic." |
| 50 to 60 | Tests, extension | "These invariants always hold …" |

### Template for the drawing
{{diagram: template}}

### The order of writing
Values, then interface, then service, then the proof. This small example has all the parts that come up in every task.

{{code: skeleton.cpp#values}}

{{code: skeleton.cpp#service}}

{{code: skeleton.cpp#proof}}

## Interview questions
### How do you find the classes?
Underline nouns in the task. Remove what is only a property (colour) or outside the scope. A class should have data **and** behaviour, or be a pure value.

### When do you need an interface?
When there are two implementations already, or the interviewer mentions "later also …", or a test needs a replacement. Otherwise not. Interfaces "just in case" cost time and make reading harder.

### How do you decide between inheritance and composition?
Inheritance only for a true "is a" with common behaviour that can be replaced. Composition for everything else: easier to change, to combine and to test.

### `unique_ptr`, `shared_ptr` or a reference in the design?
`unique_ptr`: I own it. Reference or raw pointer: I use it, somebody else owns it. `shared_ptr`: really several owners, seldom.

### How do you treat errors?
Expected ones as a return value (`std::optional`, or `std::expected` in C++23), for example "lot full". Exceptions for broken preconditions. Say which you choose, and stay with it.

### What do you say about threads?
Name the shared state, one lock per object first, then finer if measured. Show the step that must be atomic: check **and** change.

### What if time runs out?
Core that runs plus a list of what is missing is better than everything half done. Say it before the end, not after.

### What is expected of an SDET here?
Clean, testable code: small functions, dependencies from outside, no hidden time, and good test cases without being asked.

### Which tasks come most often?
Parking lot, LRU cache, elevator, Splitwise, ticket booking, rate limiter, logger, vending machine, tic-tac-toe. All are in this folder.

## Traps
- Twenty classes on the board and no line that runs.
- Getters and setters for everything: that is data, not design.
- Singletons that make testing impossible.

## Lead angle
After the design say: "Three invariants must always hold." It turns a coding round into a conversation about quality, and there you know more than most.
