# SQL — Complete Study Notes for SDET and AI Reliability Engineering

## PART 1: SQL FUNDAMENTALS

### 1. What is SQL?

SQL stands for Structured Query Language.

It is used to:
- Retrieve data.
- Insert records.
- Update records.
- Delete records.
- Create database structures.
- Validate application data.
- Manage transactions.

Common relational databases:
- SQLite
- PostgreSQL
- MySQL
- Microsoft SQL Server
- Oracle Database

### 2. What is a database?

A database is an organized collection of data.

A relational database stores data in tables containing rows and columns.

Example: `users` table

| id | name | email | age |
|---:|---|---|---:|
| 1 | Rahul | rahul@example.com | 28 |
| 2 | Amit | amit@example.com | 30 |
| 3 | Priya | priya@example.com | 26 |

- Row: One record.
- Column: One attribute.
- Table: A collection of related records.

### 3. What is a primary key?

A primary key uniquely identifies each record in a table.

Example:

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    name TEXT,
    email TEXT
);
```

Primary key rules:
- Values must be unique.
- A primary key cannot be NULL.
- A table has one primary key constraint, which may contain multiple columns.

### 4. What is a foreign key?

A foreign key connects records in one table to records in another table.

Example:

```sql
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    amount REAL,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

Here, `user_id` references the `id` column in `users`.

Foreign keys help maintain referential integrity.

Note: SQLite foreign-key enforcement should be explicitly enabled on each connection using:

```sql
PRAGMA foreign_keys = ON;
```

## PART 2: SQL COMMAND CATEGORIES

### 5. DDL — Data Definition Language

DDL commands define database structures.

