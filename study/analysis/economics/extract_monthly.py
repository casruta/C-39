"""Derive monthly point totals from the pinned CER CSVs.

Optional verification from locally retained originals. No network requests.
Dashboard resources are read as inert text. They never execute here.
"""
from collections import defaultdict
import csv
from decimal import Decimal as D
from hashlib import sha256
import io
import json
from zipfile import ZipFile
from pathlib import Path
import re

BASE = Path(__file__).resolve().parent
VOLUME = 'Throughput (1000 m3/d)'
POINTS = {'Burnaby': 'KP0003', 'Sumas': 'KP0038', 'Westridge': 'KP0042'}
DIRECTIONS = {'Burnaby': ('west', 'intracanada'), 'Sumas': ('south', 'export'),
              'Westridge': ('west', 'export'), 'Haskett': ('south', 'export')}
NAMES = {'International boundary at or near Haskett, Manitoba': 'Haskett'}
ALL = ('domestic heavy', 'domestic light', 'refined petroleum products')
SERIES = [
    ('Trans Mountain', 'E100', '2023-01', '2026-09', 381),
    ('Trans Mountain archive', 'E104', '2023-01', '2023-12', 84),
    ('Existing Keystone', 'E105', '2025-01', '2025-12', 24),
]


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def read_raw(path, sources, key, extension):
    expected = sources[key]['sha256']
    raw = (path / (key + extension)).read_bytes()
    check(sha256(raw).hexdigest() == expected, f'Original changed for {key}')
    return raw.decode('utf-8-sig')


def month_number(s):
    return int(s[:4]) * 12 + int(s[5:7]) - 1


def extract(source_text, series, code, first, last, count):
    """Only actual reported products are summed. A missing product is never imputed."""
    months = range(month_number(first), month_number(last) + 1)
    point_names = ['Haskett'] if code == 'E105' else sorted(POINTS)
    expected = {(m, p) for m in months for p in point_names}
    out = defaultdict(dict)
    totals = set()
    for row in csv.DictReader(source_text.splitlines()):
        m = row['Date'][:7]
        if not first <= m <= last:
            continue
        check(row['Date'] == f"{row['Year']}-{int(row['Month']):02d}-01", 'Bad date')
        n = month_number(m)
        p = NAMES.get(row['Key Point'], row['Key Point'])
        product = row['Product']
        if p == 'system' or product == 'total':
            # These rows contain capacity or contracted service, never a second flow.
            check(row[VOLUME] == '' and n not in totals, f'Unexpected total {code} {m}')
            totals.add(n)
            continue
        check((n, p) in expected, f'Unexpected point {code} {m} {p}')
        check((row['Direction Of Flow'], row['Trade Type']) == DIRECTIONS[p], 'Flow changed')
        check(product in ALL and product not in out[n, p], f'Unexpected product {code} {m} {p}')
        x = D(row[VOLUME])
        check(x.is_finite() and x >= 0, 'Invalid product amount')
        out[n, p][product] = x
    check(set(out) == expected and totals == set(months), f'Missing observations {code}')
    check(sum(len(products) for products in out.values()) == count, f'Product count {code}')
    rows = []
    for (n, p), products in sorted(out.items()):
        m = f'{n//12}-{n%12+1:02d}'
        report_all = (p == 'Burnaby' or (code == 'E100' and (p != 'Sumas' or m < '2024-10')))
        check(set(products) == set(ALL if report_all else ALL[:2]), f'Incomplete {code} {m} {p}')
        rows.append([series, m, p, len(products), sum(products.values()),sum(products[k] for k in ALL[:2]),code])
    return rows


def check_profile(text, profile, rows):
    # Each feed uses a different representation of the same regulatory reporting.
    factors = re.findall(r'"m3 to bbl":([0-9.]+)', profile)
    check(factors == ['6.2898'], 'Conversion changed')
    factor = D(factors[0])
    marker = "JSON.parse('" + '{"traffic":'
    start = text.index(marker) + len("JSON.parse('")
    data = json.loads(text[start:text.index("')", start)], parse_float=D)
    err = []
    for point, key in POINTS.items():
        check(f'"{key}":["{point}"' in profile, f'Point code changed {point}')
        end = data['meta']['trendText'][key][0]['toDate']
        check(end == [2026, 9], 'Newer dashboard vintage')
        arrays = {r['id']: r['data'] for r in data['traffic'][key]
                  if r.get('data_type') == 'throughput'}
        check(set(arrays) == {'dh', 'dl', 'rp'}, 'Products changed')
        check({len(v) for v in arrays.values()} == {249}, 'Months changed')
        for _, month, p, _, qty, _, code in rows:
            if code != 'E100' or point != p:
                continue
            offset = 248 + month_number(month) - month_number('2026-09')
            comp = sum(v[offset] for v in arrays.values())
            err.append(abs(qty * factor - comp) * 1000)
    check(len(err) == 135 and max(err) < 1, 'Cross-check exceeded one barrel per day')
    return factor, max(err)


