"""Shared deterministic I/O. Run scripts from the repository root."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from collections import defaultdict
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "sources"
INPUTS = ROOT / "data" / "inputs"
RESULTS = ROOT / "results"
RECORDS = ROOT / "data" / "records"
REVIEW = ROOT / "review"
AS_OF = date(2026, 12, 16)
START = date(2015, 11, 4)
TRANSITION = date(2025, 3, 14)
CUTS = (100, 250, 500, 1000, 5000)
D = Decimal


def period(day):
    """Never give an imprecise date an invented day."""
    if not day:
        return "unknown"
    low = day + {4: "-01-01", 7: "-01", 10: ""}[len(day)]
    high = day + {4: "-12-31", 7: "-31", 10: ""}[len(day)]
    for threshold in (START, TRANSITION):
        if low < threshold.isoformat() <= high:
            return "boundary"
    if low < START.isoformat():
        return "pre-period"
    return "Trudeau" if low < TRANSITION.isoformat() else "Carney"


def digest(path):
    with Path(path).open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def number(x):
    if x in (None, ""):
        return None
    v = D(str(x))
    if not v.is_finite():
        raise ValueError(f"non-finite value {x!r}")
    return v


def fmt(x, places=2):
    if x is None or x == "":
        return ""
    return format(number(x).quantize(D(1).scaleb(-places), rounding=ROUND_HALF_UP), "f")


def percent(a, b, places=1):
    return fmt(100 * number(a) / number(b), places) if b else ""


def group(rows, *keys):
    buckets = defaultdict(list)
    for row in rows:
        idx = tuple(row[key] for key in keys)
        buckets[idx[0] if len(idx) == 1 else idx].append(row)
    return buckets


def index(rows, key):
    indexed = {}
    for row in rows:
        if not row[key] or row[key] in indexed:
            raise ValueError(f"missing or duplicate {key} = {row[key]!r}")
        indexed[row[key]] = row
    return indexed


def read_csv(path):
    with Path(path).open("r", encoding="utf-8-sig", newline="") as file:
        csv_reader = csv.DictReader(file)
        if not csv_reader.fieldnames or len(set(csv_reader.fieldnames)) != len(csv_reader.fieldnames):
            raise ValueError(f"missing or duplicate columns in {path}")
        rows = list(csv_reader)
        if any(None in row or None in row.values() for row in rows):
            raise ValueError(f"ragged CSV at {path}")
        return rows


def csv_bytes(rows, fields=None):
    buf = io.StringIO(newline="")
    rows = list(rows)
    fields = list(fields if fields is not None else rows[0])
    writer = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        if row.keys() != set(fields):
            raise ValueError(f"missing or extra cells in {row}")
        writer.writerow(row)
    return buf.getvalue().encode("utf-8")


def save(path, rows, fields=None):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(csv_bytes(rows, fields))


def load_json(path):
    return json.loads(Path(path).read_bytes().decode("utf-8-sig"))


def write_json(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                          encoding="utf-8")


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def under_key(key):
    return INPUTS / key


def require(ok, message):
    if not ok:
        raise ValueError(message)
