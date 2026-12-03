"""Write and read sample CSVs in a new temporary directory (Python 3.10+)."""
import csv
from pathlib import Path
import tempfile


FIELDNAMES = ["code", "place", "quantity", "note"]
ROWS = [
    {"code": "001", "place": "서울,강남", "quantity": "2", "note": '문 앞에 "조심히"'},
    {"code": "002", "place": "부산", "quantity": "3", "note": "첫째 줄\n둘째 줄"},
]


def roundtrip(path: Path, encoding: str) -> None:
    with path.open("x", encoding=encoding, newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(ROWS)
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != FIELDNAMES:
            raise ValueError("Unexpected CSV header")
        loaded = list(reader)
    if loaded != ROWS:
        raise ValueError("CSV roundtrip changed data")
    total = sum(int(row["quantity"]) for row in loaded)
    print(f"{path.name}: records={len(loaded)}, total={total}, first_code={loaded[0]['code']}")
    print(f"second note: {loaded[1]['note']!r}")


def main() -> None:
    folder = Path(tempfile.mkdtemp(prefix="csv-roundtrip-"))
    print(f"Output folder: {folder}")
    roundtrip(folder / "plain.csv", "utf-8")
    roundtrip(folder / "with-bom.csv", "utf-8-sig")


if __name__ == "__main__":
    main()
