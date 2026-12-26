"""Show the retention policy of a bounded deque using in-memory values."""
from collections import deque


def main():
    recent = deque(maxlen=3)
    print("start", list(recent), "length", len(recent), "maxlen", recent.maxlen)
    for event in ["A", "B", "C", "D"]:
        recent.append(event)
        print("append", event, list(recent))

    recent.appendleft("X")
    print("appendleft", list(recent))

    try:
        recent.insert(1, "Y")
    except IndexError as error:
        print("insert", type(error).__name__)
    print("after_insert", list(recent))

    zero = deque(maxlen=0)
    zero.append("A")
    print("zero", list(zero))


if __name__ == "__main__":
    main()
