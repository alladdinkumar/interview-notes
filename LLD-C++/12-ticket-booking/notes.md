---
title: Ticket booking
priority: 2
jd: OOP and design patterns, SQL / databases
---
## Keywords to say
show, seat, hold, booking · states: free, held until, sold · hold expires by time · all seats or none · check and change in one step · unique constraint, optimistic version · payment after the hold · late payment: check again · fairness, bots

## 30-second answer
Classes: **Show** with its seats, **Hold** and **Booking**. A seat is free, held until a time, or sold. Selection makes a **hold** for some minutes, so that payment does not take place under a lock. A hold concerns **all seats or none**. Expiry needs no timer: whoever looks at a seat compares the time. On confirmation I check **again** whether the hold is still valid, since payment can take too long. In the database a unique constraint on show and seat gives final protection against double selling.

## Learn
### Draw it
{{diagram: booking}}

### The code
{{code: booking.cpp#show}}

### The same in the database
```sql
-- not run here: needs PostgreSQL
UPDATE seats SET holder = :user, held_until = now() + interval '5 minutes'
WHERE show_id = :show AND seat = ANY(:seats) AND sold = false AND held_until < now();
-- number of changed rows <> number of wanted seats: ROLLBACK
```

## Interview questions
### Which classes do you define?
`Movie`, `Theatre`, `Show` (film + hall + time), `Seat`, `Hold`, `Booking`, `Payment`. The core is only show, seat and hold. Say that you concentrate on these.

### How do you prevent two users from getting the same seat?
Check and hold in one atomic step: a lock per **show** in the program, condition in the `UPDATE` or `SELECT … FOR UPDATE` in the database. In addition the unique constraint.

### How do holds with an expiry work?
Field `held_until`. Expired counts as free, checked on access. A clearing job is only for tidiness and display.

### Payment arrives after the hold has expired. What do you do?
If the seats are still free: book. If not: refund automatically and tell the user. Never sell twice. That case is asked almost always.

### Pessimistic or optimistic lock?
Pessimistic (`FOR UPDATE`): with much competition for the same seats. Optimistic (version number): with little, retry on a conflict. With a big concert neither helps alone, there you need a waiting room.

### Deadlock with several seats?
User 1 locks A then B, user 2 B then A. Always lock in the same order (sorted), or one lock per show.

### How do you handle the "last seat gap" rule?
Rule as a strategy when choosing: no single free seat left between two occupied ones. Exchangeable, and can be switched off shortly before the start.

### How would you test it?
100 threads want the same two seats: exactly one succeeds, and never only one of the two seats. Expiry exactly at the limit. Confirm twice. Payment late, with and without a new holder. Invariant: sold + held + free = all, no seat in two bookings. Load: opening of sales as a spike.

### How do you scale to many shows?
Shows are independent, so divide by show. A single very popular one remains on one server and gets the waiting room.

## Traps
- Holding a database lock during payment.
- Seats held one by one: two users each get half.
- Trusting the display in the browser.

## Lead angle
The interesting number is not throughput but **fairness**: how many people reached payment and then lost the seat? Propose it as a metric. It shows that you think of the customer.
