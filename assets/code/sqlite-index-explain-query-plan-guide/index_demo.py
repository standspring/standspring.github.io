"""Compare SQLite query plans in memory (Python 3.10+ with sqlite3)."""
import sqlite3

QUERY = "SELECT name, quantity FROM products WHERE code = ?"
PARAMETERS = ("P04217",)


def plan_details(con: sqlite3.Connection) -> list[str]:
    return [row[3] for row in con.execute("EXPLAIN QUERY PLAN " + QUERY, PARAMETERS)]


def main() -> None:
    print("SQLite:", sqlite3.sqlite_version)
    con = sqlite3.connect(":memory:")
    try:
        con.execute("""CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            code TEXT NOT NULL,
            name TEXT NOT NULL,
            quantity INTEGER NOT NULL
        )""")
        con.executemany(
            "INSERT INTO products(code, name, quantity) VALUES (?, ?, ?)",
            ((f"P{i:05d}", f"Product {i:05d}", i % 100) for i in range(10000)),
        )
        con.commit()
        print("rows:", con.execute("SELECT count(*) FROM products").fetchone()[0])
        before_plan = plan_details(con)
        before = con.execute(QUERY, PARAMETERS).fetchall()
        con.execute("CREATE INDEX idx_products_code ON products(code)")
        con.execute("ANALYZE")
        con.commit()
        after_plan = plan_details(con)
        after = con.execute(QUERY, PARAMETERS).fetchall()
        for detail in before_plan:
            print("before:", detail)
        for detail in after_plan:
            print("after:", detail)
        print("result:", after)
        print("same result:", before == after)
        if before != [("Product 04217", 17)] or after != before:
            raise AssertionError("Query result changed")
    finally:
        con.close()


if __name__ == "__main__":
    main()
