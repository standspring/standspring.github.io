"""Compare character stripping and exact affix removal; no files are changed."""


def main():
    name = "report.txt"
    print("rstrip", repr(name.rstrip(".txt")))
    print("removesuffix", repr(name.removesuffix(".txt")))
    print("original", repr(name))

    host = "www.world.com"
    print("lstrip", repr(host.lstrip("www.")))
    print("removeprefix", repr(host.removeprefix("www.")))

    print("once", repr("report.txt.txt".removesuffix(".txt")))
    print("missing", repr("report.csv".removesuffix(".txt")))
    print("case", repr("report.TXT".removesuffix(".txt")))

    text = "  report.txt \n"
    print("raw_suffix", repr(text.removesuffix(".txt")))
    print("strip", repr(text.strip()))
    print("normalized", repr(text.strip().removesuffix(".txt")))


if __name__ == "__main__":
    main()
