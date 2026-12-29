---
title: Indexes and query plans
priority: 1
jd: SQL / databases, Performance / load testing
---
## Keywords to say
B-tree, sorted, few levels · seek or scan · selectivity · composite index, leftmost prefix · covering index · sargable: no function on the column · `EXPLAIN ANALYZE` · estimated and real rows · each index slows writes · N+1 queries

## 30-second answer
An index is a **sorted copy** of some columns, usually a **B-tree**, so the database finds a row in a few steps and does not read the entire table. It helps for filters, joins and sorting, and it costs space and time on each write. With a composite index the **order of columns** matters: it works from the left. For a slow query I look at the real plan with `EXPLAIN ANALYZE`: where is a full scan, where do estimated and real row numbers differ, what is sorted? Then I change **one** thing and measure again with data in production size.

## Learn
### See the plan change
{{code: plans.py#plans}}

### Which index for which query?
Index on `(customer_id, created)`:

| Condition | Uses the index? |
|---|---|
| `customer_id = 7` | yes |
| `customer_id = 7 AND created > '2026-01-01'` | yes, both columns |
| `customer_id = 7 ORDER BY created` | yes, no sorting needed |
| `created > '2026-01-01'` | no, or poorly: the first column is missing |
| `ABS(customer_id) = 7` | no, function on the column |

Rule: columns with **equality** first, then the one with a **range** or sorting.

### Steps for a slow query
1. Find it: slow query log, `pg_stat_statements`, sorted by **total** time, not by the slowest single call.
2. `EXPLAIN (ANALYZE, BUFFERS)` with realistic values.
3. Look for scans of large tables, loops with many rounds, sorting on disk, wrong estimates.
4. Fix: index, rewritten condition, fewer columns, fresh statistics, or fewer calls.
5. Measure again, under load too, and check the writes.

## Interview questions
### How does an index speed up a query, and when does it slow things down?
Reading: a few steps in the tree instead of all rows. Writing: each insert, delete and change of an indexed column must also change the index. Many unused indexes make a table slow to write.

### Clustered or non-clustered index?
In a clustered index the **table rows themselves** are stored in this order, so there is only one. Others hold the key and a pointer to the row. MySQL InnoDB always clusters by the primary key. PostgreSQL stores tables without order.

### What is a covering index?
It contains all columns that the query needs, so the table is not touched at all.

### Why does the database not use my index?
The table is small, the condition matches a large part of the rows, a function or type conversion is on the column, the first column of the index is missing, `LIKE '%abc'` starts with a wildcard, or the statistics are old.

### What is selectivity?
How much a condition reduces the rows. Email: high. Status with three values: low, so an index rarely helps, except as a **partial index** for the rare value.

### What are join algorithms?
Nested loop: good for few rows with an index. Hash join: large sets with equality. Merge join: both sides already sorted. A nested loop over many rows because of a wrong estimate is a classic cause of slowness.

### What is the N+1 problem?
One query for the list and then one more for each row. It appears with ORMs and is invisible with ten test rows. Find it by **counting the queries** per request, and put a limit in a test.

### How do you test database performance?
Production size and distribution, realistic parameters (not always the same ID, otherwise everything is in the cache), warm and cold cache separately, read and write mix, and watch locks, connections, cache hits and disk.

### How would you add an index on a large live table?
Without blocking writes: `CREATE INDEX CONCURRENTLY` in PostgreSQL or online DDL in MySQL. Test the duration on a copy, run it at a quiet time, check the plan afterwards.

### Hash index, bitmap, full text?
Hash: only equality. Bitmap: columns with few values in data warehouses. Full text or inverted index: words in text. Vector index: similar embeddings.

### Partitioning or sharding?
Partitioning divides a table inside one database, for example by month, and old data can be dropped quickly. Sharding spreads it over several servers, and joins across shards become hard.

## Traps
- Testing with 100 rows. Every plan is fast then.
- Reading only the estimated plan.
- `OFFSET 100000 LIMIT 20` reads and drops 100,000 rows. Better: `WHERE id > last_seen`.

## Lead angle
Performance tests need data more than they need users: one user on 50 million rows finds more problems than 500 users on 1,000 rows. Say this sentence in a performance interview and follow with an example.
