"""Compare list mutation, return values, and stable sorting keys."""


def records():
    return [
        {"name": "Bora", "score": 90},
        {"name": "Dami", "score": 80},
        {"name": "Ara", "score": 90},
    ]


def score_order(rows):
    return sorted(rows, key=lambda row: row["score"], reverse=True)


def score_name_order(rows):
    return sorted(rows, key=lambda row: (-row["score"], row["name"]))


def main():
    values = [3, 1, 2]
    ordered = sorted(values)
    print("sorted original:", values)
    print("sorted result:", ordered)
    print("new list:", ordered is not values)

    alias = values
    result = values.sort()
    print("sort original:", values)
    print("sort return:", result)
    print("alias sees:", alias)

    rows = records()
    ranked = score_order(rows)
    print("score only:", [row["name"] for row in ranked])
    print("score then name:", [row["name"] for row in score_name_order(rows)])
    print("records original:", [row["name"] for row in rows])
    print("shared first record:", ranked[0] is rows[0])


if __name__ == "__main__":
    main()
