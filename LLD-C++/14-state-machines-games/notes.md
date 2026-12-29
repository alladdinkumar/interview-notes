---
title: Vending machine, ATM, tic-tac-toe
priority: 2
jd: OOP and design patterns, Data structures and algorithms
---
## Keywords to say
state pattern or table · event, transition, guard · forbidden transition = clear answer · change with the fewest coins, limited stock · greedy fails, dynamic programming · tic-tac-toe: counters per row, O(1) · board, player, rules separated · snakes and ladders: map of jumps

## 30-second answer
A vending machine, an ATM or an order are **state machines**. I list states and events and write down what is permitted. In code there are two ways: a **class per state** (state pattern) if the behaviour differs a lot, or a **table** if only the transitions matter. For change with limited coins greedy is not always right, so I use dynamic programming. For tic-tac-toe I do not check the whole board after each move but keep **counters** per row, column and diagonal, so a win is recognised in constant time for any size.

## Learn
### Draw the states
{{diagram: vending}}

### Vending machine with the state pattern
{{code: vending.cpp#states}}

{{code: vending.cpp#change}}

### Tic-tac-toe with constant time per move
{{code: tictactoe.cpp#game}}

## Interview questions
### Design a vending machine. Which states does it have?
Waiting, has money, gives out, out of order. Events: coin, choice, cancel. Invariant: money in the machine = sales + inserted − returned.

### State pattern or `switch`?
Three states with two events: `switch` or a table. Many states with their own behaviour: classes. State the reason, not the preference.

### What states does an ATM have?
Waiting, card inserted, PIN checked, choice, giving out, returning the card. Important: **card first, then money**, otherwise people forget the card. And: book before giving out, with a correction if the mechanism fails.

### How do you dispense with the fewest notes?
With usual values and enough stock, greedy: the largest first. With limited stock or odd values it fails: 60 from {50, 20, 20, 20} is not possible if 50 is taken first. Dynamic programming finds it.

### How do you recognise the winner in tic-tac-toe in O(1)?
Counter per row, column and both diagonals. Player X adds 1, O subtracts 1. If the absolute value reaches n, that player has won.

### How would you design snake and ladder?
Board with `map<int, int>` for jumps (snake and ladder are the same: from → to), players in a queue, dice behind an interface so that the test knows the numbers.

### How would you design chess?
`Piece` with a method for possible moves, `Board`, `Game` for turn, check and end. Rule "own king must not be in check" belongs in the game, not in the piece. Undo by command.

### How do you test a state machine?
Table of all states × all events. Each cell has an expected result, also "refused". Then random sequences and the invariant for the money.

### How do you add a new state such as "maintenance"?
New class and its transitions. Existing states remain the same, apart from the event that leads there. A good moment to mention open-closed.

## Traps
- Boolean flags instead of states: `hasMoney && !isDispensing && …`.
- Checking the winner by going through the board every time.
- Dice with `rand()` in the middle of the logic.

## Lead angle
Protocols, devices, orders and test environments are state machines as well. With the table of transitions you can generate tests automatically, and it is the best basis for talking to developers about gaps.
