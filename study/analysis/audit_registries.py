"""Independent raw-data recalculation. Run with python -B audit_registries.py --raw ... --repo ...
Uses the Python standard library with Poppler pdftotext for the annual tables.
Checks published aggregates without importing their production implementation.
Read-only. No downloads. All project-level observations stay in memory.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import struct
import subprocess
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
from xml.etree import ElementTree as ET

LIMITS = (100, 250, 500, 1000, 5000)
START = '2015-11-04'
CHANGE = '2025-03-14'
FINAL = '2026-11'
BROAD = {'Industrial', 'Oil and Gas', 'Power', 'Pipeline', 'Pipelines', 'Infrastructure', 'Institutional'}
NARROW = BROAD - {'Infrastructure', 'Institutional'}
TERMS = {'Cancelled', 'Completed'}
REVIEWED_DIGEST = 'e1d07d4d69eee976a45ebeb822d8abbe87769d2f04354673bf8a776ace521ed3'


def period(iso):
    return 'pre-period' if iso < START else 'Trudeau' if iso < CHANGE else 'Carney'


def mo(date_text):
    return int(date_text[:4]) * 12 + int(date_text[5:7]) - 1


def ym(number):
    return '%04d-%02d' % (number // 12, number % 12 + 1)


def rounded(n, places):
    return D(n).quantize(D(1).scaleb(-places), rounding=ROUND_HALF_UP)


def pct(n, d):
    return rounded(D(100) * n / d, 1)


def csv_rows(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


class Audit:
    def __init__(self, root, raw):
        self.repo = Path(root)
        self.raw = Path(raw)
        self.files = {}
        self.errors = []
        self.compared = Counter()

    def read(self, name):
        data = (self.raw / name).read_bytes()
        self.files[name] = hashlib.sha256(data).hexdigest()
        meta = self.raw / (name + '.meta')
        if meta.exists():
            info = json.loads(meta.read_bytes())
            assert self.files[name] == info['sha256'], name
        return data

    def data(self, name):
        return json.loads(self.read(name), parse_float=D)

    def compare(self, relative, keys, expected):
        """Compare recalculated cells to a project aggregate by independent keys."""
        rows = csv_rows(self.repo / relative)
        index = {tuple(r[k] for k in keys): r for r in rows}
        assert len(index) == len(rows), (relative, 'duplicate result keys')
        expected = {tuple(str(x) for x in k): v for k, v in expected.items()}
        for k in sorted(set(expected) ^ set(index)):
            self.errors.append((relative, k, 'key present only in recalculation' if k in expected else 'key present only in project'))
        for k in sorted(set(expected) & set(index)):
            for c, v in expected[k].items():
                actual = index[k][c]
                self.compared[relative] += 1
                if isinstance(v, (int, D)):
                    if actual and D(actual) == v:
                        continue
                elif actual == str(v):
                    continue
                self.errors.append((relative, k, c, 'recalculated', str(v), 'published', actual))

    def prices(self):
        """Use Canada's annual national series identified by vector and checked by definition."""
        p = defaultdict(dict)
        specs = [
            ('18100005', 'v41693271', 'cpi', '2002=100'),
            ('36100130', 'v62471008', 'gfcf', '2017=100')]
        for f, vec, key, unit in specs:
            archive = zipfile.ZipFile(io.BytesIO(self.read(f + '.zip')))
            for row in csv.DictReader(io.TextIOWrapper(archive.open(f + '.csv'), encoding='utf-8-sig')):
                if row['VECTOR'] != vec or int(row['REF_DATE']) < 1990:
                    continue
                assert row['GEO'] == 'Canada' and row['UOM'] == unit and row['SCALAR_FACTOR'] == 'units'
                assert not (row['STATUS'] or row['SYMBOL'] or row['TERMINATED'])
                if key == 'gfcf':
                    assert row['Index'] == 'Implicit price indexes' and row['Estimates'] == 'Gross fixed capital formation'
                else:
                    assert row['Products and product groups'] == 'All-items'
                year = int(row['REF_DATE'])
                assert key not in p[year]
                p[year][key] = D(row['VALUE'])
        assert set(p) == set(range(1990, 2026)) and all(set(v) == {'cpi', 'gfcf'} for v in p.values())
        self.compare('data/inputs/national/prices.csv', ['year'], {(y,): v for y, v in p.items()})
        self.price = p
        print('Canadian price vectors', p[2025])

    def history(self):
        # Store observations as (month, cost, sector, stage, name, full date), keyed by project ID.
        # The primary key of an individual snapshot row is unsuitable for tracking the project.
        hs = defaultdict(list)
        unkeyed_names = set()
        coverage = defaultdict(Counter)
        for x in self.data('ABhistory.json'):
            dt = x['dategraphvalue']
            assert dt == x['datevalue'][:10]
            key = x['snapshotprojectid']
            q = coverage[dt]
            q['rows'] += 1
            q['missing_cost'] += x['cost'] is None
            if key is None:
                q['unkeyed'] += 1
                unkeyed_names.add(x['name'].strip().casefold())
                continue
            q['with_key'] += 1
            hs[key].append((mo(dt), x['cost'], x['sector'], x['stage'], x['name'], dt))
        for k, h in hs.items():
            assert len({x[0] for x in h}) == len(h), k
            h.sort()
        assert max(coverage) == '2026-11-30'
        assert {mo(dt) for dt in coverage if dt >= '2017'} == set(range(mo('2017-01'), mo(FINAL) + 1))
        assert all(q['unkeyed'] == 0 for dt, q in coverage.items() if dt >= '2017')
        fields = ('rows', 'with_key', 'unkeyed', 'missing_cost')
        daily = {(dt,): {k: q[k] for k in fields} for dt, q in coverage.items()}
        self.compare('data/inputs/alberta/coverage.csv', ['as_of'], daily)
        states = {}
        for years in (10, 11):
            data = [r['properties'] for r in self.data(f'AB{years}.json')]
            states[years] = {r['id']: r['stage'] for r in data}
            assert len(states[years]) == len(data)
        now = states[11]
        overlap = set(now) & set(states[10])
        assert overlap == set(states[10])
        assert all(now[k] == states[10][k] for k in overlap)
        only = set(now) - set(hs)
        link = {'history_ids': len(hs), 'history_rows': sum(q['rows'] for q in coverage.values()),
            'keyed_rows': sum(len(h) for h in hs.values()), '11_year_ids': len(now), '10_year_ids': len(states[10]),
            'history_only': len(set(hs) - set(now)), 'feed_only': len(only), 'feed_only_cancelled': sum(now[k] == 'Cancelled' for k in only)}
        self.compare('data/inputs/alberta/linkage.csv', ['metric'], {(k,): {'count': v} for k, v in link.items()})
        print('Alberta', link, 'overlap', len(overlap), 'latest unkeyed', max(dt for dt, q in coverage.items() if q['unkeyed']))
        self.hs = hs
        self.now = now
        self.short = states[10]
        self.old_names = unkeyed_names
        self.broad = {k: h for k, h in hs.items() if h[0][0] >= mo('2017-01') and h[0][2] in BROAD and h[0][3] == 'Proposed'}
        self.selected = {k: h for k, h in self.broad.items() if (h[0][1] or 0) > 100}

    def stage(self, k):
        """Read UTC timestamps from public logs and check the displayed month."""
        text = self.read(f'ab{k}.html').decode('utf-8-sig')
        a = text.index('var projectLogJSON')
        b = text.index("';", a)
        entries = json.loads(text[text.index("'", a) + 1:b])
        stages = []
        for e in entries:
            if e['Name'] != 'Stage':
                continue
            assert e['ProjectLogId'] == -999
            t = datetime.fromtimestamp(int(re.search(r'\d+', e['Date'])[0]) / 1000, timezone.utc)
            assert t.strftime('%b %Y') == e['DisplayDate'], (k, e['DisplayDate'])
            stages.append((mo(t.strftime('%Y-%m')), e['Stage']))
        return sorted(stages)

    def histories(self):
        found = {}
        for k, h in self.selected.items():
            begin, last = h[0][0], h[-1][0]
            stage = self.now.get(k, 'Unlinked')
            log = self.stage(k) if k in self.now else []
            exits = [(t, s) for t, s in log if s in TERMS]
            gaps = last - begin + 1 - len(h)
            if stage == 'Unlinked':
                label = 'unlinked'
            elif not log or log[0] != (begin, 'Proposed'):
                label = 'entry conflict'
            elif log[-1][1] != stage:
                label = 'stage conflict'
            elif stage in TERMS:
                if len(exits) != 1 or exits[0] != log[-1]:
                    label = 'stage conflict'
                else:
                    label = {last: 'same month', last + 1: 'next month'}.get(exits[0][0], 'timing conflict')
            elif not exits and last == mo(FINAL):
                label = 'active'
            else:
                label = 'unresolved'
            if gaps or label not in ('same month', 'next month', 'active'):
                missing = sorted(set(range(begin, last + 1)) - {x[0] for x in h})
                print('exception', k, ym(begin), ym(last), 'gaps', list(map(ym, missing)), label, stage, [(ym(t), s) for t, s in log])
            found[k] = (label, stage, exits[0][0] if len(exits) == 1 else None)
        self.events = found
        flags = Counter((log, s) for log, s, e in found.values())
        self.compare('data/inputs/alberta/history-flags.csv', ['check', 'last_stage'], {k: {'count': n} for k, n in flags.items()})
        print('Alberta first proposed above 100', len(self.selected), 'eligible 36', sum(mo(FINAL) - h[0][0] >= 36 for h in self.selected.values()), flags)

    def horizons(self):
        """Months since entry determine inclusion, then each clock removes its own early exits."""
        bins = {}
        bound = {}
        calendar = {}
        for rule in ('agreed', 'qualified', 'log', 'next'):
            dates = {}
            for k, (label, stage, logged) in self.events.items():
                h = self.selected[k]
                begin, end = h[0][0], h[-1][0]
                continuity = len(h) == end - begin + 1
                if label == 'active' and continuity:
                    dates[k] = (None, 'active')
                elif label in ('same month', 'next month', 'timing conflict') and logged is not None and (
                    rule in ('log', 'next') or (continuity and logged in (end, end + 1))):
                    dates[k] = (end + 1 if rule == 'next' else logged, stage.lower())
                else:
                    dates[k] = (None, 'unknown')
                # This stress test follows the three exclusions in protocol/alberta.md after text review.
                if rule == 'qualified' and k in {10578, 4272, 10968}:
                    dates[k] = (None, 'unknown')
            for year in range(2017, 2027):
                dates_in_year = Counter(state for t, state in dates.values() if t and t // 12 == year and t <= mo(FINAL))
                calendar[rule, year] = {s: dates_in_year[s] for s in ('cancelled', 'completed')}
            for H in (12, 24, 36, 48, 60):
                follow = {k for k, h in self.selected.items() if mo(FINAL) - h[0][0] >= H}
                groups = {'all': follow}
                if H in (36, 48):
                    early = {k for k in follow if self.hs[k][0][0] < mo('2020-01')}
                    power = {k for k in follow if self.hs[k][0][2] == 'Power'}
                    groups.update({'2017-19': early, '2020-23' if H == 36 else '2020-22': follow - early,
                        'power': power, 'other': follow - power})
                    for limit in LIMITS[1:]:
                        groups['above_' + str(limit)] = {k for k in follow if self.hs[k][0][1] > limit}
                for name, ids in groups.items():
                    counts = Counter()
                    for k in ids:
                        date, status = dates[k]
                        if date is None:
                            counts[status] += 1
                        else:
                            age = date - self.hs[k][0][0]
                            assert age >= 0
                            if age > H:
                                counts['active'] += 1
                            elif age <= 12:
                                counts['early_' + status] += 1
                            else:
                                counts['later_' + status] += 1
                    assert len(ids) == sum(counts.values())
                    cols = ['early_cancelled', 'early_completed', 'later_cancelled', 'later_completed', 'active', 'unknown']
                    bins[rule, name, H] = {'total': len(ids), **{c: counts[c] for c in cols}}
                    for start in ([0] if H == 12 else [0, 12]):
                        removed = 0 if not start else counts['early_cancelled'] + counts['early_completed']
                        n = len(ids) - removed
                        cc = counts['later_cancelled'] + (0 if start else counts['early_cancelled'])
                        cm = counts['later_completed'] + (0 if start else counts['early_completed'])
                        bound[rule, name, start, H] = dict(calendar_eligible=len(ids), known_early_exits_removed=removed,
                            denominator=n, cancelled=cc, completed=cm, no_terminal_label=counts['active'],
                            unresolved=counts['unknown'], lower_pct=pct(cc, n), upper_pct=pct(cc + counts['unknown'], n))
        self.compare('data/inputs/alberta/calendar.csv', ['method', 'year'], calendar)
        self.compare('data/inputs/alberta/horizon.csv', ['design', 'stratum', 'months'], bins)
        self.compare('results/alberta/bounds.csv', ['method', 'stratum', 'from_month', 'through_month'], bound)
        for k, r in bound.items():
            if k[1] == 'all' and (k[2:] == (12, 48) or (k[0] == 'agreed' and k[3] == 36)):
                print(k, r)

    def screen(self):
        """Count the cost screens from original ID histories, then stratify first proposals."""
        def stages(ids):
            counts = Counter(self.now.get(k, 'Unlinked') for k in ids)
            return {s.lower().replace(' ', '_'): counts[s] for s in ('Proposed', 'Under Construction', 'Completed', 'Cancelled', 'Unlinked')}
        thresholds = {}
        for flow in ('new', 'carry'):
            screens = {}
            for scope, s in [('broad', BROAD), ('narrow', NARROW), ('all', None)]:
                for entry in ('Proposed', 'Under Construction'):
                    pop = {k: h for k, h in self.hs.items() if (s is None or h[0][2] in s) and h[0][3] == entry and
                         (h[0][0] >= mo('2017-01')) == (flow == 'new') and h[-1][5] >= START}
                    for basis in (['first', 'last'] + (['through_2025', 'cpi', 'gfcf'] if flow == 'new' else [])):
                        vals = {}
                        for k, h in pop.items():
                            yr = h[0][0] // 12
                            if basis not in ('first', 'last') and yr > 2025:
                                continue
                            v = h[-1 if basis == 'last' else 0][1]
                            if v is not None and basis in ('cpi', 'gfcf'):
                                v = v * self.price[2025][basis] / self.price[yr][basis]
                            vals[k] = v
                        for cut in LIMITS:
                            above = {k for k, v in vals.items() if v is not None and v > cut}
                            n = len(above)
                            missing = sum(v is None for v in vals.values())
                            group = [pop[k] for k in above]
                            screens[scope, entry, basis, cut] = dict(total=len(vals), missing=missing,
                                at_boundary=sum(v == cut for v in vals.values()), above=n, **stages(above),
                                earlier_name=sum(h[0][4].strip().casefold() in self.old_names for h in group),
                                absent_shorter_feed=len(above - set(self.short)),
                                changed_name=sum(h[0][4].strip().casefold() != h[-1][4].strip().casefold() for h in group),
                                changed_sector=sum(len({x[2] for x in h}) > 1 for h in group),
                                internal_gaps=sum(len(h) != h[-1][0] - h[0][0] + 1 for h in group))
                            if flow == 'new' and entry == 'Proposed':
                                thresholds[scope, basis, cut] = dict(eligible_known=n, at_most_including_missing=n + missing,
                                    missing=missing, **stages(above))
            self.compare(f'data/inputs/alberta/screen-{flow}.csv', ['scope', 'entry', 'basis', 'gt_m'], screens)
        self.compare('results/alberta/thresholds.csv', ['scope', 'basis', 'strict_gt_m'], thresholds)
        groups = defaultdict(set)
        for k, h in self.broad.items():
            t = h[0][0]
            groups['year', t // 12].add(k)
            groups['sector', h[0][2]].add(k)
            groups['period', 'boundary' if t == mo(CHANGE) else period(ym(t))].add(k)
        trends = {}
        cov = {}
        for key, ids in groups.items():
            costs = [(self.hs[k][0][1], self.hs[k][-1][1]) for k in ids]
            missing = sum(x is None for x, y in costs)
            above = ids & set(self.selected)
            n = len(above)
            labels = stages(above)
            trends[key] = dict(records=len(ids), missing=missing, exactly_100=sum(x == 100 for x, y in costs),
                above_100=n, **labels,
                entered_above_now_below=sum((x or 0) > 100 and y is not None and y <= 100 for x, y in costs),
                first_cost_missing_later_above=sum(x is None and (y or 0) > 100 for x, y in costs),
                first_at_or_below_later_above=sum(x is not None and x <= 100 and (y or 0) > 100 for x, y in costs),
                first_above_last_missing=sum((x or 0) > 100 and y is None for x, y in costs))
            cov[key] = dict(candidates=len(ids), missing_cost=missing, missing_pct=pct(missing, len(ids)), known_gt_100=n,
                possible_gt_100=n + missing, recorded_cancelled=labels['cancelled'], recorded_completed=labels['completed'],
                unlinked=labels['unlinked'])
        self.compare('data/inputs/alberta/trends.csv', ['dimension', 'value'], trends)
        self.compare('results/alberta/coverage.csv', ['dimension', 'level'], cov)
        movement = {c: sum(row[c] for k, row in trends.items() if k[0] == 'year') for c in
            ('entered_above_now_below', 'first_cost_missing_later_above', 'first_at_or_below_later_above', 'first_above_last_missing')}
        movement.update(initial=len(self.selected), last=sum((h[-1][1] or 0) > 100 for h in self.broad.values()))
        self.compare('results/alberta/movement.csv', [], {(): movement})
        print('Alberta broad proposed', len(self.broad), 'movement', movement)
        print('Alberta >100 through 2025', {b: thresholds['broad', b, 100]['eligible_known'] for b in ('through_2025', 'cpi', 'gfcf')})

    def iaac(self):
        """Compare layers by project ID, independent of ordering or translated titles."""
        all_ids = {}
        groups = defaultdict(list)
        totals = defaultdict(list)
        labels = [('Completed', 'Achevé'), ('In progress', 'En cours'), ('Terminated', 'Arrêté')]
        for layer, (en, fr) in enumerate(labels):
            versions = {}
            for edition in ('IA', 'IAlt', 'IFr'):
                obj = self.data(f'{edition}{layer}.json')
                assert not obj.get('exceededTransferLimit')
                attrs = [r['attributes'] for r in obj['features']]
                versions[edition] = {str(r['project_id']): r for r in attrs}
                assert len(versions[edition]) == len(attrs)
            assert versions['IA'] == versions['IAlt']
            assert versions['IA'].keys() == versions['IFr'].keys()
            for k, r in versions['IA'].items():
                z = versions['IFr'][k]
                assert k not in all_ids and k.isdigit()
                assert r['project_state_en'] == en and z['project_state_fr'] == fr
                assert all(r[f] == z[f] for f in ('start_date', 'updated_at', 'province_codes'))
                assert r['start_date'] <= r['updated_at']
                all_ids[k] = r
                province = r['province_codes']
                p = period(r['start_date'])
                totals[p, en].append(r['updated_at'])
                for dim, level in [('start_year', r['start_date'][:4]), ('update_period', period(r['updated_at'])),
                    ('geography', 'Multi' if ';' in province else province), ('project_cat_en', r['project_cat_en'])]:
                    groups[p, dim, level, en].append((r['start_date'], r['updated_at']))
            print('IAAC', en, len(versions['IA']), max(r['updated_at'] for r in versions['IA'].values()))
        audit = {k: dict(assessments=len(v), earliest_start=min(t[0] for t in v), last_update=max(t[1] for t in v)) for k, v in groups.items()}
        result = {k: dict(assessments=len(v), latest_update=max(v)) for k, v in totals.items()}
        self.compare('data/inputs/registry/iaac.csv', ['start_period', 'dimension', 'level', 'state'], audit)
        self.compare('results/registry/assessment-states.csv', ['start_period', 'state'], result)
        # Crosswalk labels are hand-reviewed reference keys, not inferred from other tables.
        links = {
            '17520': 'KIN', '21799': 'NG', '48445': 'MOR', '62225': 'AJX', '65505': 'FRO',
            '80020': 'CGL', '80032': 'PNW', '80061': 'TMX', '80073': 'EAS', '80101': 'GRM',
            '80115': 'SAG', '80339': 'NPU', '83479': 'NPU',
        }
        self.compare('sources/national/iaac-links.csv', ['assessment'],
                     {(k,): {'project_id': tag} for k, tag in links.items()})
        names = {}
        for k, tag in links.items():
            r = all_ids[k]
            names[k,] = dict(project_id=tag, inventory_title=r['project_name_en'],
                             label=r['project_state_en'], start=r['start_date'],
                             updated=r['updated_at'], url=r['project_url_en'])
        self.compare('data/inputs/registry/iaac-named.csv', ['assessment'], names)
        print('IAAC terminations started under Trudeau, last updated under Carney',
              len(groups['Trudeau', 'update_period', 'Carney', 'Terminated']))
        print('IAAC Terminated by start', {k[0]: len(v) for k, v in totals.items() if k[1] == 'Terminated'})

    def bc(self):
        """The public statement measure is strictly non-blank text in one source field."""
        data = self.data('BCwfs.json')
        rows = [r['properties'] for r in data['features']]
        assert len(rows) == data['numberMatched'] == data['numberReturned'] == len({r['PROJECT_ID'] for r in rows})
        assert {r['LAST_UPDATE'] for r in rows} == {'2024-12-01Z'}
        assert {r['FIRST_NATION_IND'] for r in rows} == {'TRUE', 'FALSE'}
        group = defaultdict(list)
        status = defaultdict(list)
        for r in rows:
            s = r['PROJECT_STATUS']
            ind = r['FIRST_NATION_IND']
            statement = int(bool((r['FIRST_NATION_AGREEMENT'] or '').strip()))
            value = r['ESTIMATED_COST']
            group[s, ind, statement].append(value)
            status[s].append((value, ind == 'TRUE', statement))
            status['All'].append((value, ind == 'TRUE', statement))
        check = {}
        for k, values in group.items():
            check[k] = dict(records=len(values), missing=values.count(None),
                 **{f'gt_{cut}': sum((v or 0) > cut for v in values) for cut in LIMITS})
        self.compare('data/inputs/registry/bc.csv', ['status', 'involvement', 'public_statement_field'], check)
        recalc = {}
        for s, records in status.items():
            for limit in (None, *LIMITS):
                subset = [r for r in records if limit is None or (r[0] or 0) > limit]
                recalc[s, f'>{limit}m' if limit else 'all'] = dict(base=len(records),
                    missing_cost_base=sum(v is None for v, i, t in records), records=len(subset),
                    involvement=sum(i for v, i, t in subset), statements=sum(t for v, i, t in subset), both=sum(i * t for v, i, t in subset))
        self.compare('results/registry/bc-involvement.csv', ['listing', 'screen'], recalc)
        print('B.C.', recalc['All', 'all'], recalc['All', '>100m'])

    def flows(self):
        """Read each contemporary update, retaining that edition's opening dollar comparison."""
        # Inspection regions in PDF points (x0, y0, x1, y1 from top left).
        # Checked with PyMuPDF 1.26.6 and page renders. The parser uses the full indicated page.
        # 2016 (25,565,590,730)  2017 (53,61,562,248)   2018 (54,49,560,254)
        # 2019 (49,42,550,243)   2020 (55,32,552,230)   2021 (52,55,563,672)
        # 2022 (51,295,561,560)  2023 (64,337,561,608)
        pages = {2016: 7, 2017: 8, 2018: 8, 2019: 8, 2020: 6, 2021: 6, 2022: 7, 2023: 6}
        annual = {}
        balance = {}
        updates = {}
        for y in range(2016, 2025):
            if y < 2024:
                file = f'N{y}.pdf'
                page = str(pages[y])
                text = subprocess.run(['pdftotext', '-layout', '-f', page, '-l', page, '-', '-'],
                    input=self.read(file), stdout=subprocess.PIPE, check=True).stdout.decode('utf-8')
            else:
                file = 'N2024.html'
                text = re.sub('<[^>]*>', ' ', self.read(file).decode('utf-8'))
            if y <= 2020:
                # Current vintage is the last column for each of five successive rows.
                rows = text.split('Changes from', 1)[1].splitlines()
                counts = [re.findall(r'(\d+) projects', line) for line in rows]
                money = [re.findall(r'\$(\d+)B', line) for line in rows]
                counts = [r for r in counts if r][:5]
                money = [r for r in money if r][:5]
                assert len(counts) == len(money) == 5
                n = [int(r[-1]) for r in counts][:4]
                costs = [D(r[-1]) for r in money][:4]
                opening, closing = map(int, counts[-1][-2:])
                startval, endval = map(D, money[-1][-2:])
            else:
                page_text = ' '.join(text.split())
                if y <= 2023:
                    summary = page_text.split('Notably,' if y == 2021 else 'In summary,', 1)[1]
                    summary = summary.split('Table 1:', 1)[0]
                    opening, closing = map(int, re.search(r'\(from (\d+) to (\d+)\)', summary).groups())
                    startval, endval = map(D, re.search(r'\(from \$(\d+)\s*[Bb]\w* to \$(\d+)', summary).groups())
                else:
                    inventory = re.findall(r'In (202[34]), the total number of active projects was (\d+) \(\$([.\d]+)B\)', page_text.split("verification review", 1)[0])
                    assert [x[0] for x in inventory] == ['2023', '2024']
                    opening, closing = [int(x[1]) for x in inventory]
                    startval, endval = [D(x[2]) for x in inventory]
                    start = re.search(r'\d+ projects were added to the inventory', page_text)
                    summary = page_text[start.start():]
                    summary = summary.split('duplicate projects', 1)[0]
                    assert 'verification review' in summary
                    chart = re.search(r'Between 2023 and 2024.*?(\d+) projects became inactive', page_text)
                assert 'put on hold' in summary
                items = re.findall(r'(\d+) projects (?:were|representing)[^$]*\$([.\d]+)\s*(million|billion|B)', summary)
                assert len(items) == 4, (y, items)
                n = [int(x[0]) for x in items]
                costs = [D(x[1]) / (1000 if x[2] == 'million' else 1) for x in items]
                if y == 2024:
                    assert sum(n[2:]) == int(chart[1])
            if y == 2016:
                annual[2015,] = dict(document=file, active=opening, active_bn=startval)
            prior = annual[y - 1,]
            assert prior['active'] == opening and closing == opening + n[0] - sum(n[1:])
            wording = ('on hold or ' if y >= 2021 else '') + 'suspended or cancelled'
            annual[y,] = dict(document=file, interrupt_scope=wording, adds=n[0], added_bn=costs[0], completed=n[1],
                completed_bn=costs[1], interrupted=n[2], interrupted_bn=costs[2], removed=n[3], removed_bn=costs[3],
                active=closing, active_bn=endval, prior_bn_in_vintage=startval)
            real = {f'interrupted_{i}_2025_bn': rounded(costs[2] * self.price[2025][i] / self.price[y][i], 3) for i in ('cpi', 'gfcf')}
            balance[y,] = dict(boundary=int(y == 2016), prior_n=opening, added=n[0], completed=n[1], interrupted=n[2],
                other_removals=n[3], active=closing, interrupted_reported_bn=costs[2], **real,
                prior_restatement_bn=startval - prior['active_bn'], unallocated_change_bn=endval - startval - costs[0] + sum(costs[1:]),
                wording=wording)
        webpage = ' '.join(re.sub('<[^>]*>', ' ', self.read('N1').decode('utf-8')).split())
        head = re.search(r'Total (\d+) \$([.\d]+)B', webpage)
        annual[2025,] = dict(document='N1', active=int(head[1]), active_bn=D(head[2]))
        self.headline = annual[2025,]
        for first, last in ((2017, 2020), (2021, 2024)):
            sums = {c: sum(balance[y,][c] for y in range(first, last + 1)) for c in ('added', 'completed', 'interrupted', 'other_removals')}
            updates[first, last] = dict(**sums, opening=annual[first - 1,]['active'], closing=annual[last,]['active'],
                includes_holds=int(first >= 2021))
        self.compare('sources/national/annual.csv', ['vintage'], annual)
        self.compare('results/national/balance.csv', ['vintage'], balance)
        self.compare('results/national/updates.csv', ['first', 'last'], updates)
        print('NRCan flows', updates)

    def worksheet(self, language):
        """Read cached values from the XML directly, retaining text identifiers."""
        book = zipfile.ZipFile(io.BytesIO(self.read('MPI_2025_Active_Projects_' + language + '.xlsx')))
        xml = lambda part: ET.fromstring(book.read('xl/' + part + '.xml'))
        shared = [''.join(t.text or '' for t in entry.iterfind('.//{*}t')) for entry in xml('sharedStrings')]
        part = 'worksheets/sheet' + ('4' if language == 'en' else '3')
        sheet = xml(part)
        rows = {}
        for row in sheet.iterfind('{*}sheetData/{*}row'):
            i = int(row.get('r'))
            record = {}
            for c in row.iterfind('{*}c'):
                col = c.get('r')[:-len(str(i))]
                value = c.findtext('{*}v')
                if value is None:
                    continue
                record[col] = shared[int(value)] if c.get('t') == 's' else value
            if record:
                rows[i] = record
        return rows

    def stock(self):
        translation = {
            'Annoncé et planifié': 'Announced & Planning', 'En construction': 'Under Construction',
            'En révision': 'In Review', 'Approuvé': 'Approved', 'Retiré – Inéligible': 'Removed – Ineligible',
            'Suspendu (officiel)': 'Suspended (Formal)', 'En attente (Informel)': 'On Hold (Informal)',
            'En production': 'In Production', 'AUCUN CHANGEMENT': 'NO CHANGE', 'AJOUT NOUVEAU': 'ADDITION NEW',
            'PROGRESSION': 'PROGRESSION', 'AJOUT ANCIEN': 'ADDITION OLD', 'AJOUT COÛT': 'ADDITION COST', 'RECUL': 'REGRESSION',
            'Énergie': 'Energy', 'Minier': 'Mining', 'Forêt': 'Forest', None: 'blank'}
        data = {}
        for lang in ['en', 'fr']:
            sheet = self.worksheet(lang)
            headers = sheet.pop(1)
            assert '2025' in headers['W'] and '2024' in headers['X'] and 'CAD' in headers['W']
            data[lang] = {r['A']: r for r in sheet.values()}
            assert len(data[lang]) == len(sheet)
        assert data['en'].keys() == data['fr'].keys()
        assert len(data['en']) == self.headline['active']
        assert all(len(key) == 4 and key.isdigit() for key in data['en'])
        groups = defaultdict(list)
        prior = defaultdict(list)
        self.electricity = set()
        types = {'Électricité': 'Electricity', 'Pétrole et gaz': 'Oil and gas', 'Autre': 'Other', '': '', None: None}
        for k, e in data['en'].items():
            f = data['fr'][k]
            assert all(e.get(c) == f.get(c) for c in 'EWX')
            for c in 'TUVY':
                assert e.get(c, 'blank').casefold() == translation[f.get(c)].casefold(), (k, c)
            assert types[f.get('AC')] == e.get('AC')
            current = D(e['W'])
            if e['E'] in ('ON', 'MB', 'SK') and e.get('AC') == 'Electricity' and current > 100:
                self.electricity.add(k)
            old = D(e['X']) if e.get('X') else None
            assert current > 0
            region = {'Qc': 'QC', 'YK': 'YT'}.get(e['E'], e['E'])
            status = translation[f['T']]
            movement = e['V']
            for d in [('region', region), ('industry', e['Y']), ('status', status), ('movement', movement), ('all', 'Canada')]:
                groups[d].append((current, old))
            prior[movement, translation[f.get('U')]].append((current, old))

        def diffs(vals):
            paired = [(c, o) for c, o in vals if o is not None]
            return dict(records=len(vals), paired=len(paired), paired_prior_m=rounded(sum(o for c, o in paired), 9),
                paired_current_m=rounded(sum(c for c, o in paired), 9), higher=sum(c > o for c, o in paired),
                lower=sum(c < o for c, o in paired), crossed_up=sum(o <= 100 < c for c, o in paired),
                crossed_down=sum(c <= 100 < o for c, o in paired))
        self.compare('data/inputs/national/mpipairs.csv', ['movement', 'prior'], {k: diffs(v) for k, v in prior.items()})
        sizes = {}
        thresholds = {}
        changes = {}
        for (dim, level), vals in groups.items():
            total = sum(c for c, o in vals)
            if dim == 'all':
                assert rounded(total / 1000, 1) == self.headline['active_bn']
                print('NRCan active workbooks', len(vals), rounded(total, 9), 'CAD million', diffs(vals))
            if dim == 'movement':
                rec = diffs(vals)
                delta = rec.pop('paired_current_m') - rec.pop('paired_prior_m')
                changes[level,] = dict(**rec, current_bn=rounded(total / 1000, 3),
                    paired_revision_bn=rounded(delta / 1000, 3) if rec['paired'] else '')
            for cut in (0, *LIMITS):
                amounts = [v for v, o in vals if v > cut]
                boundary = sum(v == cut for v, o in vals)
                n = len(amounts)
                # Resolve binary export tails at the aggregate's 9 decimal places in CAD millions.
                # One national status subtotal lies at a half-unit in the billion-dollar display.
                worth = rounded(sum(amounts), 9)
                if rounded(worth / 1000, 3) != rounded(sum(amounts) / 1000, 3):
                    print('Display precision check', dim, level, cut, sum(amounts), '->', worth)
                k = dim, level, cut
                sizes[k] = dict(records=n, value_million=rounded(worth, 9), at_boundary=boundary)
                if cut:
                    thresholds[k] = dict(base_records=len(vals), above=n, at_boundary=boundary, percent_records=pct(n, len(vals)),
                        above_bn=rounded(worth / 1000, 3), percent_value=pct(worth, total))
        self.compare('data/inputs/national/mpistock.csv', ['dimension', 'level', 'strict_gt_million'], sizes)
        self.compare('results/national/thresholds.csv', ['dimension', 'level', 'strict_gt_million'], thresholds)
        self.compare('results/national/changes.csv', ['movement'], changes)
        print('NRCan >100', thresholds['all', 'Canada', 100])
        self.maps(data['en'])

    def draws(self):
        """Verify ordered discovery pools. Final case eligibility needs external evidence."""
        candidates = {9: set(), 10: self.electricity, 11: set(), 12: set()}
        named = {548, 614, 617, 3031, 3579}
        slot_by_status = {'Completed': 11, 'Cancelled': 12}
        for pid, series in self.hs.items():
            _, cost, sector, _, _, first_date = series[0]
            if cost is None or cost <= 100:
                continue
            if first_date > CHANGE and sector in {'Industrial', 'Infrastructure'}:
                candidates[9].add(pid)
            slot = slot_by_status.get(self.now.get(pid))
            if slot and series[-1][5] >= START and sector in BROAD and pid not in named:
                candidates[slot].add(pid)
        for slot, candidates_for_slot in candidates.items():
            ranks = []
            for pid in candidates_for_slot:
                value = '|'.join(('ca-2015-study-v1', str(slot), str(pid)))
                ranks.append(hashlib.sha256(value.encode('utf-8')).hexdigest())
            expected = {(slot, j): {'sha256': code} for j, code in enumerate(sorted(ranks), 1)}
            self.compare(f'data/inputs/sampling/{slot}.csv', ['slot', 'position'], expected)
        print('Candidate pools', {s: len(ids) for s, ids in candidates.items()})

    def maps(self, workbook):
        """Check the national DBF subset and geometry index. Do not export individual records."""
        archive = zipfile.ZipFile(io.BytesIO(self.read('major_projects_inventory.shp.zip')))
        geometry = Counter()
        sectors = Counter()
        ids = set()
        for kind, code in (('point', 1), ('line', 3)):
            base = 'major_projects_inventory_' + kind
            dbf = archive.read(base + '.dbf')
            shp = archive.read(base + '.shp')
            shx = archive.read(base + '.shx')
            count, start, width = struct.unpack_from('<IHH', dbf, 4)
            assert len(shx) == 100 + count * 8
            for stream in (shp, shx):
                assert struct.unpack_from('>I', stream, 24)[0] * 2 == len(stream)
                assert struct.unpack_from('<I', stream, 32)[0] == code
            # In DBF each field descriptor occupies 32 bytes before the record area.
            fields = {}
            pos = 1
            for i in range(32, start - 1, 32):
                key = dbf[i:i + 11].rstrip(b'\x00').decode('ascii')
                size = dbf[i + 16]
                fields[key] = slice(pos, pos + size)
                pos += size
            assert pos == width
            for j in range(count):
                offset, length = struct.unpack_from('>II', shx, 100 + 8 * j)
                assert struct.unpack_from('>II', shp, 2 * offset) == (j + 1, length)
                assert struct.unpack_from('<I', shp, 2 * offset + 8)[0] == code
                r = dbf[start + j * width:start + (j + 1) * width]
                assert r[0:1] == b' '
                project = r[fields['id']].strip().decode('ascii')
                assert project not in ids and project in workbook
                ids.add(project)
                x = workbook[project]
                value = D(r[fields['cap_cost']].strip().decode('ascii').replace(',', ''))
                assert abs(value - D(x['W'])) <= D('0.005')
                assert all((value > cut) == (D(x['W']) > cut) for cut in LIMITS)
                assert x['S'].lower() == kind
                assert x['Y'] == r[fields['sector']].strip().decode('ascii')
                geometry[kind] += 1
                sectors[x['Y']] += 1
        omitted = Counter(row.get('S', 'blank') for pid, row in workbook.items() if pid not in ids)
        print('National map subset', geometry, sectors, 'omitted workbook geometry labels', omitted)
        assert geometry == {'point': 295, 'line': 23}
        assert sectors == {'Energy': 172, 'Mining': 127, 'Forest': 19}
        assert omitted == {'Point': 44, 'Line': 8, 'blank': 104}


def main():
    if not __debug__:
        raise RuntimeError('Run without -O so source checks are enabled.')
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--raw', type=Path, required=True, help='Directory of local public originals')
    cli.add_argument('--repo', type=Path, default=Path('.'), help='Repository root')
    args = cli.parse_args()
    audit = Audit(args.repo, args.raw)
    audit.prices()
    audit.flows()
    audit.stock()
    audit.iaac()
    audit.bc()
    audit.history()
    audit.histories()
    audit.horizons()
    audit.screen()
    audit.draws()
    digest = hashlib.sha256()
    for filename, sha in sorted(audit.files.items()):
        digest.update(f'{sha}  {filename}\n'.encode('utf-8'))
    print('Raw originals', len(audit.files), 'SHA-256 of sorted checksum list', digest.hexdigest())
    if digest.hexdigest() != REVIEWED_DIGEST:
        print('A source differs from the reviewed December 2026 copy. Review this version separately.')
    print('Tables', len(audit.compared), 'non-key cells compared', sum(audit.compared.values()))
    for error in audit.errors[:30]:
        print('Difference', *error)
    if audit.errors:
        raise SystemExit(f'{len(audit.errors)} differences. Inspect before use.')
    print('Recalculation agrees with the checked tables.')


if __name__ == '__main__':
    main()
