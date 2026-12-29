---
title: Queries and joins
priority: 1
jd: SQL / databases
---
## Keywords to say
order of evaluation: FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY · inner, left, full, self join · anti join · `NULL` is unknown, three-valued logic · `COUNT(*)` counts rows, `COUNT(col)` skips `NULL` · `EXISTS` · distinct value or distinct record? · CTE

## 30-second answer
I build a query in the order in which the database evaluates it: **FROM and JOIN, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT**. An inner join keeps only matches, a left join keeps all rows of the left table and fills with `NULL`. Before I write, I ask two questions: can values be **NULL**, and can there be **ties or duplicates**? Most wrong results come from these two, or from a join key that is not unique and so multiplies rows. As a tester I use SQL to prepare data, to check what an API really stored, and to find records that break a rule.

## Learn
### The tables for the examples
{{code: queries.sql#tables}}

### Joins
{{code: queries.sql#joins}}

### ON or WHERE in a left join
{{code: queries.sql#on-where}}

### Groups
{{code: queries.sql#groups}}

### The NULL trap
{{code: queries.sql#nulls}}

### Classics: second highest, duplicates, managers
{{code: queries.sql#classics}}

## Interview questions
### What is the difference between WHERE and HAVING?
`WHERE` filters rows before grouping, `HAVING` filters groups after it. Conditions on single rows belong in `WHERE`, because then fewer rows have to be grouped.

### Explain the types of join.
Inner: only matches. Left: all of the left side plus matches. Right: the reverse. Full: all of both sides. Cross: every combination. Self join: a table with itself, for example employee and manager.

### How do you find customers without orders?
`LEFT JOIN ... WHERE o.id IS NULL`, or `NOT EXISTS`. Avoid `NOT IN` when the subquery can contain a `NULL`: then the result is always empty.

### How do you find and delete duplicates?
Find: `GROUP BY` the columns that define a duplicate, `HAVING COUNT(*) > 1`. Delete: keep the smallest ID per group and delete the rest, inside a transaction. Then add a **unique constraint**, otherwise they come back.

### Second highest salary?
Ask first: the second highest **value** or the second person in the list? For the value: `MAX(salary) WHERE salary < (SELECT MAX(salary) ...)` or `DENSE_RANK() = 2`. It must return `NULL` or nothing if there is no second value.

### UNION or UNION ALL?
`UNION` removes duplicates and must sort or hash for it. `UNION ALL` just appends and is faster. Use `UNION ALL` unless you need the removal.

### DELETE, TRUNCATE, DROP?
`DELETE` removes chosen rows and runs triggers. `TRUNCATE` empties the table quickly, without a condition. `DROP` removes the table itself. In some databases, such as MySQL and Oracle, `TRUNCATE` cannot be rolled back. In PostgreSQL it can.

### CHAR or VARCHAR? Primary key or unique key?
`CHAR` has a fixed length, `VARCHAR` a variable one. A table has one primary key, never `NULL`. It can have several unique keys, and most databases allow `NULL` there.

### What is a view, and what is a materialised view?
A view is a stored query and always shows current data. A materialised view stores the result and must be refreshed: fast to read, but it can be old.

### What is normalisation?
Each fact is stored once. First form: single values. Second: everything depends on the whole key. Third: no dependency between non-key columns. For reports one often accepts copies to avoid joins.

### How do you test a stored procedure?
Like a function: prepare known rows in a transaction, call it, compare result and changed rows, roll back. Cases: nothing found, `NULL`, duplicates, limits, error in the middle, two calls at the same time.

### How does a tester use SQL each day?
To check that an API stored what it answered, prepare states that are slow to reach by UI, find a suitable record, and search for broken rules: orders without customers, negative stock, two active prices.

## Traps
- `= NULL` is never true. Use `IS NULL`.
- A sum after a join with a non-unique key counts amounts twice.
- `BETWEEN '2026-01-01' AND '2026-01-31'` loses the 31st after midnight. Use `>=` and `<` the next day.
- `SELECT *` in tests breaks with every new column.

## Lead angle
A set of ten "must never happen" queries, run each night against the test environment and, read-only, against production, finds data defects that no UI test sees. It is a cheap idea with a big effect, and a good story for an interview.
