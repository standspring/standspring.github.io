"""Demonstrate file cleanup and exception propagation in a temporary folder."""

from contextlib import contextmanager
from pathlib import Path
import tempfile


@contextmanager
def managed(events):
    events.append("enter")
    try:
        yield "resource"
    finally:
        events.append("cleanup")


def file_demo(path):
    with path.open("w", encoding="utf-8") as normal:
        normal.write("normal\n")
    print("normal closed:", normal.closed)

    try:
        with path.open("w", encoding="utf-8") as handle:
            handle.write("first\n")
            raise ValueError("demo failure")
    except ValueError:
        print("caught: ValueError")

    print("error closed:", handle.closed)
    print("saved content:", repr(path.read_text(encoding="utf-8")))
    try:
        handle.write("later\n")
    except ValueError:
        print("write after close: ValueError")


def main():
    with tempfile.TemporaryDirectory(prefix="python-with-demo-") as folder:
        demo_root = Path(folder).resolve()
        # Cleanup stays within this newly allocated system temporary directory.
        assert demo_root.parent == Path(tempfile.gettempdir()).resolve()
        file_demo(demo_root / "note.txt")

    events = []
    try:
        with managed(events) as value:
            events.append("body")
            assert value == "resource"
            raise ValueError("demo failure")
    except ValueError:
        events.append("caught ValueError")
    print("events:", events)


if __name__ == "__main__":
    main()
