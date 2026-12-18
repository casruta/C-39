"""Reconcile Alberta cost orders to the ledger using PyMuPDF 1.26.6.

Run with Python 3.12, --repo path/to/repo --raw path/to/originals.
Requires both AUC index parts and the reviewed public PDFs under their manifest names.
"""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from datetime import datetime
from decimal import Decimal as D
from pathlib import Path
from statistics import median


import fitz


def read(file):
    with file.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def keyed(file, field):
    rows = read(file)
    lookup = {r[field]: r for r in rows}
    assert len(rows) == len(lookup), file
    return lookup


def check(name):
    path = args.raw / name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == manifest[name]['sha256'], name
    return path


def pdf(doc):
    with fitz.open(check('auc' + doc + '.pdf')) as pages:
        return '\n'.join(page.get_text() for page in pages)


def date(value):
    return datetime.strptime(value, '%B %d, %Y').date().isoformat()


def money(value):
    return D(value.replace(',', ''))


def amount(rows):
    return sum((row['signed_cad'] for row in rows), D(0))


def roles(rows, *selected):
    return amount(r for r in rows if r['role'] in selected)


def validate(row, **expected):
    for field, value in expected.items():
        actual = row[field] if isinstance(value, str) else D(row[field])
        assert actual == value, (row, field, value)


if not __debug__:
    raise RuntimeError('Enable assertions.')
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--repo', type=Path, default=Path('.'))
parser.add_argument('--raw', type=Path, required=True)
args = parser.parse_args()
sources = args.repo / 'sources'
inputs = args.repo / 'data/inputs/auc'
outputs = args.repo / 'results/auc'
manifest = keyed(sources / 'manifest.csv', 'filename')
index = [r for name in ('AUCdata', 'AUCpart1') for r in json.loads(check(name).read_bytes())]
law = [r for r in index if r['Year issued'] >= '2023' and r['Division'] == 'Law'
       and r['Document type'] in ('Decision report', 'Order')]
assert len(index) == 5000 and Counter(r['Document type'] for r in law) == {'Decision report': 161, 'Order': 21}
public = {r['Document link']: r for r in law}
assert len(law) == len(public)
links = keyed(sources / 'auc/award-links.csv', 'cost_file')
assert len(links) == 31 and {'28130-D01-2023', '30384-D01-2026'} <= links.keys()
orders, discounts = [], []
for doc, link in links.items():
    meta = public[doc]
    url = manifest['auc' + doc + '.pdf']['url']
    assert url.rsplit('/', 1)[-1] == meta['eFiling document ID']
    text = pdf(doc)
    initial = link['initial_file']
    if doc == '30277-D01-2025':
        assert initial == '28295' and '29976' in text and '29724-D01-2025' in text
    else:
        assert initial in text, doc
    end = re.search(r'Dated on (\w+ \d+, \d{4})\.', text)
    issued = date(end[1])
    assert issued == meta['Date Issued'], doc
    # Find the last numbered paragraph without relying on the supplied locator.
    p = list(re.finditer(r'(?m)^\s*(\d{1,3})\.\s+', text[:end.start()]))[-1]
    assert p[1] == link['order_paragraph']
    full = ' '.join(text.split())
    clauses = re.split(r'\((\d+)\) ', ' '.join(text[p.end():end.start()].split()))
    codes = link['payee_codes'].split('|')
    assert clauses[1::2] == [str(i) for i in range(1, len(codes) + 1)]
    for number, clause, payee in zip(clauses[1::2], clauses[2::2], codes, strict=True):
        # Footnotes between clauses repeat components. Read the first ordered dollar figure.
        terms = re.findall(r'(shall pay|directed to reimburse)[^$]*\$([0-9,]+\.\d\d)\s*(?:within|plus)', clause)
        assert len(terms) == 1, doc
        action, principal = terms[0]
        sign = 1 if action == 'shall pay' else -1
        assert (sign < 0) == (link['role'] == 'correction')
        orders.append(dict(initial_file=initial, order=doc, date=issued, role=link['role'],
                           locator=f'¶{p[1]}({number})', beneficiary=payee,
                           signed_cad=sign * money(principal), source=url))
    if link['role'] == 'initial_balance':
        matched = re.findall(r'total amount of \$([0-9,]+\.\d\d), consisting.{1,340}?'
                             r'interim costs amount of \$([0-9,]+\.\d\d)', full)
        assert matched, doc
        for code, (approved, early) in zip(codes, matched):
            discounts.append((initial, code, money(approved), money(early)))
        if doc == '29724-D01-2025':
            prior = re.search(r'on (\w+ \d+, \d{4}), the Commission issued an interim cost', full)
            orders.append(dict(orders[-1], date=date(prior[1]), role='interim',
                               locator='¶¶2, 28 (prior ruling)', signed_cad=money(matched[0][1])))

