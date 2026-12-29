---
title: Testing data pipelines and ETL
priority: 2
jd: ETL / data pipelines, SQL / databases, Test data management
---
## Keywords to say
extract, transform, load · source-to-target mapping · reconciliation: count, sum, missing, extra, changed · `EXCEPT` in both directions · idempotent re-run · watermark and late data · SCD type 1 and 2 · schema drift · freshness, completeness, uniqueness, validity · data contract · lineage

## 30-second answer
A pipeline takes data from sources, transforms it and loads it into a warehouse. I test three things: the **transformation** with small prepared inputs like a unit test, the **load** by comparing source and target, and the **operation**: run it twice, stop it in the middle, send late and broken data. Comparing means more than counts: totals, missing and extra keys, and differences per column, best with `EXCEPT` in both directions. In production, automatic checks for freshness, volume, uniqueness and valid values continue the work, because the data changes even if the code does not.

## Learn
### Compare source and target
{{code: reconcile.sql#reconcile}}

### Load incrementally: twice, and with late rows
{{code: pipeline.py#load}}

{{code: pipeline.py#rerun}}

### History with SCD type 2
Type 1 overwrites the old value. **Type 2** closes the old row and adds a new one, so old reports still show the old city.

{{code: pipeline.py#scd2}}

## Interview questions
### How is ETL testing different from application testing?
No screen, a lot of data, and expected results come from rules. Defects are often **silent**: nothing crashes, but a sum is wrong. So the work is comparison, rules and monitoring.

### Which checks do you do between source and target?
Count with the same filter, sums of the important numbers, minimum and maximum of dates, number of `NULL`s per column, missing and extra keys, comparison of all columns for a sample or by hash, duplicates, orphans, rejected rows with a reason. Rule: **read = loaded + rejected**.

### Counts match. Is the load correct?
No. One row can be missing and another be there twice. Values can be cut or rounded. That is why keys and sums are also compared.

### How do you compare a billion rows?
Compare counts, sums and a hash per partition, for example per day, and go into detail only where they differ. Full comparison of all columns for a random sample.

### What is an incremental load, and what goes wrong?
Only rows changed since the last run, found by a **watermark** such as the largest `updated_at`. Problems: rows that arrive late, equal timestamps at the border, deleted rows that nobody reports, time zones. Usual answer: overlap the window and load with upsert.

### What does idempotent mean here?
Running the same load twice gives the same result. Test it by running it twice. Without it, each retry after a failure creates duplicates.

### How do you test SCD type 2?
Change one attribute in the source, run, and check: the old row is closed, the new row is open, exactly **one current row** per key, no overlaps or gaps in time, no new row if nothing changed. Facts point to the version valid at their time.

### What is schema drift?
The source gets a new, renamed or differently typed column. Decide beforehand: fail loudly, ignore, or accept. A **data contract** with the source team and a check at the entrance finds it early.

### How do you test Spark or streaming jobs?
Transformations as functions with small data frames, run locally. For streams: events late, twice and out of order, windows and watermarks, restart from the checkpoint without loss or duplicates.

### Which tools do you know?
Great Expectations, dbt tests, Soda, or plain pytest with SQL. dbt brings `unique`, `not_null`, `accepted_values` and `relationships`. The tool matters less than the list of rules.

### What are the dimensions of data quality?
Completeness, uniqueness, validity, accuracy, consistency, timeliness. For each important table choose two or three with a limit and an owner.

### Star schema: facts and dimensions?
A fact table holds events with numbers, such as sales. Dimensions describe them: customer, product, date. Test that each fact finds its dimension.

## Traps
- Testing with clean data. Use empty text, `NULL`, emojis, leading zeros, 29 February, negative amounts.
- Real customer data in test: mask it.
- Money as floating point.
- A check that nobody looks at.

## Lead angle
Start with the question "who decides something with this number, and how would they notice that it is wrong?" It gives the priority of the tables. Then agree on service levels for data: ready by 07:00, at most 0.1 per cent rejected.