def save(path, names, rows):
    with path.open('w', encoding='utf-8', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(names.split(','))
        writer.writerows(rows)


def market_inputs(sources, raw, dest):
    """Keep flows in the original units. Rail reports monthly totals, not annual means."""
    def csv_text(code, encoding='utf-8-sig'):
        binary = (raw / (code + '.csv')).read_bytes()
        check(sha256(binary).hexdigest() == sources[code]['sha256'], f'Original changed for {code}')
        return binary.decode(encoding)
    data = []
    for code, group in [('E110','PADD'), ('E111','Oil Type')]:
        for r in csv.DictReader(csv_text(code).splitlines()):
            if r['Year'] in {'2023','2024','2025'}:
                data.append([r['Year'], group, r[group], r['Volume (m3/d)'],
                             r['Volume (bbl/d)'], 'daily average', code])
    rail = csv.reader(io.StringIO(csv_text('E114','latin1')))
    fields = next(rail)
    check(fields[2].strip() == 'Volume (m³)' and fields[4].strip() == 'Volume (bbl)', 'Rail units changed')
    month_names = 'January February March April May June July August September October November December'.split()
    for y, month, m3, _, bbl, _ in rail:
        if y in {'2023','2024','2025'}:
            m = month_names.index(month.strip()) + 1
            data.append([f'{y}-{m:02d}', 'Rail', 'Total', m3.replace(',',''), bbl.replace(',',''),
                         'monthly total', 'E114'])
    save(dest / 'national_inputs.csv', 'period,series,category,m3,bbl,period_basis,source_id',sorted(data))
    capacity = []
    for r in csv.DictReader(csv_text('E130').splitlines()):
        if r['Key Point'] == 'system' and '2023-01' <= r['Date'][:7] <= '2026-09':
            capacity.append([r['Date'][:7],r['Available Capacity (1000 m3/d)'],'E130'])
    save(dest / 'capacity_inputs.csv','month,available_thousand_m3_day,source_id',capacity)
    # Cross-check the numeric financial file against the regulator's profile display.
    regulatory = [r for r in csv.DictReader(csv_text('E159').splitlines())
                  if r['Pipeline name']=='Trans Mountain pipeline' and
                  r['Financial measure']=='Revenue (million $)' and r['Year'] in ('2023','2024','2025')]
    with (BASE/'measures.csv').open(encoding='utf8') as f:
        reported = {r['as_of']:D(r['value']) for r in csv.DictReader(f)
                    if r['measure']=='Regulated pipeline revenue' and r['project_id']=='TMX'}
    check(len(regulatory)==3 and all(D(r['Value']).quantize(D('0.1')) == reported[r['Year']]
                                     for r in regulatory), 'Financial CSV disagrees with display')
    prices = []
    for code, vector, series, base in [('E118','v62471023','GDP implicit','2017=100'),
                                       ('E119','v41693271','CPI all-items','2002=100')]:
        content = (raw / (code + '.zip')).read_bytes()
        check(sha256(content).hexdigest() == sources[code]['sha256'], f'Index changed {code}')
        with ZipFile(io.BytesIO(content)) as bundle:
            lines = bundle.read(bundle.namelist()[0]).decode('utf-8-sig').splitlines()
        for r in csv.DictReader(lines):
            if r['REF_DATE'] in {'2023','2024','2025'} and r['VECTOR'] == vector:
                check(r['GEO']=='Canada' and r['UOM']==base and r['SCALAR_FACTOR']=='units', 'Index basis changed')
                prices.append([r['REF_DATE'],series,vector,r['VALUE'],base,code])
    fx = list(csv.reader(csv_text('E117').splitlines()))
    check(fx[-2] == ['date','FXUSDCAD'] and fx[-1][0] == '2020-03-31', 'Exchange rate changed')
    prices.append([fx[-1][0],'USD daily average','FXUSDCAD',fx[-1][1],'CAD/USD','E117'])
    save(dest / 'price_inputs.csv','date,series,vector,value,unit,source_id',prices)


def main(raw=None, dest=BASE):
    raw = BASE / 'raw' if raw is None else raw
    with (BASE / 'sources.csv').open(encoding='utf-8') as f:
        sources = {r['source_id']: r for r in csv.DictReader(f)}
    rows = []
    for spec in SERIES:
        rows.extend(extract(read_raw(raw, sources, spec[1], '.csv'), *spec))
    factor, error = check_profile(read_raw(raw, sources, 'E021', '.txt'),
                                  read_raw(raw, sources, 'E103', '.txt'), rows)
    save(dest / 'monthly_inputs.csv',
         'series,month,point,reported_products,throughput_thousand_m3_day,crude_thousand_m3_day,source_id', rows)
    save(dest / 'parameters.csv', 'parameter,value,unit,source_id',
         [['unit_conversion', factor, 'bbl/m³', 'E103']])
    market_inputs(sources, raw, dest)
    print(f'{len(rows)} monthly point totals. Dashboard maximum discrepancy {error:.4f} bbl/day.')


if __name__ == '__main__':
    main()
