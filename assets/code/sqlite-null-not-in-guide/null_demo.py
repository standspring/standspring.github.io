"""Compare NULL predicates and anti-joins using an in-memory SQLite database."""

import sqlite3


def create_demo():
    con = sqlite3.connect(":memory:")
    con.executescript("""
        CREATE TABLE customers (
            id INTEGER PRIMARY KEY,
            email TEXT
        );
        INSERT INTO customers VALUES
            (1, 'one@example.com'), (2, NULL), (3, '');
        CREATE TABLE blocked (customer_id INTEGER);
        INSERT INTO blocked VALUES (2), (NULL);
    """)
    return con


def ids(con, sql):
    return [row[0] for row in con.execute(sql)]


def main():
    con = create_demo()
    try:
        print("email = NULL:", ids(con,
              "SELECT id FROM customers WHERE email = NULL ORDER BY id"))
        print("email IS NULL:", ids(con,
              "SELECT id FROM customers WHERE email IS NULL ORDER BY id"))
        print("email = '':", ids(con,
              "SELECT id FROM customers WHERE email = '' ORDER BY id"))
        print("email <> '':", ids(con,
              "SELECT id FROM customers WHERE email <> '' ORDER BY id"))
        print("comparison:", con.execute(
              "SELECT 1 NOT IN (2, NULL), 2 NOT IN (2, NULL)").fetchone())
        print("NOT IN:", ids(con, """
            SELECT id FROM customers
            WHERE id NOT IN (SELECT customer_id FROM blocked)
            ORDER BY id
        """))
        print("filtered NOT IN:", ids(con, """
            SELECT id FROM customers
            WHERE id NOT IN (
                SELECT customer_id FROM blocked WHERE customer_id IS NOT NULL
            )
            ORDER BY id
        """))
        print("NOT EXISTS:", ids(con, """
            SELECT c.id FROM customers AS c
            WHERE NOT EXISTS (
                SELECT 1 FROM blocked AS b WHERE b.customer_id = c.id
            )
            ORDER BY c.id
        """))
    finally:
        con.close()


if __name__ == "__main__":
    main()
