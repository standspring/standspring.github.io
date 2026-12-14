"""Python 3.10+: compare shared defaults, fresh lists, and explicit inputs."""

from dataclasses import dataclass, field


def append_bad(item, items=[]):
    items.append(item)
    return items


def append_good(item, items=None):
    if items is None:
        items = []
    items.append(item)
    return items


def append_copy(item, items=None):
    result = [] if items is None else list(items)
    result.append(item)
    return result


@dataclass
class Basket:
    items: list[str] = field(default_factory=list)


def main():
    bad_a = append_bad("pen")
    print("bad first:", bad_a)
    bad_b = append_bad("cup")
    print("bad second:", bad_b)
    print("bad first now:", bad_a)
    print("bad same object:", bad_a is bad_b)

    good_a = append_good("pen")
    good_b = append_good("cup")
    print("good lists:", good_a, good_b)
    print("good same object:", good_a is good_b)

    provided = []
    returned = append_good("pen", provided)
    print("explicit input:", provided)
    print("returned is input:", returned is provided)
    copied = append_copy("cup", provided)
    print("copy result:", copied)
    print("input after copy:", provided)

    left, right = Basket(), Basket()
    left.items.append("pen")
    print("dataclass lists:", left.items, right.items)
    print("dataclass same object:", left.items is right.items)


if __name__ == "__main__":
    main()
