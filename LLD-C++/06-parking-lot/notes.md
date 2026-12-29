---
title: Parking lot
priority: 1
jd: OOP and design patterns, C / C++
---
## Keywords to say
lot, floor, spot, vehicle, ticket · spot by size · smallest free spot that fits · fee behind an interface · check and occupy in one step · set of free spots per size · display by observer · several gates · lost ticket · invariant: free + occupied = all

## 30-second answer
Classes: **ParkingLot** owns the **spots**, a **Ticket** refers to spot and entry time, and the **fee rule** lies behind an interface as it changes most often. For each size I keep a sorted set of free spots, so that finding takes O(log n) and does not run through all. A vehicle takes the smallest fitting size that has something free. Finding and occupying happen **under one lock**, otherwise two gates give out the same spot. The clock comes from outside, so I can test a stay of ten hours in a microsecond.

## Learn
### Questions at the beginning
Several floors? Which sizes? May a motorcycle use a car spot? Several entrances? Fee by the hour, per day, with a limit? Reservation, charging points?

### Draw it
{{diagram: parking}}

### The code
{{code: parking.cpp#types}}

{{code: parking.cpp#lot}}

## Interview questions
### Which classes do you define?
`ParkingLot`, `Spot`, `Vehicle` (or only its size), `Ticket`, `FeeRule`. Then `Floor` and `Gate` if the task needs them. A class per vehicle type only if they **behave** differently, otherwise an enum is enough.

### How do you find a free spot quickly?
Per size a `std::set` with free spots sorted by floor and distance from the entrance. The first is the best. With 10,000 spots no loop.

### How do you handle different sizes?
Order of sizes: motorcycle < car < truck. Search from the own size upwards. Clarify whether cars may use truck spots, or whether these stay reserved.

### How do you calculate fees flexibly?
Strategy: `FeeRule` with `fee(minutes, size)`. Hourly, daily maximum, night rate, all are own classes or are combined. The lot does not know them.

### Two cars arrive at the same time at two gates. What happens?
The mutex protects find and occupy together. With separate locks per size or floor if it were ever a problem. A gate every few seconds is not one.

### How do you distribute it over several servers?
Spots in a database, occupying with a condition: `UPDATE … SET ticket = ? WHERE id = ? AND ticket IS NULL`. If no row was changed, take the next.

### How does the display at the entrance get its number?
Observer or simply a query `free(size)`. The number may be slightly old, the barrier decides.

### Lost ticket?
Search by number plate, otherwise a fixed fee. Shows that you also think about the exception.

### Which tests do you write?
Fee at the borders: 0, 59, 60, 61 minutes, daily maximum, over midnight. Lot full, larger spot used if the own size is full, truck does not get a car spot. Ticket used twice. Then 8 threads, 100 spots, 800 cars: never more than 100 inside, no spot double.

### How would you extend it with charging points?
Property of the spot, own fee rule that adds energy. Existing classes stay unchanged: the proof of open-closed.

## Traps
- Classes `Car`, `Bike`, `Truck` without any different behaviour.
- `std::time(nullptr)` directly in the calculation.
- Lock only around occupying.

## Lead angle
State the invariant at the end and check it after every random step in the test: free plus occupied equals all, and each ticket belongs to exactly one spot. So you have tested the design and not only examples.
