"""Offline coordinate check of Mary River's recipient and revenue tables.
Run with Python 3.12 and PyMuPDF 1.26.6. The top-left PDF coordinates refer to the reviewed originals.
"""
import argparse
import csv
import hashlib
import json
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

import fitz


def records(file):
    with file.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def table(pdf, page):
    words = pdf[page-1].get_text('words')
    output = {}
    for x, y, _, _, label, *_ in words:
        if x >= 114 or y < 197 or label not in periods + ['Total']:
            continue
        matches = [(left, D(word[1:].replace(',', ''))) for left, top, _, _, word, *_ in words
                   if abs(top - y) <= 3 and word.startswith('$')]
        output[label] = [n for left, n in sorted(matches)]
    return output


def pair(pdf, page, top):
    words = pdf[page-1].get_text('words')
    cols = [(x, val) for x, y, _, _, val, *_ in words if x > 411 and abs(top-y) < 2 and '.' in val]
    assert len(cols) == 2
    return [D(v.replace('(', '-').replace(')', '')) for x, v in sorted(cols)]


if not __debug__:
    raise RuntimeError('Enable assertions.')
cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument('--repo', type=Path, default=Path('.'))
cli.add_argument('--pdf', type=Path, required=True, help='Directory holding B199.pdf and B481.pdf')
cli.add_argument('--fx', type=Path, required=True)
args = cli.parse_args()
inputs = args.repo / 'data/inputs/mine'
results = args.repo / 'results/mine'
for file in ('B199.pdf', 'B481.pdf'):
    digest = hashlib.sha256((args.pdf / file).read_bytes()).hexdigest()
    assert digest in {r['sha256'] for r in records(args.repo / 'data/records/H/sources.csv')}
periods = [str(y) for y in range(2017, 2041)] + ['2041-49']
with fitz.open(args.pdf / 'B199.pdf') as pdf:
    ia, territory, canada, joined = (table(pdf, p) for p in (199, 214, 216, 219))
assert ia['Total'] == list(map(D, ('1421.7', '396.0', '73.1', '65.6', '27.6', '1984.1')))
assert sum(ia[p][4] for p in periods if p in ia) == D('27.6')
print('I-6, lease / funding / aggregate royalties', ia['Total'][2:5])
assert set(joined) == set(periods + ['Total'])
audit = {r['period']: r for r in records(results / 'audit.csv')}
source = {r['period']: r for r in records(inputs / 'reconciliation.csv')}
assert audit.keys() == source.keys() == set(periods)
anomalies = {}
combined, components = D(0), D(0)
for p in periods:
    a, t, c, total = joined[p]
    if p == '2041-49':
        assert p not in ia and a == 0
    else:
        assert a == ia[p][-1], p
    assert (t, c) == (territory[p][-1], canada[p][-1]), p
    subtotal = a + t + c
    combined += total
    components += subtotal
    assert D(source[p]['three_recipients_cad_m']) == subtotal
    assert D(source[p]['displayed_combined_cad_m']) == total
    assert D(audit[p]['printed_less_components_cad_m']) == total - subtotal
    if abs(total - subtotal) > D('0.20'):
        anomalies[p] = total - subtotal
    assert int(audit[p]['exceeds_rounding_limit']) == int(p in anomalies)
footer = joined['Total'][-1]
assert sum(joined['Total'][:-1]) == footer
print('II-7 anomalies', anomalies)
summary, = records(results / 'checks.csv')
expected = [len(periods), combined, components, footer, combined - footer, components - footer, len(anomalies)]
assert [D(summary[k]) for k in ('period_rows', 'sum_displayed_totals', 'sum_recipient_rows', 'footer',
       'sum_displayed_less_footer', 'sum_recipients_less_footer', 'outside_rounding')] == expected
fx = json.loads(args.fx.read_text(encoding='utf-8-sig'))
assert fx['seriesDetail']['FXAUSDCAD']['metadata']['unit'] == 'Canadian dollars per US dollar'
rates = {r['d'][:4]: D(r['FXAUSDCAD']['v']) for r in fx['observations']}
assert rates == {r['year']: D(r['cad_per_usd']) for r in records(inputs / 'exchange.csv')}
with fitz.open(args.pdf / 'B481.pdf') as pdf:
    bridge = [pair(pdf, 563, y) for y in [198, 226, 240, 257, 271, 286]]
    account = [pair(pdf, 516, y) for y in [144, 158, 172, 215, 229, 244, 258]]
sales = {r['year']: r for r in records(results / 'revenue.csv')}
assert set(sales) == {'2024', '2025'}
for i, year in enumerate(('2025', '2024')):
    base, hedge, adjustment, dues, costs, net = [v[i] for v in bridge]
    ore, hedge2, reported, production, depreciation, sold, gross = [v[i] for v in account]
    assert (base + adjustment + dues + costs, hedge, ore + hedge) == (ore, hedge2, reported)
    assert net == reported and sold == production + depreciation and net - sold == gross
    nominal = (net * rates[year]).quantize(D('0.01'), rounding=ROUND_HALF_UP)
    compare = [base, adjustment, dues, costs, ore, hedge, net, sold, gross, rates[year], nominal]
    cols = ('europe_usd_m', 'true_up_usd_m', 'port_dues_usd_m', 'stocking_commission_usd_m', 'ore_revenue_usd_m',
            'hedge_usd_m', 'net_revenue_usd_m', 'cost_of_goods_usd_m', 'gross_result_usd_m', 'fx_cad_per_usd',
            'net_revenue_nominal_cad_m')
    assert compare == [D(sales[year][col]) for col in cols]
    print(year, 'consolidated net revenue US$M', net, 'nominal approximation C$M', nominal)
print('All checked tables agree.')
