"""Demonstrate explicit SQLite transactions in a new temporary DB (Python 3.12+)."""
from pathlib import Path
import sqlite3
import tempfile


def snapshot(con: sqlite3.Connection) -> list[tuple[str, int]]:
    return con.execute("SELECT name, quantity FROM stock ORDER BY name").fetchall()


def move_stock(con: sqlite3.Connection, *, fail_after_first: bool = False) -> None:
    """Move a fixed 30 demo units from A to B on an idle connection."""
    con.execute("BEGIN")
    try:
        first = con.execute("UPDATE stock SET quantity = quantity - ? WHERE name = ?", (30, "A"))
        if first.rowcount != 1:
            raise ValueError("Source row missing")
        if fail_after_first:
            raise RuntimeError("simulated failure")
        second = con.execute("UPDATE stock SET quantity = quantity + ? WHERE name = ?", (30, "B"))
        if second.rowcount != 1:
            raise ValueError("Destination row missing")
        con.execute("COMMIT")
    except BaseException:
        if con.in_transaction:
            con.execute("ROLLBACK")
        raise


def main() -> None:
    folder = Path(tempfile.mkdtemp(prefix="sqlite-transaction-"))
    path = folder / "demo.sqlite3"
    print(f"Database: {path}")
    con = sqlite3.connect(path, autocommit=True)
    try:
        con.execute("CREATE TABLE stock(name TEXT PRIMARY KEY, quantity INTEGER NOT NULL CHECK(quantity >= 0))")
        con.executemany("INSERT INTO stock VALUES (?, ?)", [("A", 100), ("B", 50)])
        print("before:", snapshot(con))
        try:
            move_stock(con, fail_after_first=True)
        except RuntimeError as exc:
            print("caught:", exc)
        if snapshot(con) != [("A", 100), ("B", 50)]:
            raise AssertionError("Rollback did not restore original values")
        print("after rollback:", snapshot(con))
        move_stock(con)
        print("after commit:", snapshot(con))
    finally:
        con.close()
    check = sqlite3.connect(path, autocommit=True)
    try:
        saved = snapshot(check)
        if saved != [("A", 70), ("B", 80)]:
            raise AssertionError("Committed values were not retained")
        print("reopened:", saved)
    finally:
        check.close()


if __name__ == "__main__":
    main()
