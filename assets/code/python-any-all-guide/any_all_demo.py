"""Compare empty inputs and predicate evaluation without external I/O."""


def trace_check(operation, eager=False):
    seen = []

    def positive(number):
        seen.append(number)
        return number > 0

    numbers = [0, 3, 5]
    checks = ([positive(n) for n in numbers] if eager
              else (positive(n) for n in numbers))
    return operation(checks), seen


def main():
    print("empty any", any([]))
    print("empty all", all([]))
    for fields in ([], ["Ada", "Seoul"], ["Ada", ""]):
        print("fields", fields, "all", all(fields),
              "required", bool(fields) and all(fields))
    for operation in (any, all):
        for eager in (False, True):
            result, seen = trace_check(operation, eager)
            print(operation.__name__, "list" if eager else "generator",
                  result, "seen", seen)


if __name__ == "__main__":
    main()
