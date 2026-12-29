---
title: Elevator
priority: 2
jd: OOP and design patterns
---
## Keywords to say
request: outside (floor + direction), inside (floor) · state: up, down, idle · LOOK: continue in one direction as long as there are requests · dispatcher with a cost function · step simulation · doors, overload, fire · no starvation · strategy

## 30-second answer
Classes: **Elevator** with floor, direction and stops, **Dispatcher**, which chooses the car, and **Request**. An elevator works by the **LOOK** method: it continues in one direction as long as there are stops there, and then turns. This is fair and avoids going back and forth. The dispatcher calculates for each car how long it would take to arrive, and chooses the smallest **cost**. This calculation is a strategy, for example different in the morning. I write it as a **simulation in steps**, so every situation can be tested without waiting.

## Learn
### Draw it
{{diagram: elevator}}

### The code
{{code: elevator.cpp#elevator}}

{{code: elevator.cpp#dispatcher}}

## Interview questions
### Which classes do you define?
`Elevator`, `Dispatcher` (or `Building`), `Request`, `Direction`. Doors and motor only if they matter for the task.

### Which states does an elevator have?
Idle, moving up, moving down, doors open, out of order. Forbidden: moving with open doors. That is the most important invariant.

### Why not in the order of the requests?
First come, first served goes back and forth: 1 → 10 → 2 → 9. LOOK takes 2 and 9 on the way.

### SCAN or LOOK?
SCAN always goes to the end of the building. LOOK turns at the last request. The names come from hard disks, where the same problem exists.

### How does the dispatcher choose?
Cost: distance if the car is coming towards me in the right direction, otherwise the way to its turning point and back. Plus a surcharge per stop. More modern: enter the destination outside, and people with the same destination are grouped.

### Can a request starve?
Not with LOOK, since every direction ends at some point. With "always the nearest first" yes.

### What do you do in the morning, when all come in at the bottom?
Other strategy: idle cars return to the ground floor. At noon distribute them over the building.

### How would you handle a failure of one car?
Remove it from the choice and distribute its outside requests again. Inside requests are lost, people need help.

### How would you test it?
Simulation with random requests: every request is served, in a limited number of steps. Never moves with open doors, never leaves the building, no person further away from the destination than necessary. Compare average and **longest** waiting time of two strategies with the same input.

## Traps
- Starting with threads per elevator. A loop with steps is simpler and testable.
- Forgetting the direction of the outside button.
- Only one car, when several were asked for.

## Lead angle
This is a performance topic in disguise: throughput against waiting time, average against worst case. Say that you would measure both strategies with recorded traffic, and give p95 of the waiting time as the criterion.
