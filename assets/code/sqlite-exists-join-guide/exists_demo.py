"""Compare JOIN and correlated EXISTS using an in-memory SQLite database."""
import sqlite3
from contextlib import closing

SCHEMA = """
CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    status TEXT NOT NULL
);
"""
JOIN_SQL = """
SELECT c.id, c.name
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.id
WHERE o.status = 'paid'
ORDER BY c.id, o.id;
"""
EXISTS_SQL = """
SELECT c.id, c.name
FROM customers AS c
WHERE EXISTS (
    SELECT 1 FROM orders AS o
    WHERE o.customer_id = c.id AND o.status = 'paid'
)
ORDER BY c.id;
"""
UNLINKED_SQL = """
SELECT c.id, c.name
FROM customers AS c
WHERE EXISTS (SELECT 1 FROM orders AS o WHERE o.status = 'paid')
ORDER BY c.id;
"""
NOT_EXISTS_SQL = EXISTS_SQL.replace('WHERE EXISTS (', 'WHERE NOT EXISTS (')
CUSTOMERS = [(1, 'Ada'), (2, 'Bob'), (3, 'Cleo')]
ORDERS = [(101, 1, 'paid'), (102, 1, 'paid'), (103, 2, 'cancelled')]


def main():
    with closing(sqlite3.connect(':memory:')) as con:
        con.executescript(SCHEMA)
        con.executemany('INSERT INTO customers VALUES (?, ?)', CUSTOMERS)
        con.executemany('INSERT INTO orders VALUES (?, ?, ?)', ORDERS)
        for label, sql in (('JOIN', JOIN_SQL), ('EXISTS', EXISTS_SQL),
                           ('UNLINKED', UNLINKED_SQL), ('NOT EXISTS', NOT_EXISTS_SQL)):
            print(label, con.execute(sql).fetchall())
        print('SELECT NULL', con.execute('SELECT EXISTS(SELECT NULL)').fetchone()[0])
        print('NO ROWS', con.execute('SELECT EXISTS(SELECT 1 WHERE 0)').fetchone()[0])


if __name__ == '__main__':
    main()
