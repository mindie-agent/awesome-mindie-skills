"""Build a MindIE acceptance record from two sanitized CSV exports (CC0-1.0)."""

import argparse
import csv
import json
import math
import re
from pathlib import Path


def rows(path, header):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != header:
            raise ValueError(f"Expected columns {header}")
        for row in reader:
            if len(row) != len(header) or not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", row[0]):
                raise ValueError(f"Invalid row at line {reader.line_num}")
            yield row


def parse(kind, raw):
    if kind == "power":
        watts = float(raw)
        if not math.isfinite(watts) or not 0 <= watts <= 1_000_000:
            raise ValueError("Invalid watts")
        return watts
    if kind == "turbo" and raw not in ("TurboAffinityEP64", "TurboAffinityEP128"):
        raise ValueError("Unknown Turbo profile")
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", raw):
        raise ValueError("Invalid specification alias")
    return raw


def prepare(kind, plan, readings, completed):
    expected, observed = {}, {}
    for slot, target in rows(plan, ["slot", "target"]):
        if slot in expected:
            raise ValueError("Duplicate planned slot")
        expected[slot] = parse(kind, target)
        if kind == "power" and expected[slot] == 0:
            raise ValueError("A power minimum must be positive")
    if not expected or (kind == "turbo" and len(set(expected.values())) != 1):
        raise ValueError("Empty plan or mixed Turbo targets")
    health = {"true": True, "false": False, "": None}
    for slot, raw, state in rows(readings, ["slot", "value", "healthy"]):
        if slot not in expected or state not in health:
            raise ValueError("Unexpected slot or invalid health")
        value = parse(kind, raw)
        if slot in observed:
            if kind != "power" or health[state] != observed[slot]["healthy"]:
                raise ValueError("Duplicate slot or inconsistent health")
            observed[slot]["value"].append(value)
        else:
            observed[slot] = {"value": [value] if kind == "power" else value,
                              "healthy": health[state]}
    return dict(kind=kind, expected=expected, observed=observed, completed=completed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=["power", "bin", "turbo"])
    parser.add_argument("plan", type=Path)
    parser.add_argument("readings", type=Path)
    parser.add_argument("--completed", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(**vars(args)), indent=2, allow_nan=False))
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
