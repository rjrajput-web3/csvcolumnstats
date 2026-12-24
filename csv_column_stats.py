#!/usr/bin/env python3
"""Summarize the columns of a CSV file without printing cell values.

For each column it reports how many values are present, missing, and
distinct, plus min/max/mean when every present value is numeric.
Only counts and numeric aggregates are printed, never raw cell text,
so it is safe to run on files that contain names or emails.

Exit codes: 0 = clean, 1 = ragged rows found (stats still printed),
2 = usage or input error.
"""

import argparse
import csv
import sys


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description="Summarize CSV columns without printing cell values."
    )
    parser.add_argument("path", help="CSV file to read, or - for stdin")
    parser.add_argument(
        "--delimiter",
        default=",",
        help="field delimiter, one character (default: ,)",
    )
    args = parser.parse_args(argv)
    if len(args.delimiter) != 1:
        parser.error("--delimiter must be exactly one character")
    return args


def summarize(rows, fieldnames):
    stats = {
        name: {"present": 0, "missing": 0, "distinct": set(), "numbers": []}
        for name in fieldnames
    }
    ragged = 0
    total = 0
    for row in rows:
        total += 1
        if None in row or any(row[name] is None for name in fieldnames):
            ragged += 1
        for name in fieldnames:
            value = row.get(name)
            if value is None or value.strip() == "":
                stats[name]["missing"] += 1
                continue
            stats[name]["present"] += 1
            stats[name]["distinct"].add(value)
            try:
                stats[name]["numbers"].append(float(value))
            except ValueError:
                pass
    return total, ragged, stats


def main(argv=None):
    args = parse_args(argv)
    if args.path == "-":
        handle = sys.stdin
        close = False
    else:
        try:
            handle = open(args.path, newline="", encoding="utf-8")
        except OSError as exc:
            print(f"error: cannot open {args.path}: {exc.strerror}", file=sys.stderr)
            return 2
        close = True
    try:
        reader = csv.DictReader(handle, delimiter=args.delimiter)
        fieldnames = reader.fieldnames
        if not fieldnames:
            print("error: no header row found", file=sys.stderr)
            return 2
        if len(set(fieldnames)) != len(fieldnames):
            print("error: duplicate column names in header", file=sys.stderr)
            return 2
        try:
            total, ragged, stats = summarize(reader, fieldnames)
        except (csv.Error, UnicodeDecodeError) as exc:
            print(f"error: could not parse CSV: {exc}", file=sys.stderr)
            return 2
    finally:
        if close:
            handle.close()

    print(f"rows: {total}")
    print(f"columns: {len(fieldnames)}")
    if ragged:
        print(f"ragged rows: {ragged}")
    for name in fieldnames:
        col = stats[name]
        line = (
            f"{name}: present={col['present']} missing={col['missing']} "
            f"distinct={len(col['distinct'])}"
        )
        numbers = col["numbers"]
        if numbers and len(numbers) == col["present"]:
            mean = sum(numbers) / len(numbers)
            line += f" min={min(numbers):g} max={max(numbers):g} mean={mean:.2f}"
        print(line)
    return 1 if ragged else 0


if __name__ == "__main__":
    sys.exit(main())
