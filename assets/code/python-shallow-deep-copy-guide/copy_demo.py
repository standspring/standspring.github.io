"""Compare assignment, shallow copy, and deepcopy in memory (Python 3.10+)."""
from copy import deepcopy


def make_order() -> list[dict[str, object]]:
    return [{"name": "pen", "quantity": 2}]


def main() -> None:
    original = make_order()
    alias = original
    shallow = original.copy()
    deep = deepcopy(original)
    print("alias is original:", alias is original)
    print("shallow is original:", shallow is original)
    print("shallow item is original item:", shallow[0] is original[0])
    print("deep item is original item:", deep[0] is original[0])
    shallow[0]["quantity"] = 9
    print("after shallow item edit:", original[0]["quantity"], deep[0]["quantity"])
    shallow.append({"name": "notebook", "quantity": 1})
    print("lengths original/shallow/deep:", len(original), len(shallow), len(deep))
    deep[0]["quantity"] = 7
    print("after deep item edit:", original[0]["quantity"], deep[0]["quantity"])
    if not (alias is original and shallow is not original and shallow[0] is original[0]):
        raise AssertionError("Unexpected shallow-copy relationships")
    if deep[0] is original[0] or original[0]["quantity"] != 9 or deep[0]["quantity"] != 7:
        raise AssertionError("Unexpected deep-copy behavior")
    if (len(original), len(shallow), len(deep)) != (1, 2, 1):
        raise AssertionError("Outer-list append affected another list")


if __name__ == "__main__":
    main()
