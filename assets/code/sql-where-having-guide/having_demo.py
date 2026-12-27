"""Compare row and group filters in an in-memory SQLite database."""
import sqlite3

SCHEMA = """
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer TEXT NOT NULL,
    amount INTEGER NOT NULL,
    status TEXT NOT NULL
);
INSERT INTO orders VALUES
    (1, 'Ada', 60, 'paid'),
    (2, 'Ada', 50, 'paid'),
    (3, 'Ada', 100, 'cancelled'),
    (4, 'Bob', 120, 'paid'),
    (5, 'Cleo', 40, 'paid'),
    (6, 'Cleo', 30, 'paid');
"""

PAID_SQL = """
SELECT customer, SUM(amount) AS total_amount
FROM orders
WHERE status = 'paid'
GROUP BY customer
ORDER BY customer;
"""

HAVING_SQL = """
SELECT customer, SUM(amount) AS total_amount
FROM orders
WHERE status = 'paid'
GROUP BY customer
HAVING SUM(amount) >= 100
ORDER BY customer;
"""

ROW_SQL = """
SELECT customer, SUM(amount) AS total_amount
FROM orders
WHERE status = 'paid' AND amount >= 100
GROUP BY customer
ORDER BY customer;
"""

ALL_SQL = """
SELECT customer, SUM(amount) AS total_amount
FROM orders
GROUP BY customer
HAVING SUM(amount) >= 100
ORDER BY customer;
"""


def main():
    db = sqlite3.connect(":memory:")
    try:
        db.executescript(SCHEMA)
        for label, sql in (("paid_totals", PAID_SQL), ("paid_over100", HAVING_SQL),
                           ("row_over100", ROW_SQL), ("all_over100", ALL_SQL)):
            print(label, db.execute(sql).fetchall())
    finally:
        db.close()


if __name__ == "__main__":
    main()