Common commands:

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    name TEXT
);
```

```sql
ALTER TABLE users ADD COLUMN age INTEGER;
```

```sql
DROP TABLE users;
```

Common DDL commands:
- CREATE
- ALTER
- DROP
- TRUNCATE (not supported by SQLite)

### 6. DML — Data Manipulation Language

DML commands modify table data.

Insert:

```sql
INSERT INTO users (id, name)
VALUES (1, 'Rahul');
```

Update:

```sql
UPDATE users
SET name = 'Amit'
WHERE id = 1;
```

Delete:

```sql
DELETE FROM users
WHERE id = 1;
```

Always be careful with UPDATE and DELETE statements without WHERE clauses.

### 7. DQL — Data Query Language

DQL is commonly used to describe SELECT queries.

```sql
SELECT * FROM users;
```

Retrieve selected columns:

```sql
SELECT name, email
FROM users;
```

### 8. DCL and TCL

DCL:
- GRANT
- REVOKE

TCL:
- COMMIT
- ROLLBACK
- SAVEPOINT

Support for these commands varies between database engines. SQLite, for example, does not implement the traditional GRANT/REVOKE permission model.

## PART 3: SELECT QUERIES

### 9. SELECT

Retrieve all columns:

```sql
SELECT * FROM users;
```

Retrieve specific columns:

```sql
SELECT name, email
FROM users;
```

### 10. WHERE

Filter rows:

```sql
SELECT *
FROM users
WHERE age > 25;
```

Other operators:

```sql
=
!=
<>
>
<
>=
<=
```

### 11. AND, OR and NOT

```sql
SELECT *
FROM users
WHERE age > 25
AND name = 'Rahul';
```

```sql
SELECT *
FROM users
WHERE age < 25
OR age > 30;
```

```sql
SELECT *
FROM users
WHERE NOT age = 25;
```

Use parentheses when combining multiple AND and OR conditions to make the intended logic clear.

### 12. IN

Check whether a value matches any item in a list.

```sql
SELECT *
FROM users
WHERE age IN (25, 28, 30);
```

### 13. BETWEEN

Retrieve values within a range.

```sql
SELECT *
FROM users
WHERE age BETWEEN 25 AND 30;
```

BETWEEN includes both boundary values.

### 14. LIKE

Search using patterns.

```sql
SELECT *
FROM users
WHERE name LIKE 'R%';
```

Common patterns:

| Pattern | Meaning |
|---|---|
| `'R%'` | Starts with R |
| `'%h'` | Ends with h |
| `'%ah%'` | Contains ah |
| `'_a%'` | Second character is a |

In SQLite, LIKE is generally case-insensitive for ASCII characters by default.

### 15. ORDER BY

Sort results:

```sql
SELECT *
FROM users
ORDER BY age ASC;
```

Descending:

```sql
SELECT *
FROM users
ORDER BY age DESC;
```

### 16. LIMIT and OFFSET

Retrieve a limited number of records:

```sql
SELECT *
FROM users
LIMIT 10;
```

Skip the first five rows:

```sql
SELECT *
FROM users
LIMIT 10 OFFSET 5;
```

Useful for testing API pagination.

Always use a deterministic ORDER BY when validating paginated results.

### 17. DISTINCT

Retrieve unique values:

```sql
SELECT DISTINCT age
FROM users;
```

Useful for detecting duplicate categories or values.

## PART 4: AGGREGATE FUNCTIONS

### 18. COUNT

Count rows:

```sql
SELECT COUNT(*)
FROM users;
```

Count non-NULL values in a column:

```sql
SELECT COUNT(email)
FROM users;
```

### 19. SUM

```sql
SELECT SUM(amount)
FROM orders;
```

### 20. AVG

```sql
SELECT AVG(amount)
FROM orders;
```

### 21. MIN and MAX

```sql
SELECT MIN(amount), MAX(amount)
FROM orders;
```

These functions are useful for validating database totals and business calculations.

## PART 5: GROUP BY AND HAVING

### 22. GROUP BY

Group rows based on a column.

Example:

```sql
SELECT age, COUNT(*)
FROM users
GROUP BY age;
```

This returns the number of users in each age group.

### 23. HAVING

Filter aggregated groups.

```sql
SELECT age, COUNT(*)
FROM users
GROUP BY age
HAVING COUNT(*) > 1;
```

### 24. WHERE vs HAVING

| WHERE | HAVING |
|---|---|
| Filters individual rows | Filters grouped results |
| Applied before grouping | Applied after grouping |
| Does not normally use aggregate conditions | Commonly uses aggregate conditions |

Example:

```sql
SELECT age, COUNT(*)
FROM users
WHERE age >= 25
GROUP BY age
HAVING COUNT(*) > 1;
```

## PART 6: JOINS

Assume these tables:

**users**

| id | name |
|---:|---|
| 1 | Rahul |
| 2 | Amit |
| 3 | Priya |

**orders**

| id | user_id | amount |
|---:|---:|---:|
| 101 | 1 | 500 |
| 102 | 1 | 700 |
| 103 | 2 | 300 |

### 25. INNER JOIN

Returns rows with matching records in both tables.

```sql
SELECT users.name, orders.amount
FROM users
INNER JOIN orders
ON users.id = orders.user_id;
```

Result:

| name | amount |
|---|---:|
| Rahul | 500 |
| Rahul | 700 |
| Amit | 300 |

Priya is excluded because she has no matching order.

### 26. LEFT JOIN

Returns all rows from the left table and matching rows from the right table.

```sql
SELECT users.name, orders.amount
FROM users
LEFT JOIN orders
ON users.id = orders.user_id;
```

Result:

| name | amount |
|---|---:|
| Rahul | 500 |
| Rahul | 700 |
| Amit | 300 |
| Priya | NULL |

### 27. RIGHT JOIN

Returns all rows from the right table and matching rows from the left table.

```sql
SELECT users.name, orders.amount
FROM users
RIGHT JOIN orders
ON users.id = orders.user_id;
```

SQLite supports RIGHT JOIN in modern versions (3.39.0 and later).

### 28. FULL OUTER JOIN

Returns matching and non-matching rows from both tables.

```sql
SELECT users.name, orders.amount
FROM users
FULL OUTER JOIN orders
ON users.id = orders.user_id;
```

SQLite supports FULL OUTER JOIN in modern versions (3.39.0 and later).

### 29. SELF JOIN

A table can join with itself.

Example: employees and managers.

```sql
SELECT
    employee.name AS employee,
    manager.name AS manager
FROM employees employee
LEFT JOIN employees manager
ON employee.manager_id = manager.id;
```

### 30. CROSS JOIN

Returns every combination of rows from two tables.

```sql
SELECT *
FROM users
CROSS JOIN orders;
```

If one table has 3 rows and another has 4 rows, the result contains 12 combinations.

## PART 7: SUBQUERIES

### 31. What is a subquery?

A subquery is a query inside another SQL query.

Example:

```sql
SELECT *
FROM users
WHERE id IN (
    SELECT user_id
    FROM orders
);
```

This retrieves users who have orders.

### 32. Scalar subquery

A scalar subquery returns one value.

```sql
SELECT *
FROM orders
WHERE amount > (
    SELECT AVG(amount)
    FROM orders
);
```

This finds orders above the average amount.

### 33. EXISTS

Checks whether a subquery returns at least one row.

```sql
SELECT *
FROM users u
WHERE EXISTS (
    SELECT 1
    FROM orders o
    WHERE o.user_id = u.id
);
```

This retrieves users who have at least one order.

### 34. NOT EXISTS

Find users who have no orders:

```sql
SELECT *
FROM users u
WHERE NOT EXISTS (
    SELECT 1
    FROM orders o
    WHERE o.user_id = u.id
);
```

Useful for orphan and missing-related-record checks.

## PART 8: NULL HANDLING

### 35. What is NULL?

NULL represents missing or unknown data.

It is not the same as:
- Zero.
- Empty string.
- False.

Incorrect:

```sql
SELECT *
FROM users
WHERE email = NULL;
```

Correct:

```sql
SELECT *
FROM users
WHERE email IS NULL;
```

For non-NULL values:

```sql
SELECT *
FROM users
WHERE email IS NOT NULL;
```

### 36. COALESCE

Returns the first non-NULL value.

```sql
SELECT
    name,
    COALESCE(email, 'No email') AS email
