"""Validate one symbol's intraday bars, using IST session boundaries."""
import argparse
import csv
import json
import math
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
FIELDS = "timestamp open high low close volume".split()


def grid(minutes):
    if minutes not in (5, 15, 30, 60):
        raise ValueError("Choose 5, 15, 30 or 60 minutes")
    return set(range(555, 930, minutes))


def audit(stream, minutes=15, *, close_times=False):
    expected = grid(minutes)
    # The last 30- and 60-minute bars are truncated at the session close.
    if close_times:
        expected = {min(start + minutes, 930) for start in expected}
    reader = csv.DictReader(stream, strict=True)
    if reader.fieldnames != FIELDS:
        raise ValueError("Expected header " + ",".join(FIELDS))
    issues, days, previous = [], {}, None
    for row in reader:
        line = reader.line_num
        try:
            if None in row or None in row.values():
                raise ValueError("wrong field count")
            raw = row["timestamp"].strip()
            if len(raw) < 16 or raw[10] not in " T":
                raise ValueError("expected a date and time")
            stamp = datetime.fromisoformat(raw)
            stamp = stamp.astimezone(IST) if stamp.tzinfo else stamp.replace(tzinfo=IST)
            if previous and stamp < previous:
                issues.append(f"line {line}: out of order")
            previous = stamp
            minute = stamp.hour * 60 + stamp.minute
            if minute not in expected or stamp.second or stamp.microsecond:
                raise ValueError("outside session or off grid")
            seen = days.setdefault(stamp.date(), set())
            if minute in seen:
                issues.append(f"line {line}: duplicate")
            seen.add(minute)
            o, h, low, c, v = (float(row[k]) for k in FIELDS[1:])
            if not all(map(math.isfinite, (o, h, low, c, v))):
                raise ValueError("nonfinite number")
            if not 0 < low <= min(o, c) <= max(o, c) <= h:
                issues.append(f"line {line}: inconsistent OHLC")
            if v < 0 or not v.is_integer():
                issues.append(f"line {line}: invalid volume")
        except ValueError as error:
            issues.append(f"line {line}: {error}")
    if not days:
        issues.append("no on-grid bars")
    for day, seen in sorted(days.items()):
        missing = sorted(expected - seen)
        if missing:
            times = ", ".join(f"{m//60:02}:{m%60:02}" for m in missing)
            issues.append(f"{day}: missing {times} IST")
    return issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--minutes", type=int, choices=(5, 15, 30, 60), default=15)
    parser.add_argument("--close-times", action="store_true",
                        help="Expect bar closing timestamps instead of opening times")
    parser.add_argument("--json", action="store_true", help="Emit a JSON report")
    args = parser.parse_args()
    try:
        with open(args.file, encoding="utf-8-sig", newline="") as stream:
            findings = audit(stream, args.minutes, close_times=args.close_times)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps({"ok": not findings, "minutes": args.minutes,
                          "timestamp": "close" if args.close_times else "open",
                          "issues": findings}))
    else:
        print("\n".join(findings) or "OK")
    raise SystemExit(int(bool(findings)))
