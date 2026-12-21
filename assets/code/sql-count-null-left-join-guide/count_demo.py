"""Run a COUNT and LEFT JOIN example in an in-memory SQLite database."""
import sqlite3

SCHEMA = """
CREATE TABLE customers (id INTEGER PRIMARY KEY);
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    memo TEXT
);
INSERT INTO customers VALUES (1), (2), (3);
INSERT INTO orders VALUES
    (101, 1, 'gift'), (102, 1, NULL), (103, 2, NULL);
"""

TOTAL_SQL = "SELECT COUNT(*), COUNT(memo) FROM orders;"
JOIN_SQL = """
SELECT c.id, o.id, o.memo
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.id
ORDER BY c.id, o.id;
"""
GROUP_SQL = """
SELECT c.id,
       COUNT(*) AS joined_rows,
       COUNT(o.id) AS order_count,
       COUNT(o.memo) AS memo_count
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.id
GROUP BY c.id
ORDER BY c.id;
"""
EMPTY_SQL = "SELECT COUNT(*), COUNT(memo) FROM orders WHERE 0;"


def main():
    db = sqlite3.connect(":memory:")
    try:
        db.executescript(SCHEMA)
        for label, sql in (("orders", TOTAL_SQL), ("joined", JOIN_SQL),
                           ("grouped", GROUP_SQL), ("empty", EMPTY_SQL)):
            print(label, db.execute(sql).fetchall())
    finally:
        db.close()


if __name__ == "__main__":
    main()
