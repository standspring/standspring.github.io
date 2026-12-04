"""Preview a UTF-8 text file without modifying it (Python 3.10+)."""
import argparse
from itertools import islice
from pathlib import Path
import sys


def line_count(value: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("lines must be an integer") from exc
    if not 1 <= number <= 1000:
        raise argparse.ArgumentTypeError("lines must be between 1 and 1000")
    return number


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Preview a UTF-8 text file.", allow_abbrev=False
    )
    parser.add_argument("input", type=Path, help="input file (UTF-8, optional BOM)")
    parser.add_argument("--lines", type=line_count, default=3, help="lines to show: 1..1000 (default: 3)")
    parser.add_argument("--verbose", action="store_true", help="show path and selected limit on stderr")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        if args.verbose:
            print(f"input={args.input.resolve()}, lines={args.lines}", file=sys.stderr)
        with args.input.open("r", encoding="utf-8-sig") as stream:
            for number, line in enumerate(islice(stream, args.lines), start=1):
                print(f"{number}: {line.rstrip(chr(10))}")
    except (OSError, UnicodeError) as exc:
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
