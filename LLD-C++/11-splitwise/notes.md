---
title: Splitwise
priority: 2
jd: OOP and design patterns
---
## Keywords to say
expense, split, balance · equal, exact, per cent as strategy · integers in the smallest unit, remainder distributed · sum of all balances = 0 · net per person · simplify: largest debtor pays largest creditor · at most n − 1 payments · history is only added to

## 30-second answer
An **Expense** has a payer, an amount and shares. How the shares arise is a **strategy**: equal, exact, or per cent. I keep one **balance per person**: what they paid minus what they owe. The sum of all balances is **always zero**, which is my invariant. To settle, the person with the largest debt pays the person with the largest credit, and so on. That needs **at most n − 1 payments**. I calculate in whole cents or paise and give the remainder of a division to the first ones, so that nothing is lost.

## Learn
### Draw it
{{diagram: splitwise}}

### The code
{{code: splitwise.cpp#split}}

{{code: splitwise.cpp#ledger}}

## Interview questions
### Which classes do you define?
`User`, `Expense`, `Split` (interface or function), `Group`, `Ledger` with the balances. "Who owes whom" is **calculated**, not stored.

### How do you split 100 among three without losing a cent?
34, 33, 33: whole-number division, and the remainder goes one each to the first ones. Test: sum of shares = amount.

### How do you support equal, exact and per cent?
Function that turns amount and participants into shares. It also checks its rules: exact shares must match the amount, percentages must add up to 100.

### How do you simplify debts?
Calculate the net per person, two heaps: largest creditor and largest debtor. The smaller amount flows, one of the two is then finished. So at most n − 1 steps.

### Is that the minimum number of payments?
Not always. The true minimum is NP-hard (find groups that add up to zero). In practice the simple method is sufficient. Say this, it is a favourite follow-up question.

### How do you store it?
Tables: users, groups, expenses, shares. Balance as a sum, or in addition as a stored value updated in the same transaction. Deleting an expense = counter-entry.

### Two people enter something at the same time. What happens?
Adding is no conflict. Editing the same expense: version number and "changed in the meantime" (optimistic locking).

### Several currencies?
Balance per currency. Convert only on settling, with the rate and time stored.

### How would you test it?
Invariants after random expenses: sum of balances zero, after settlement all zero, at most n − 1 payments, nobody pays and receives. Borders: 1 cent for three, payer does not take part, percentages with a remainder, negative amounts refused.

## Traps
- `double` for amounts.
- Matrix of all pairs: n² entries and difficult to simplify.
- Forgetting that the payer usually takes part.

## Lead angle
Property-based tests fit perfectly here: three invariants, a thousand random groups. Mention that the same three also run nightly in production, as a check on the data.
