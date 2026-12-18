"""Verify the public AESO files in the local receipt directory."""
from pathlib import Path
from decimal import Decimal
from datetime import datetime, timedelta
from zipfile import ZipFile
import csv
import hashlib

from common import SOURCES, RECORDS
root = RECORDS/"N"
rows = []
with (root/'sources.csv').open(encoding='utf-8') as f:
    sources = list(csv.DictReader(f))
for source in sources:
    if int(source["source_id"][1:])<154: continue
    path, = (SOURCES/'local/cases').glob(source['source_id']+'.*')
    assert hashlib.sha256(path.read_bytes()).hexdigest() == source['sha256']
    if path.suffix != '.zip':
        continue
    with ZipFile(path) as archive:
        file, = archive.namelist()
        with archive.open(file) as data:
            header = next(csv.reader([next(data).decode()]))
            assert header[:7] == ['Date (MDT)', 'Date (MPT)', 'Asset Short Name', 'Asset Name', 'Asset Grouping', 'Volume', 'Maximum Capability']
            local = []
            for line, raw in enumerate(data, start=2):
                if b'TVS1' not in raw:
                    continue
                record = next(csv.reader([raw.decode()]))
                if record[2] != 'TVS1':
                    continue
                assert record[3] == 'TVS1 Travers'
                local.append((datetime.fromisoformat(record[0]), datetime.fromisoformat(record[1]), Decimal(record[5]), Decimal(record[6]), path.stem, line, raw.decode().strip()))
            assert source['excerpt'] in {row[6] for row in local}
            print(path.stem, len(local), 'rows from', local[0][5], 'to', local[-1][5])
            rows.extend(local)
assert len(rows) == 9048
assert all(b[0] - a[0] == timedelta(hours=1) for a,b in zip(rows, rows[1:]))
assert rows[0][1] == datetime(2021, 12, 20)
assert rows[-1][1] == datetime(2022, 12, 31, 23)
pre = [r for r in rows if r[1].year == 2021]
y22 = [r for r in rows if r[1].year == 2022]
assert len(pre) == 288 and all(r[2] == 0 for r in pre)
assert len(y22) == 8760 and all(r[2] >= 0 for r in y22)
positive = [r for r in y22 if r[2] > 0]
assert len(positive) == 3345
assert positive[0][1] == datetime(2022, 1, 10, 15)
assert max(y22, key=lambda r:r[2])[1] == datetime(2022, 10, 13, 10)
assert all(r[3] == (400 if r[1] < datetime(2022, 3, 24) else 465) for r in rows)
print('Positive TVS1 hourly reports in 2022', len(positive), 'of', len(y22))
