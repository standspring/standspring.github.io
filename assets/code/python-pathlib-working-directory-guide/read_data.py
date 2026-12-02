"""Compare a caller-relative input with a file beside this script (Python 3.10+)."""
from pathlib import Path
import sys


def show(label: str, path: Path) -> None:
    print(f"{label} path: {path.resolve()}")
    try:
        text = path.read_text(encoding="utf-8-sig").strip()
    except FileNotFoundError:
        print(f"{label} value: MISSING")
    except (OSError, UnicodeError) as exc:
        print(f"{label} value: ERROR ({type(exc).__name__})")
    else:
        print(f"{label} value: {text}")


def main() -> int:
    if len(sys.argv) > 2:
        print("Usage: python read_data.py [input-file]", file=sys.stderr)
        return 2
    caller_input = Path(sys.argv[1]) if len(sys.argv) == 2 else Path("data.txt")
    beside_script = Path(__file__).resolve().parent / "data.txt"
    print(f"cwd: {Path.cwd()}")
    show("caller", caller_input)
    show("script", beside_script)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
