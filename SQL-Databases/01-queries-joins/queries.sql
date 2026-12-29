-- checked: sqlite
-- @@ tables
CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT, city TEXT);
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, amount INTEGER, status TEXT);
INSERT INTO customers VALUES (1, 'Asha', 'Pune'), (2, 'Ravi', 'Delhi'), (3, 'Meera', NULL);
INSERT INTO orders VALUES (10, 1, 500, 'paid'), (11, 1, 300, 'open'), (12, 2, 900, 'open'), (13, NULL, 100, 'paid');

-- @@ joins
SELECT c.name, o.amount FROM customers c JOIN orders o ON o.customer_id = c.id ORDER BY o.id;
-- = Asha | 500
-- = Asha | 300
-- = Ravi | 900

-- all customers, also those without orders
SELECT c.name, COUNT(o.id) AS orders, COALESCE(SUM(o.amount), 0) AS total
FROM customers c LEFT JOIN orders o ON o.customer_id = c.id
GROUP BY c.id, c.name ORDER BY c.id;
-- = Asha | 2 | 800
-- = Ravi | 1 | 900
-- = Meera | 0 | 0

-- anti join: customers without orders
SELECT c.name FROM customers c WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id);
-- = Meera

-- full join: what is missing on either side
SELECT c.name, o.id FROM customers c FULL JOIN orders o ON o.customer_id = c.id
WHERE c.id IS NULL OR o.id IS NULL ORDER BY c.name IS NULL;
-- = Meera | NULL
-- = NULL | 13

-- @@ on-where
-- condition in ON: every customer stays
SELECT c.name, o.amount FROM customers c LEFT JOIN orders o ON o.customer_id = c.id AND o.status = 'paid' ORDER BY c.id;
-- = Asha | 500
-- = Ravi | NULL
-- = Meera | NULL

-- the same condition in WHERE turns it into an inner join
SELECT c.name, o.amount FROM customers c LEFT JOIN orders o ON o.customer_id = c.id WHERE o.status = 'paid';
-- = Asha | 500

-- @@ groups
SELECT status, COUNT(*) AS n, SUM(amount) AS total, SUM(CASE WHEN amount >= 500 THEN 1 ELSE 0 END) AS large
FROM orders GROUP BY status HAVING COUNT(*) > 1 ORDER BY status;
-- = open | 2 | 1200 | 1
-- = paid | 2 | 600 | 1

-- @@ nulls
SELECT COUNT(*), COUNT(city), NULL = NULL, NULL IS NULL FROM customers;
-- = 3 | 2 | NULL | 1

-- one NULL in the list, and NOT IN finds nothing at all: Meera is missing
SELECT COUNT(*) FROM customers WHERE id NOT IN (SELECT customer_id FROM orders);
-- = 0

-- "not Pune" does not contain the unknown city either
SELECT name FROM customers WHERE city <> 'Pune';
-- = Ravi

-- @@ classics
CREATE TABLE staff (id INTEGER PRIMARY KEY, name TEXT, salary INTEGER, manager_id INTEGER);
INSERT INTO staff VALUES (1, 'Dev', 90, NULL), (2, 'Isha', 90, 1), (3, 'Kabir', 70, 1), (4, 'Kabir', 70, 1), (5, 'Tara', 95, 2);

SELECT MAX(salary) FROM staff WHERE salary < (SELECT MAX(salary) FROM staff);
-- = 90

-- employees who earn more than their manager
SELECT e.name FROM staff e JOIN staff m ON m.id = e.manager_id WHERE e.salary > m.salary;
-- = Tara

-- find duplicates, then keep the first of each
SELECT name, COUNT(*) FROM staff GROUP BY name, salary, manager_id HAVING COUNT(*) > 1;
-- = Kabir | 2
DELETE FROM staff WHERE id NOT IN (SELECT MIN(id) FROM staff GROUP BY name, salary, manager_id);
SELECT COUNT(*) FROM staff;
-- = 4

-- everybody below Dev, at any depth
WITH RECURSIVE team(id, name, level) AS (
  SELECT id, name, 0 FROM staff WHERE manager_id IS NULL
  UNION ALL
  SELECT s.id, s.name, t.level + 1 FROM staff s JOIN team t ON s.manager_id = t.id
)
SELECT name, level FROM team WHERE level > 0 ORDER BY level, id;
-- = Isha | 1
-- = Kabir | 1
-- = Tara | 2
-- @@ end
