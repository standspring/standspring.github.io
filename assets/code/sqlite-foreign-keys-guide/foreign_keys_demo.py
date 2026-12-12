"""Python 3.12+: foreign-key enforcement in independent in-memory databases."""

import sqlite3
from contextlib import closing


def foreign_keys_enabled(con):
    row = con.execute("PRAGMA foreign_keys").fetchone()
    if row is None:
        raise RuntimeError("SQLite foreign-key support is unavailable")
    return row[0]


def new_database(enabled):
    con = sqlite3.connect(":memory:", autocommit=True)
    try:
        con.execute("PRAGMA foreign_keys = ON" if enabled else "PRAGMA foreign_keys = OFF")
        if foreign_keys_enabled(con) != int(enabled):
            raise RuntimeError("Foreign-key setting did not take effect")
        con.execute("CREATE TABLE customers (id INTEGER PRIMARY KEY)")
        con.execute("""CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL REFERENCES customers(id)
        )""")
        con.execute("INSERT INTO customers (id) VALUES (1)")
        return con
    except Exception:
        con.close()
        raise


def main():
    with closing(new_database(False)) as con:
        con.execute("INSERT INTO orders (id, customer_id) VALUES (?, ?)", (101, 999))
        print("OFF orders:", con.execute("SELECT id, customer_id FROM orders").fetchall())
        con.execute("PRAGMA foreign_keys = ON")
        print("enabled later:", foreign_keys_enabled(con))
        print("existing violations:", con.execute("PRAGMA foreign_key_check").fetchall())

    with closing(new_database(True)) as con:
        print("ON state:", foreign_keys_enabled(con))
        try:
            con.execute("INSERT INTO orders (id, customer_id) VALUES (?, ?)", (101, 999))
        except sqlite3.IntegrityError:
            print("missing customer: IntegrityError")
        con.execute("INSERT INTO orders (id, customer_id) VALUES (?, ?)", (102, 1))
        print("ON orders:", con.execute("SELECT id, customer_id FROM orders").fetchall())
        print("clean check:", con.execute("PRAGMA foreign_key_check").fetchall())

    with closing(new_database(False)) as con:
        con.execute("BEGIN")
        con.execute("PRAGMA foreign_keys = ON")
        print("ON inside BEGIN:", foreign_keys_enabled(con))
        con.execute("ROLLBACK")
        con.execute("PRAGMA foreign_keys = ON")
        print("ON after ROLLBACK:", foreign_keys_enabled(con))


if __name__ == "__main__":
    main()
