"""Compare UNION and UNION ALL in an in-memory SQLite database."""
import sqlite3

SCHEMA = """
CREATE TABLE week1 (item TEXT NOT NULL, qty INTEGER NOT NULL);
CREATE TABLE week2 (item TEXT NOT NULL, qty INTEGER NOT NULL);
INSERT INTO week1 VALUES ('apple', 2), ('pear', 1);
INSERT INTO week2 VALUES ('apple', 2), ('apple', 5), ('banana', 3);
"""

ALL_SQL = """
SELECT item, qty FROM week1
UNION ALL
SELECT item, qty FROM week2
ORDER BY item, qty;
"""

UNION_SQL = """
SELECT item, qty FROM week1
UNION
SELECT item, qty FROM week2
ORDER BY item, qty;
"""

TOTAL_SQL = """
SELECT item, SUM(qty) AS total_qty
FROM (
    SELECT item, qty FROM week1
    UNION ALL
    SELECT item, qty FROM week2
) AS combined
GROUP BY item
ORDER BY item;
"""


def main():
    db = sqlite3.connect(":memory:")
    try:
        db.executescript(SCHEMA)
        for label, sql in (("UNION ALL", ALL_SQL), ("UNION", UNION_SQL)):
            rows = db.execute(sql).fetchall()
            print(label, rows)
            print("rows", len(rows), "total_qty", sum(qty for _, qty in rows))
        print("by_item", db.execute(TOTAL_SQL).fetchall())
    finally:
        db.close()


if __name__ == "__main__":
    main()