FROM users;
```

Useful for validating missing values and displaying defaults.

## PART 9: CONSTRAINTS

### 37. NOT NULL

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);
```

The name cannot be NULL.

### 38. UNIQUE

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    email TEXT UNIQUE
);
```

Prevents duplicate non-NULL email values under the database's uniqueness rules.

### 39. CHECK

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    age INTEGER CHECK (age >= 18)
);
```

Restricts invalid values.

### 40. DEFAULT

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    status TEXT DEFAULT 'active'
);
```

A default value is applied when an INSERT omits that column.

### 41. Foreign key

```sql
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

This enforces a relationship when foreign-key enforcement is enabled.

## PART 10: INDEXES

### 42. What is an index?

An index helps the database locate records more efficiently.

```sql
CREATE INDEX idx_users_email
ON users(email);
```

Inspect indexes in SQLite:

```sql
PRAGMA index_list('users');
```

### 43. Advantages and disadvantages

Advantages:
- Can speed up suitable SELECT queries.
- Can improve filtering and join performance.
- Can enforce uniqueness through unique indexes.

Disadvantages:
- Uses additional storage.
- Can slow INSERT, UPDATE and DELETE operations because indexes must be maintained.
- Too many indexes can reduce overall performance.

### 44. EXPLAIN QUERY PLAN

SQLite provides a way to inspect how a query is executed.

```sql
EXPLAIN QUERY PLAN
SELECT *
FROM users
WHERE email = 'rahul@example.com';
```

This is useful when investigating whether an index is being used.

## PART 11: TRANSACTIONS

### 45. What is a transaction?

A transaction groups database operations into a logical unit.

A transaction should satisfy ACID properties:

| Property | Meaning |
|---|---|
| Atomicity | All operations succeed or the transaction is rolled back |
| Consistency | Valid database rules are preserved |
| Isolation | Concurrent transactions are controlled |
| Durability | Committed changes persist |

### 46. COMMIT

```sql
BEGIN TRANSACTION;

UPDATE users
SET name = 'Amit'
WHERE id = 1;

COMMIT;
```

COMMIT makes the transaction's changes permanent.

### 47. ROLLBACK

```sql
BEGIN TRANSACTION;

DELETE FROM users
WHERE id = 1;

ROLLBACK;
```

ROLLBACK undoes uncommitted changes.

### 48. SAVEPOINT

```sql
BEGIN TRANSACTION;

UPDATE users
SET name = 'Amit'
WHERE id = 1;

SAVEPOINT before_second_update;

UPDATE users
SET name = 'Priya'
WHERE id = 2;

ROLLBACK TO before_second_update;

COMMIT;
```

SAVEPOINT allows partial rollback within a transaction.

## PART 12: CASE EXPRESSIONS

### 49. CASE WHEN

CASE provides conditional logic in SQL.

```sql
SELECT
    name,
    CASE
        WHEN age < 18 THEN 'Minor'
        WHEN age >= 18 THEN 'Adult'
        ELSE 'Unknown'
    END AS age_group
FROM users;
```

Useful for checking business rules and classification logic.

## PART 13: COMMON TABLE EXPRESSIONS

### 50. What is a CTE?

A Common Table Expression makes a query easier to organize and read.

```sql
WITH high_value_orders AS (
    SELECT *
    FROM orders
    WHERE amount > 500
)
SELECT *
FROM high_value_orders;
```

A CTE is introduced using `WITH`.

It is useful for complex queries, repeated query logic and readable data validation.

## PART 14: WINDOW FUNCTIONS

### 51. What is a window function?

A window function performs calculations across related rows without collapsing them into one row per group.

Example:

```sql
SELECT
    name,
    amount,
    ROW_NUMBER() OVER (
        ORDER BY amount DESC
    ) AS row_num
FROM orders;
```

