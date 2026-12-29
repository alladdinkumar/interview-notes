-- checked: sqlite
CREATE TABLE staff (name TEXT, dept TEXT, salary INTEGER);
INSERT INTO staff VALUES ('Asha','QA',90), ('Ravi','QA',90), ('Meera','QA',80), ('Dev','Dev',120), ('Tara','Dev',100), ('Om','HR',50);

-- @@ rank
SELECT name, salary, ROW_NUMBER() OVER w AS row_no, RANK() OVER w AS rank, DENSE_RANK() OVER w AS dense
FROM staff WHERE dept = 'QA' WINDOW w AS (ORDER BY salary DESC) ORDER BY salary DESC, name;
-- = Asha | 90 | 1 | 1 | 1
-- = Ravi | 90 | 2 | 1 | 1
-- = Meera | 80 | 3 | 3 | 2

-- second highest salary in each department (HR has none)
WITH ranked AS (
  SELECT *, DENSE_RANK() OVER (PARTITION BY dept ORDER BY salary DESC) AS place FROM staff
)
SELECT dept, name, salary FROM ranked WHERE place = 2 ORDER BY dept;
-- = Dev | Tara | 100
-- = QA | Meera | 80

-- every row compared with its group, without losing the rows
SELECT name, salary - AVG(salary) OVER (PARTITION BY dept) AS difference FROM staff WHERE dept = 'Dev' ORDER BY name;
-- = Dev | 10.0
-- = Tara | -10.0

-- @@ lag
CREATE TABLE sales (day TEXT, amount INTEGER);
INSERT INTO sales VALUES ('2026-12-01', 100), ('2026-12-02', 150), ('2026-12-03', 120);

SELECT day, amount,
       amount - LAG(amount) OVER (ORDER BY day) AS change,
       SUM(amount) OVER (ORDER BY day ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS total,
       AVG(amount) OVER (ORDER BY day ROWS BETWEEN 1 PRECEDING AND CURRENT ROW) AS average_2_days
FROM sales ORDER BY day;
-- = 2026-12-01 | 100 | NULL | 100 | 100.0
-- = 2026-12-02 | 150 | 50 | 250 | 125.0
-- = 2026-12-03 | 120 | -30 | 370 | 135.0

-- @@ tests
CREATE TABLE runs (id INTEGER PRIMARY KEY, test TEXT, commit_id TEXT, passed INTEGER);
INSERT INTO runs (test, commit_id, passed) VALUES
  ('login', 'a1', 1), ('login', 'a1', 0), ('login', 'a2', 1),
  ('cart', 'a1', 1), ('cart', 'a2', 0), ('cart', 'a2', 0), ('cart', 'a3', 0), ('cart', 'a4', 1);

-- flaky: different results for the same commit
SELECT DISTINCT test FROM runs GROUP BY test, commit_id HAVING MIN(passed) <> MAX(passed);
-- = login

-- islands: three or more failures in a row
WITH numbered AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY test ORDER BY id)
          - ROW_NUMBER() OVER (PARTITION BY test, passed ORDER BY id) AS island FROM runs
)
SELECT test, COUNT(*) AS failures, MIN(commit_id) AS since FROM numbered
WHERE passed = 0 GROUP BY test, island HAVING COUNT(*) >= 3;
-- = cart | 3 | a2

-- newest result of each test
SELECT test, passed FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY test ORDER BY id DESC) AS n FROM runs) WHERE n = 1 ORDER BY test;
-- = cart | 1
-- = login | 1

-- @@ percentile
CREATE TABLE answers (ms INTEGER);
WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n WHERE i < 200) INSERT INTO answers SELECT i FROM n;

SELECT MIN(ms) AS p95 FROM (SELECT ms, CUME_DIST() OVER (ORDER BY ms) AS share FROM answers) WHERE share >= 0.95;
-- = 190
-- @@ end
