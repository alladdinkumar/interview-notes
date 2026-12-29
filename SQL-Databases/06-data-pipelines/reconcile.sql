-- checked: sqlite
CREATE TABLE source (id INTEGER, city TEXT, amount INTEGER);
CREATE TABLE target (id INTEGER, city TEXT, amount INTEGER);
INSERT INTO source VALUES (1, 'Pune', 100), (2, 'Delhi', 200), (3, 'Pune', 300), (4, 'Goa', 400);
INSERT INTO target VALUES (1, 'Pune', 100), (2, 'delhi', 200), (3, 'Pune', 300), (3, 'Pune', 300);

-- @@ reconcile
-- 1. The counts agree, and yet three things are wrong
SELECT (SELECT COUNT(*) FROM source) AS source_rows, (SELECT COUNT(*) FROM target) AS target_rows,
       (SELECT SUM(amount) FROM source) - (SELECT SUM(amount) FROM target) AS difference;
-- = 4 | 4 | 100

-- 2. In the source but not the same in the target, and the reverse
SELECT 'missing' AS problem, * FROM (SELECT * FROM source EXCEPT SELECT * FROM target)
UNION ALL
SELECT 'unexpected', * FROM (SELECT * FROM target EXCEPT SELECT * FROM source);
-- = missing | 2 | Delhi | 200
-- = missing | 4 | Goa | 400
-- = unexpected | 2 | delhi | 200

-- 3. EXCEPT does not see duplicates, so look for them separately
SELECT id, COUNT(*) FROM target GROUP BY id HAVING COUNT(*) > 1;
-- = 3 | 2

-- 4. Which column differs?
SELECT s.id, s.city, t.city FROM source s JOIN target t ON t.id = s.id WHERE s.city IS NOT t.city;
-- = 2 | Delhi | delhi
-- @@ end
