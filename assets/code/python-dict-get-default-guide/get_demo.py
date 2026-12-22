"""Compare missing keys, None, and false values using an ordinary dict."""


def retries_or_default(config, default=3):
    value = config.get("retries")
    return default if value is None else value


def main():
    cases = [
        ("missing", {}),
        ("none", {"retries": None}),
        ("zero", {"retries": 0}),
        ("empty", {"retries": ""}),
        ("false", {"retries": False}),
        ("two", {"retries": 2}),
    ]
    for label, config in cases:
        via_get = config.get("retries", 3)
        via_or = config.get("retries") or 3
        via_none = retries_or_default(config)
        print(label, repr(via_get), repr(via_or), repr(via_none))

    config = {}
    print("read", config.get("retries", 3), config)
    print("present", "retries" in {"retries": None})

    calls = []

    def build_default():
        calls.append("built")
        return 3

    config = {"retries": 0}
    result = config.get("retries", build_default())
    print("eager", result, calls)

    calls.clear()
    if "retries" in config:
        result = config["retries"]
    else:
        result = build_default()
    print("conditional", result, calls)


if __name__ == "__main__":
    main()