### 52. RANK and DENSE_RANK

```sql
SELECT
    name,
    amount,
    RANK() OVER (
        ORDER BY amount DESC
    ) AS rank_value,
    DENSE_RANK() OVER (
        ORDER BY amount DESC
    ) AS dense_rank_value
FROM orders;
```

Difference:

For values 900, 900, 700:

| Amount | RANK | DENSE_RANK |
|---:|---:|---:|
| 900 | 1 | 1 |
| 900 | 1 | 1 |
| 700 | 3 | 2 |

### 53. PARTITION BY

```sql
SELECT
    user_id,
    amount,
    ROW_NUMBER() OVER (
        PARTITION BY user_id
        ORDER BY amount DESC
    ) AS order_rank
FROM orders;
```

This assigns row numbers separately for each user.

## PART 15: DATABASE TESTING FOR SDET

### 54. What is database testing?

Database testing verifies that application operations correctly store, update, retrieve and delete data.

Important areas:
- Data integrity.
- CRUD operations.
- Constraints.
- Relationships.
- Transactions.
- Stored values.
- Duplicate records.
- NULL handling.
- Data consistency.
- Performance.

### 55. API response vs database validation

Suppose an API creates a user.

API request:

```http
POST /users
Content-Type: application/json
```

```json
{
    "name": "Rahul",
    "email": "rahul@example.com"
}
```

Expected response:

```json
{
    "id": 1,
    "name": "Rahul",
    "email": "rahul@example.com"
}
```

Database validation:

```sql
SELECT id, name, email
FROM users
WHERE email = 'rahul@example.com';
```

Verify:
- The record exists.
- The returned ID matches the database ID.
- The name matches.
- The email matches.
- No unexpected duplicate record exists.

### 56. CRUD validation

| Operation | SQL validation |
|---|---|
| Create | SELECT to verify inserted record |
| Read | Compare API result with database |
| Update | SELECT to verify updated values |
| Delete | SELECT to verify record no longer exists |

### 57. Duplicate data validation

```sql
SELECT email, COUNT(*)
FROM users
GROUP BY email
HAVING COUNT(*) > 1;
```

This finds email values appearing more than once.

### 58. Orphan record validation

```sql
SELECT o.*
FROM orders o
LEFT JOIN users u
ON o.user_id = u.id
WHERE u.id IS NULL;
```

This identifies orders without a matching user.

When foreign-key constraints are enforced correctly, such records should normally be prevented.

### 59. NULL validation

```sql
SELECT *
FROM users
WHERE email IS NULL;
```

Use this to identify records missing required values.

### 60. Count validation

```sql
SELECT COUNT(*)
FROM users;
```

Compare database counts against expected application results.

Be careful to apply the same filters and transaction visibility when comparing counts.

## PART 16: SQL WITH PYTHON

### 61. SQLite connection

```python
import sqlite3

connection = sqlite3.connect("user.db")

cursor = connection.cursor()
```

### 62. Execute a SELECT query

```python
cursor.execute(
    "SELECT * FROM users"
)

users = cursor.fetchall()

print(users)
```

### 63. Insert data safely

```python
cursor.execute(
    """
    INSERT INTO users (name, email)
    VALUES (?, ?)
    """,
    ("Rahul", "rahul@example.com")
)

connection.commit()
```

Use parameterized queries rather than building SQL using string concatenation or f-strings with untrusted values.

### 64. Retrieve one record

```python
cursor.execute(
    "SELECT * FROM users WHERE id = ?",
    (1,)
)

user = cursor.fetchone()
```

### 65. Update data

```python
cursor.execute(
    "UPDATE users SET name = ? WHERE id = ?",
    ("Amit", 1)
)

connection.commit()
```

### 66. Delete data

```python
cursor.execute(
    "DELETE FROM users WHERE id = ?",
    (1,)
)

connection.commit()
```

### 67. Close connections

```python
connection.close()
```

Prefer a controlled connection lifecycle and context managers where appropriate.

## PART 17: IMPORTANT SQL INTERVIEW QUERIES

Assume a table called `employees`:

| id | name | department | salary |
|---:|---|---|---:|
| 1 | Rahul | QA | 50000 |
| 2 | Amit | Dev | 60000 |
| 3 | Priya | QA | 70000 |
| 4 | John | Dev | 60000 |

### 68. Find the second-highest distinct salary

```sql
SELECT MAX(salary)
FROM employees
WHERE salary < (
    SELECT MAX(salary)
    FROM employees
);
```

### 69. Find duplicate salaries

