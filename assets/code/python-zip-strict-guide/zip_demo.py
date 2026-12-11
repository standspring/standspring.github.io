"""Python 3.10+: compare truncation, strict iteration, and padding in memory."""

from itertools import zip_longest


def make_rows(names, quantities):
    """Fully check finite inputs before returning any rows to the caller."""
    return list(zip(names, quantities, strict=True))


def main():
    names = ["pen", "cup", "bag"]
    quantities = [2, 1]

    print("default:", list(zip(names, quantities)))

    processed = []
    try:
        for row in zip(names, quantities, strict=True):
            processed.append(row)
    except ValueError:
        print("strict error: ValueError")
    print("already processed:", processed)

    ready = []
    try:
        ready = make_rows(names, quantities)
    except ValueError:
        print("prepare error: ValueError")
    print("ready after error:", ready)

    print("equal lengths:", make_rows(names, [2, 1, 3]))
    print("padded:", list(zip_longest(names, quantities, fillvalue=None)))


if __name__ == "__main__":
    main()
