"""Compare fixed-offset datetimes without changing system settings (Python 3.10+)."""
from datetime import datetime, timedelta, timezone

KST_OFFSET = timezone(timedelta(hours=9), name="UTC+09:00")


def require_aware(text: str) -> datetime:
    value = datetime.fromisoformat(text)
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("UTC offset is required")
    return value


def main() -> None:
    utc_value = require_aware("2026-12-08T15:30:00+00:00")
    local_value = utc_value.astimezone(KST_OFFSET)
    print("UTC:", utc_value.isoformat())
    print("UTC+09:00:", local_value.isoformat())
    print("same instant:", utc_value == local_value)
    print("difference seconds:", (local_value - utc_value).total_seconds())
    print("local date:", local_value.date().isoformat())
    wrong = utc_value.replace(tzinfo=KST_OFFSET)
    print("replace result:", wrong.isoformat())
    print("replace same instant:", wrong == utc_value)
    if local_value.astimezone(timezone.utc) != utc_value:
        raise AssertionError("UTC roundtrip failed")
    naive = datetime(2026, 12, 8, 15, 30)
    try:
        _ = naive < utc_value
    except TypeError:
        print("naive ordering: TypeError")
    else:
        raise AssertionError("Naive/aware ordering unexpectedly succeeded")
    try:
        require_aware("2026-12-08T15:30:00")
    except ValueError:
        print("offset-free input: rejected")
    else:
        raise AssertionError("Offset-free input unexpectedly accepted")


if __name__ == "__main__":
    main()
