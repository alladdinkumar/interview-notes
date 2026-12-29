---
title: Window functions
priority: 1
jd: SQL / databases
---
## Keywords to say
`OVER (PARTITION BY … ORDER BY …)` · rows stay, unlike `GROUP BY` · `ROW_NUMBER`, `RANK`, `DENSE_RANK` · `LAG`, `LEAD` · running total · frame: `ROWS BETWEEN` · top N per group · gaps and islands · filter in an outer query

## 30-second answer
A window function calculates over a group of rows but **keeps each row**, while `GROUP BY` reduces the group to one. `PARTITION BY` sets the group, `ORDER BY` the order inside it, and the **frame** says which neighbours count. The three rankings differ for ties: `ROW_NUMBER` 1, 2, 3, `RANK` 1, 1, 3, `DENSE_RANK` 1, 1, 2. The usual tasks are top N per group, comparing with the previous row, and running totals. The result cannot be used in `WHERE` at the same level, so I put the query in a CTE.

## Learn
### Rankings and top N per group
{{code: windows.sql#rank}}

### Compare with the row before, running total
{{code: windows.sql#lag}}

### From test work: flaky tests and failure streaks
{{code: windows.sql#tests}}

### 95th percentile
{{code: windows.sql#percentile}}

PostgreSQL also has `percentile_cont(0.95) WITHIN GROUP (ORDER BY ms)`.

## Interview questions
### ROW_NUMBER, RANK or DENSE_RANK?
`ROW_NUMBER` always gives different numbers, so with ties the choice is arbitrary unless the order is unique. `RANK` leaves a gap after ties. `DENSE_RANK` does not. For "the second highest salary" it is `DENSE_RANK`, for "delete duplicates but keep one" `ROW_NUMBER`.

### Second highest salary in each department?
`DENSE_RANK() OVER (PARTITION BY dept ORDER BY salary DESC)` in a CTE, then filter on 2. Say what happens with ties and with departments that have only one salary.

### Why can't I use a window function in WHERE?
`WHERE` is evaluated before the windows. So calculate in a CTE and filter outside. Some databases have `QUALIFY` for it.

### What is the default frame?
With `ORDER BY`: from the start of the partition to the current row, **including all rows with the same sort value** (`RANGE`). So a running total jumps at ties, and `LAST_VALUE` gives the current row. State the frame: `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`.

### How do you compare each day with the day before?
`LAG(value) OVER (ORDER BY day)`. Check for missing days first, because "the row before" is not always yesterday.

### Moving average over seven days?
`AVG(x) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)`, provided that each day has one row.

### What are gaps and islands?
Finding uninterrupted sequences, for example three failures in a row or login days. Trick: the difference of two row numbers stays the same inside a sequence and serves as group.

### How do you find flaky tests with SQL?
Tests with both pass and fail for the **same commit**: the code did not change, so the result should not either.

### Are window functions slow?
They need sorting per partition. An index on the partition and order columns often avoids it. They are usually faster than a self join or a subquery per row.

### First and last value of a group?
`FIRST_VALUE` and `LAST_VALUE` with a full frame, or `ROW_NUMBER` in both directions.

## Traps
- `ROW_NUMBER` with an order that is not unique: a different result at each run, and a flaky test.
- `LAG` without `PARTITION BY`: the first row of a customer compares with the last of another.
- An average of averages.

## Lead angle
Your own test history is an excellent example table. With three queries you have the flakiest tests, the slowest growing tests and the failure streaks. It is practice for the interview and useful at work on the same day.
