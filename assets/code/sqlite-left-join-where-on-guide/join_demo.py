"""Compare ON and WHERE filters with a small in-memory SQLite database."""

import sqlite3


QUERIES = {
    "base": """
        SELECT c.id, o.id AS order_id, o.status
        FROM customers AS c
        LEFT JOIN orders AS o ON o.customer_id = c.id
        ORDER BY c.id, o.id
    """,
    "where": """
        SELECT c.id, o.id AS order_id, o.status
        FROM customers AS c
        LEFT JOIN orders AS o ON o.customer_id = c.id
        WHERE o.status = 'paid'
        ORDER BY c.id, o.id
    """,
    "on": """
        SELECT c.id, o.id AS order_id, o.status
        FROM customers AS c
        LEFT JOIN orders AS o
          ON o.customer_id = c.id AND o.status = 'paid'
        ORDER BY c.id, o.id
    """,
    "where_or_null": """
        SELECT c.id, o.id AS order_id, o.status
        FROM customers AS c
        LEFT JOIN orders AS o ON o.customer_id = c.id
        WHERE o.status = 'paid' OR o.id IS NULL
        ORDER BY c.id, o.id
    """,
}


def create_demo():
    con = sqlite3.connect(":memory:")
    con.executescript("""
        CREATE TABLE customers (id INTEGER PRIMARY KEY);
        INSERT INTO customers VALUES (1), (2), (3);
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            status TEXT NOT NULL
        );
        INSERT INTO orders VALUES (101, 1, 'paid'), (102, 2, 'pending');
    """)
    return con


def main():
    con = create_demo()
    try:
        for name, sql in QUERIES.items():
            print(f"{name}: {con.execute(sql).fetchall()}")
    finally:
        con.close()


if __name__ == "__main__":
    main()
