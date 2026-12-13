"""Python 3.10+: observe generator consumption using only in-memory values."""


def numbers():
    for value in (10, 20, 30):
        yield value


def main():
    g = numbers()
    print("iter(g) is g:", iter(g) is g)
    print("first sum:", sum(g))
    print("second sum:", sum(g))
    print("bool after exhaustion:", bool(g))
    print("next after exhaustion:", next(g, "END"))

    partial = numbers()
    print("one item:", next(partial))
    print("remaining:", list(partial))
    print("remaining again:", list(partial))

    print("fresh sums:", sum(numbers()), sum(numbers()))
    cached = list(numbers())
    print("cached sums:", sum(cached), sum(cached))

    source = [10, 20, 30]
    iterator = iter(source)
    print("list iterator first:", list(iterator))
    print("list iterator second:", list(iterator))
    print("source unchanged:", source)


if __name__ == "__main__":
    main()