```sql
SELECT salary, COUNT(*)
FROM employees
GROUP BY salary
HAVING COUNT(*) > 1;
```

### 70. Find employees earning above average salary

```sql
SELECT *
FROM employees
WHERE salary > (
    SELECT AVG(salary)
    FROM employees
);
```

### 71. Find the highest salary in each department

```sql
SELECT
    department,
    MAX(salary) AS highest_salary
FROM employees
GROUP BY department;
```

### 72. Find employees with the highest salary in each department

```sql
SELECT *
FROM (
    SELECT
        *,
        RANK() OVER (
            PARTITION BY department
            ORDER BY salary DESC
        ) AS salary_rank
    FROM employees
)
WHERE salary_rank = 1;
```

### 73. Count employees in each department

```sql
SELECT department, COUNT(*)
FROM employees
GROUP BY department;
```

### 74. Find employees whose names start with R

```sql
SELECT *
FROM employees
WHERE name LIKE 'R%';
```

### 75. Find employees with no matching department record

Assume a separate `departments` table:

```sql
SELECT e.*
FROM employees e
LEFT JOIN departments d
ON e.department_id = d.id
WHERE d.id IS NULL;
```

## PART 18: SQL INTERVIEW QUESTIONS

**Q1. What is SQL?**

A language used to manage and query relational databases.

**Q2. What is a primary key?**

A constraint that uniquely identifies each record in a table and does not allow NULL values.

**Q3. What is a foreign key?**

A constraint that establishes a relationship with a candidate or primary key in another table.

**Q4. What is the difference between DELETE, DROP and TRUNCATE?**

- DELETE removes rows.
- DROP removes the database object.
- TRUNCATE removes all rows while retaining the table structure in databases that support it.

SQLite does not support TRUNCATE TABLE.

**Q5. What is the difference between WHERE and HAVING?**

WHERE filters rows; HAVING filters grouped results.

**Q6. What is the difference between INNER JOIN and LEFT JOIN?**

INNER JOIN returns matching rows. LEFT JOIN preserves every row from the left table.

**Q7. What is an index?**

A database structure that can speed up suitable queries.

**Q8. What is normalization?**

A process of structuring relational data to reduce unnecessary duplication and update anomalies.

**Q9. What is denormalization?**

Intentionally introducing redundancy or precomputed data to improve particular read patterns.

**Q10. What is a transaction?**

A group of database operations treated as one logical unit.

**Q11. What are ACID properties?**

Atomicity, Consistency, Isolation and Durability.

**Q12. What is a subquery?**

A query nested inside another query.

**Q13. What is the difference between UNION and UNION ALL?**

UNION removes duplicate result rows; UNION ALL retains them.

**Q14. What is the difference between COUNT(*) and COUNT(column)?**

COUNT(*) counts rows. COUNT(column) counts non-NULL values in that column.

**Q15. What is NULL?**

A marker representing missing or unknown data.

**Q16. What is the difference between RANK and DENSE_RANK?**

RANK leaves gaps after ties; DENSE_RANK does not.

**Q17. What is a CTE?**

A named temporary result set defined using WITH for a query.

**Q18. What is a window function?**

A function that calculates values across related rows without collapsing the result into grouped rows.

**Q19. What is referential integrity?**

The principle that relationships between related records remain valid.

**Q20. Why use parameterized queries?**

They separate SQL code from input values, helping prevent SQL injection and handling values safely.

## PART 19: SDET SQL PRACTICAL CHECKLIST

- [ ] Write SELECT queries.
- [ ] Apply WHERE conditions.
- [ ] Use AND, OR, IN, BETWEEN and LIKE.
- [ ] Sort and paginate results.
- [ ] Use COUNT, SUM, AVG, MIN and MAX.
- [ ] Write GROUP BY and HAVING queries.
- [ ] Understand INNER and LEFT JOIN.
- [ ] Write subqueries and EXISTS.
- [ ] Handle NULL values.
- [ ] Understand primary and foreign keys.
- [ ] Validate constraints.
- [ ] Understand indexes and query plans.
- [ ] Explain transactions and ACID.
- [ ] Write CTEs and window functions.
- [ ] Validate API responses against database records.
- [ ] Write parameterized SQL in Python.
- [ ] Detect duplicate and orphan records.
- [ ] Validate create, read, update and delete operations.

## FINAL MENTOR RULE

Do not memorize SQL answers without understanding them.

For SDET interviews, you should be able to:
1. Read a business requirement.
2. Convert it into a SQL query.
3. Execute the query.
4. Explain the result.
5. Connect the result to API or application behavior.

Your PyTestForge FastAPI and SQLite project is a practical environment for demonstrating these skills.