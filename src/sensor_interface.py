"""Virtual sensor interface: validate records and add unit and alarm fields.

Usage: python src/sensor_interface.py INPUT(.csv|.json) OUTPUT.csv
Exit codes: 0 all records accepted, 1 some rejected, 2 input unusable.
Rules are described in INTERFACE_SPEC.md.
"""
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path

FIELDS = ["sample_id", "timestamp", "sensor", "value", "threshold", "status"]
# sensor: (unit, minimum, maximum). Assumed for this exercise.
SENSORS = {
    "voltage": ("V", 0, 100),
    "current": ("mA", 0, 100),
    "temperature": ("degC", -40, 125),
}
STATUSES = {"open", "pending", "closed"}


class InputError(Exception):
    """The whole input cannot be processed."""


def load(path):
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        raise InputError(f"cannot read input: {exc}")
    if not text.strip():
        raise InputError("input is empty")
    if path.suffix.lower() == ".json":
        try:
            rows = json.loads(text)
        except json.JSONDecodeError as exc:
            raise InputError(f"invalid JSON: {exc}")
        if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
            raise InputError("JSON must be a list of objects")
    elif path.suffix.lower() == ".csv":
        reader = csv.DictReader(text.splitlines())
        if sorted(reader.fieldnames or []) != sorted(FIELDS):
            raise InputError(f"CSV header must contain exactly: {', '.join(FIELDS)}")
        rows = list(reader)
    else:
        raise InputError("input must be .csv or .json")
    if not rows:
        raise InputError("input has no records")
    return rows


def to_int(raw):
    """Return an int, or None if raw is not a whole number."""
    if type(raw) is int:
        return raw
    if isinstance(raw, str) and re.fullmatch(r"-?[0-9]+", raw):
        return int(raw)
    return None


def valid_timestamp(raw):
    if not isinstance(raw, str):
        return False
    if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", raw):
        return False
    try:
        datetime.strptime(raw, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False
    return True


def check(row, seen_ids):
    """Return a list of errors for one record. Missing values are never filled in."""
    if None in row or set(row) - set(FIELDS):
        return ["unexpected extra field"]
    missing = [f for f in FIELDS if row.get(f) is None or str(row.get(f)).strip() == ""]
    if missing:
        return [f"missing {f}" for f in missing]
    errors = []
    sample_id = row["sample_id"]
    if not isinstance(sample_id, str) or not re.fullmatch(r"SAMPLE-[0-9]{4}", sample_id):
        errors.append("bad sample_id")
    elif sample_id in seen_ids:
        errors.append("duplicate sample_id")
    else:
        seen_ids.add(sample_id)
    if not valid_timestamp(row["timestamp"]):
        errors.append("bad timestamp")
    if not isinstance(row["status"], str) or row["status"] not in STATUSES:
        errors.append("unknown status")
    sensor = row["sensor"]
    if not isinstance(sensor, str) or sensor not in SENSORS:
        errors.append("unknown sensor")
        return errors
    unit, low, high = SENSORS[sensor]
    for field in ("value", "threshold"):
        number = to_int(row[field])
        if number is None:
            errors.append(f"{field} is not an integer")
        elif not low <= number <= high:
            errors.append(f"{field} outside {low}..{high} {unit}")
    return errors


def process(rows):
    accepted, rejected, seen_ids = [], [], set()
    for number, row in enumerate(rows, start=1):
        errors = check(row, seen_ids)
        if errors:
            rejected.append((number, row.get("sample_id") or "?", errors))
            continue
        value, threshold = to_int(row["value"]), to_int(row["threshold"])
        record = {f: row[f] for f in FIELDS}
        record["unit"] = SENSORS[row["sensor"]][0]
        record["alarm"] = "true" if value > threshold else "false"
        accepted.append(record)
    return accepted, rejected


def main(argv):
    if len(argv) != 3:
        print("usage: sensor_interface.py INPUT(.csv|.json) OUTPUT.csv")
        return 2
    source, target = argv[1], Path(argv[2])
    if target.resolve() == Path(source).resolve():
        print("ERROR: output must not overwrite the input")
        return 2
    try:
        accepted, rejected = process(load(source))
    except InputError as exc:
        print(f"ERROR: {exc}")
        return 2
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS + ["unit", "alarm"])
        writer.writeheader()
        writer.writerows(accepted)
    for number, sample_id, errors in rejected:
        print(f"REJECTED record {number} ({sample_id}): {'; '.join(errors)}")
    alarms = sum(r["alarm"] == "true" for r in accepted)
    print(f"accepted={len(accepted)} rejected={len(rejected)} alarms={alarms}")
    return 1 if rejected else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