assert len(discounts) == 4 and len(orders) == 51
for initial, code, approved, early in discounts:
    same = [r for r in orders if r['initial_file'] == initial and r['beneficiary'] == code]
    assert roles(same, 'interim') == early and roles(same, 'initial_balance') == approved - early
# The later Harvest Sky payment schedule replaces the three obligations dollar for dollar.
reschedule = ' '.join(pdf('30188-D01-2025').split())
replace = re.findall(r'shall pay intervener costs[^$]*\$([0-9,]+\.\d\d)', reschedule)
assert [money(n) for n in replace] == [r['signed_cad'] for r in orders if r['order'] == '29951-D01-2025']
assert 'full payment was made in respect of the intervener costs and interest' in ' '.join(pdf('29924-D01-2025').split())
ledger = read(inputs / 'orders.csv')
by_clause = {(r['order'], r['locator']): r for r in ledger}
assert len(ledger) == len(by_clause) == len(orders)
for item in orders:
    validate(by_clause.pop((item['order'], item['locator'])), **item)

later = ('cost_review', 'variance')
files = keyed(outputs / 'awards-by-file.csv', 'initial_file')
plants = keyed(outputs / 'rulings.csv', 'initial_file')
assert set(files) == {r['initial_file'] for r in orders}
for key, row in files.items():
    group = [r for r in orders if r['initial_file'] == key]
    validate(row, plant=plants[key]['plant'], original_orders_cad=roles(group, 'initial'),
             interim_cad=roles(group, 'interim'), balances_cad=roles(group, 'initial_balance'),
             correction_cad=roles(group, 'correction'), initial_net_cad=amount(group) - roles(group, *later),
             later_review_cad=roles(group, *later), total_cad=amount(group),
             documents='|'.join(sorted({r['order'] for r in group})))
payees = keyed(outputs / 'awards-by-beneficiary.csv', 'payee')
assert set(payees) == {r['beneficiary'] for r in orders}
for code, row in payees.items():
    rows = [r for r in orders if r['beneficiary'] == code]
    validate(row, items=len(rows), distinct_files=len({r['initial_file'] for r in rows}), net_cad=amount(rows))
summary = keyed(outputs / 'awards-summary.csv', 'scope')
for status, label in ((False, 'initial including corrections'), (True, 'additional review proceedings'),
                      (None, 'all linked orders')):
    rows = [r for r in orders if status is None or (r['role'] in later) == status]
    totals = [amount(r for r in rows if r['initial_file'] == k) for k in {r['initial_file'] for r in rows}]
    validate(summary[label], items=len(rows), original_files=len(totals),
             distinct_documents=len({r['order'] for r in rows}), net_cad=amount(rows),
             median_per_file_cad=median(totals), smallest_file_cad=min(totals), largest_file_cad=max(totals))
    print(label, len(rows), 'entries,', len(totals), 'files, CAD', amount(rows))
assert len(summary) == 3 and amount(orders) == D('4922079.32')
assert D(payees['coalition']['net_cad']) == D('506190.74')
print('Awards agree at clause, payee, proceeding and summary level.')
