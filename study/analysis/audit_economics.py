"""Offline verification of the economic tables. Run with --tables CSV_DIRECTORY --raw ORIGINALS.
Independent of the collector's implementation. Uses the standard library and Poppler pdftotext.
"""
import argparse
import calendar
import csv
import hashlib
import io
import re
import subprocess
import zipfile
from collections import defaultdict
from datetime import date
from decimal import Decimal as D, ROUND_HALF_UP
from html import unescape
from pathlib import Path


def round_to(value, places=2):
    return D(value).quantize(D(1).scaleb(-places), rounding=ROUND_HALF_UP)


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def days(ym):
    return calendar.monthrange(int(ym[:4]), int(ym[5:]))[1]


class Review:
    def __init__(self, tables, raw):
        self.tables = tables
        self.raw = raw
        self.results = {}
        self.cells = 0
        self.checked = []
        self.files = {}
        self.issues = []
        self.values = {}

    def sources(self):
        hashes = set()
        sources = rows(self.tables / 'sources.csv')
        for r in sources:
            name = r['source_id']
            files = list(self.raw.glob(name + '.*'))
            assert len(files) == 1, name
            path = files[0]
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            assert digest == r['sha256'], name
            hashes.add(digest)
            assert int(name[1:]) not in self.files
            self.files[int(name[1:])] = path
        print(f'{len(sources)} references match their hashes, {len(hashes)} distinct originals.')

    def compare(self, name, keys, calculated):
        table = rows(self.tables / (name + '.csv'))
        found = {tuple(r[c] for c in keys.split()): r for r in table}
        assert len(found) == len(table), (name, 'duplicate keys')
        expected = {tuple(str(x) for x in k): v for k, v in calculated.items()}
        for k in expected.keys() ^ found.keys():
            self.issues.append((name, k, 'key mismatch'))
        for k in expected.keys() & found.keys():
            for column, value in expected[k].items():
                self.cells += 1
                x = found[k][column]
                if isinstance(value, (D, int)) and x:
                    x = D(x)
                if x != value:
                    self.issues.append((name, k, column, 'recalculated', value, 'file', x))
        self.checked.append(name)

    def page(self, key, p):
        cmd = ['pdftotext', '-layout', '-f', str(p), '-l', str(p), str(self.files[key]), '-']
        text = subprocess.check_output(cmd).decode('utf-8')
        return ' '.join(text.split())

    def text(self, key):
        text = self.files[key].read_text(encoding='utf-8-sig', errors='replace')
        return ' '.join(unescape(re.sub('<[^>]+>', ' ', text)).split())

    def physical(self):
        # Scale measured product rates to actual barrels each month before combining months.
        factor = D('6.2898')
        assert '6.2898' in self.files[103].read_text(encoding='utf-8-sig')
        self.compare('parameters', 'parameter', {('unit_conversion',): dict(value=factor, unit='bbl/m³')})
        tmx = 'Trans Mountain'
        groups = defaultdict(dict)
        capacity = {}
        for key, series, first, last in [
            (100, tmx, '2023-01', '2026-09'),
            (104, 'Trans Mountain archive', '2023-01', '2023-12'),
            (105, 'Existing Keystone', '2025-01', '2025-12'),
        ]:
            for r in rows(self.files[key]):
                ym = r['Date'][:7]
                if not first <= ym <= last:
                    continue
                assert ym == f"{r['Year']}-{int(r['Month']):02}"
                point = r['Key Point']
                value = r['Throughput (1000 m3/d)']
                if key == 100 and point == 'system':
                    assert not value and ym not in capacity
                    capacity[ym] = D(r['Available Capacity (1000 m3/d)'])
                if not value:
                    continue
                if key == 105:
                    assert 'Haskett' in point
                    point = 'Haskett'
                assert point in ('Burnaby', 'Sumas', 'Westridge', 'Haskett')
                assert (r['Trade Type'] == 'export') == (point != 'Burnaby')
                product = r['Product']
                assert product in {'domestic light', 'domestic heavy', 'refined petroleum products'}
                rates = groups[series, ym, point]
                assert product not in rates
                rates[product] = D(value)
        assert len(capacity) == 45
        self.compare('capacity_inputs', 'month', {(k,): dict(available_thousand_m3_day=v) for k, v in capacity.items()})
        monthly = {}
        barrels = defaultdict(D)
        crude = defaultdict(D)
        for (series, ym, point), rates in groups.items():
            total = sum(rates.values())
            oil = rates['domestic light'] + rates['domestic heavy']
            monthly[series, ym, point] = dict(reported_products=len(rates), throughput_thousand_m3_day=total,
                                               crude_thousand_m3_day=oil)
            bbl = total * 1000 * days(ym) * factor
            barrels[series, point, ym] += bbl
            barrels[series, 'All delivery points', ym] += bbl
            if series == tmx and point in ('Sumas', 'Westridge'):
                crude[int(ym[:4])] += oil * 1000 * days(ym)
        self.compare('monthly_inputs', 'series month point', monthly)
        self.exports = crude
        windows = {
            'ramp': ('2024-05', '2024-05'), 'regulator': ('2024-06', '2025-06'),
            'before2024': ('2024-01', '2024-04'), 'after2024': ('2024-05', '2024-12'),
            'pre12': ('2023-05', '2024-04'), 'post12': ('2024-05', '2025-04'),
            '9m2025': ('2025-01', '2025-09'), '9m2026': ('2026-01', '2026-09'),
            'archive2023': ('2023-01', '2023-12'), 'keystone2025': ('2025-01', '2025-12'),
        }
        for year in ('2023', '2024', '2025'):
            windows[year] = (year + '-01', year + '-12')
        combined = 'All delivery points'
        self.daily = {m: barrels[tmx, combined, m] / days(m) for m in capacity}
        flows, use, averages = {}, {}, {}
        for w, (first, last) in windows.items():
            months = [m for m in capacity if first <= m <= last]
            n = sum(days(m) for m in months)
            dims = dict(first_month=first, last_month=last, days=n)
            if w not in ('archive2023', 'keystone2025'):
                available = sum(capacity[m] * days(m) for m in months) * factor * 1000
                used = sum(barrels[tmx, combined, m] for m in months)
                ratios = [100 * self.daily[m] / (capacity[m] * 1000 * factor) for m in months]
                use[w,] = dict(**dims, mean_bbl_day=round_to(used/n, 0),
                    mean_available_bbl_day=round_to(available/n, 0), aggregate_use_percent=round_to(100 * used/available),
                    mean_monthly_percent=round_to(sum(ratios)/len(ratios)), min_monthly_percent=round_to(min(ratios)),
                    max_monthly_percent=round_to(max(ratios)))
            if w in ('ramp', 'regulator'):
                continue
            series = {'archive2023': 'Trans Mountain archive', 'keystone2025': 'Existing Keystone'}.get(w, tmx)
            points = ['Haskett'] if w == 'keystone2025' else ['Burnaby', 'Sumas', 'Westridge', combined]
            for point in points:
                assert all((series, point, m) in barrels for m in months)
                volume = sum(barrels[series, point, m] for m in months)
                averages[w, point] = volume / n
                flows[series, w, point] = dict(**dims, barrels=round_to(volume, 0), barrels_per_day=round_to(volume / n))
        self.compare('physical', 'series window point', flows)
        self.compare('use', 'window', use)
        for end, start in [('2025', '2023'), ('post12', 'pre12'), ('9m2026', '9m2025'), ('2025', 'archive2023')]:
            for point in ([combined, 'Burnaby', 'Westridge', 'Sumas'] if start == '2023' else [combined]):
                suffix = 'all' if point == combined else point.lower()
                self.results[f'flow_{end}_vs_{start}_{suffix}'] = round_to(averages[end, point] - averages[start, point])
        self.results['barrels_change'] = round_to(365 * (averages['2025', combined] - averages['2023', combined]), 0)
        self.results['archive_gap'] = round_to(averages['2023', combined] - averages['archive2023', combined])
        print('Mainline bbl/day', {w: round_to(v) for (w, p), v in averages.items() if p == combined})
        print('Existing Keystone bbl/day', round_to(averages['keystone2025', 'Haskett']))

    def market(self):
        obs, out, annual = {}, {}, {}
        for key, series in ((110, 'PADD'), (111, 'Oil Type')):
            for r in rows(self.files[key]):
                y = int(r['Year'])
                if 2023 <= y <= 2025:
                    vals = dict(m3=D(r['Volume (m3/d)']), bbl=D(r['Volume (bbl/d)']))
                    obs[y, series, r[series]] = dict(**vals, period_basis='daily average')
        with self.files[114].open(encoding='latin1', newline='') as f:
            records = csv.reader(f)
            next(records)
            for r in records:
                if r and r[0] in ('2023', '2024', '2025'):
                    ym = f'{r[0]}-{list(calendar.month_name).index(r[1].strip()):02}'
                    obs[ym, 'Rail', 'Total'] = dict(m3=D(r[2].replace(',', '')), bbl=D(r[4].replace(',', '')),
                                                      period_basis='monthly total')
        self.compare('national_inputs', 'period series category', obs)
        for y in range(2023, 2026):
            n = 365 + calendar.isleap(y)
            for label, unit in [('m3', 'm³/day'), ('bbl', 'bbl/day')]:
                total = obs[y, 'Oil Type', 'Total'][label]
                assert abs(total - obs[y, 'PADD', 'Total'][label]) <= D('.05')
                annual[y, 'Canadian crude exports, all modes', unit] = total
                annual[y, 'Canadian crude exports, rail', unit] = sum(
                    obs[f'{y}-{m:02}', 'Rail', 'Total'][label] for m in range(1, 13)) / n
            for dest in ('PADD II', 'PADD III', 'PADD V', 'Other'):
                annual[y, 'Canadian crude exports, ' + dest, 'bbl/day'] = obs[y, 'PADD', dest]['bbl']
            annual[y, 'Sumas and Westridge crude deliveries labelled export', 'm³/day'] = self.exports[y] / n
        for (year, series, unit), x in annual.items():
            out[year, series, unit] = dict(annual_daily_mean=round_to(x), change_from_2023=round_to(x - annual[2023, series, unit]))
        self.compare('market', 'year series unit', out)

    def record(self, period, **items):
        for name, value in items.items():
            assert name not in self.values
            self.values[name] = (str(period), D(str(value)))

    def price(self):
        panel = {}
        for key, fn, vector, kind, definition in [
            (118, '36100130.csv', 'v62471023', 'GDP implicit', 'Gross domestic product at market prices'),
            (119, '18100005.csv', 'v41693271', 'CPI all-items', 'All-items'),
        ]:
            with zipfile.ZipFile(self.files[key]) as z, z.open(fn) as data:
                for row in csv.DictReader(io.TextIOWrapper(data, encoding='utf-8-sig')):
                    y = row['REF_DATE']
                    if row['VECTOR'] != vector or y not in ('2023', '2024', '2025'):
                        continue
                    assert row['GEO'] == 'Canada' and not row['STATUS']
                    assert definition in row.values(), row
                    if key == 118:
                        assert row['Index'] == 'Implicit price indexes'
                    panel[y, vector] = dict(value=D(row['VALUE']), unit=row['UOM'], series=kind)
        exchange = list(csv.reader(self.files[117].read_text(encoding='utf-8-sig').splitlines()))[-2:]
        assert exchange[0] == ['date', 'FXUSDCAD'] and exchange[1][0] == '2020-03-31'
        self.fx = D(exchange[1][1])
        panel['2020-03-31', 'FXUSDCAD'] = dict(value=self.fx, unit='CAD/USD', series='USD daily average')
        self.compare('price_inputs', 'date vector', panel)
        real = {}
        reports, repriced = {}, {}
        for r in rows(self.files[159]):
            y = r['Year']
            if r['Pipeline name'] != 'Trans Mountain pipeline' or r['Financial measure'] != 'Revenue (million $)':
                continue
            if '2023' <= y <= '2025':
                assert r['Temporal period description'] == 'Jan - Dec ' + y
                reports[y] = round_to(r['Value'], 1)
        for y, rev in sorted(reports.items()):
            self.record(y, **{'reg' + y: rev})
            summary = dict(reported_regulatory_revenue=rev)
            for label, vector in [('gdp_prices', 'v62471023'), ('cpi', 'v41693271')]:
                base = panel['2025', vector]['value']
                real[y, vector] = rev * base / panel[y, vector]['value']
                summary['at_2025_' + label] = round_to(real[y, vector], 1)
                summary['change_since_2023_at_2025_' + label] = round_to(real[y, vector] - real['2023', vector], 1)
            repriced[y,] = summary
        self.compare('prices', 'year', repriced)

    def timing(self):
        # Dates independently read from public notices and issuer reports.
        dates = {
            'court': ('2018-08-30', 'E031'), 'direction': ('2019-06-18', 'E057'),
            'certificate': ('2019-06-21', 'E034'), 'restart': ('2019-08-22', 'E035'),
            'weld': ('2024-04-11', 'E053'), 'clearance': ('2024-04-30', 'E042'),
            'service': ('2024-05-01', 'E018'),
        }
        assert '2019-06-21] The NEB has issued a Certificate' in self.text(34)
        assert 'August 22, 2019 construction was restarted' in self.page(35, 6)
        assert 'April 30, 2024' in self.text(1) and 'May 1, 2024' in self.page(5, 3)
        self.compare('date_inputs', 'milestone', {(s,): dict(date=v[0], source_id=v[1]) for s, v in dates.items()})
        for start, end in [('court', 'certificate'), ('court', 'restart'), ('clearance', 'service')]:
            self.results[start + '_to_' + end] = (date.fromisoformat(dates[end][0]) - date.fromisoformat(dates[start][0])).days
        # PBO 2020 Table 3-2. Extract only rows marked no change at the reference construction cost.
        assert 'December 08, 2020' in self.page(45, 1)
        assert 'June 22, 2022' in self.page(48, 1)
        t = self.page(45, 16)
        matched = re.findall(r'Dec 31, \$12.6 billion (?:\(ref. case\) )?No change \(ref. case\) (.*?) (202[23]) ', t)
        levels = {y: [int(s.replace(',', '')) for s in vals.replace('- ', '-').split()] for vals, y in matched}
        assert set(levels) == {'2022', '2023'} and all(len(v) == 6 for v in levels.values())
        pairs, scenarios = {}, {}
        common = dict(model_date='2020-12-08', construction_billion_CAD=D('12.6'), utilization='reference', unit='million CAD')
        for j, (early, late) in enumerate(zip(levels['2022'], levels['2023'])):
            mode, rate = ('contract' if j < 3 else 'cost of service'), str(8.0 + (j % 3) / 2)
            a, b = '2022-12-31', '2023-12-31'
            for date_label, value in [(a, early), (b, late)]:
                scenarios[mode, rate, date_label] = dict(**common, system_npv=value)
            pairs[mode, rate] = dict(**common, early_service=a, late_service=b, early_npv=early,
                                      late_npv=late, late_less_early=late - early)
        self.compare('pbo_inputs', 'after_20_years long_term_rate_percent service_date', scenarios)
        self.compare('timing', 'after_20_years long_term_rate_percent', pairs)
        pbo22 = self.page(48, 8)
        assert 'Reference Case - 600 In-service date One-year delay - 1,700 - 1,200' in pbo22
        self.record('2022-06-22', pbo22_ref=-600, pbo22_late=-1700, pbo22_diff=-1200)
        self.results['pbo22_levels'] = -1700 - (-600)
        print('PBO 2020 paired changes, CAD millions', [r['late_less_early'] for r in pairs.values()])
        print('PBO 2022 displayed levels give -1100, printed change -1200, CAD millions.')

    def revenue(self):
        # The first pair is annual. The second block is the last two columns of the nine-month report.
        for source, page, current, previous in [(2, 19, '2025', '2024'), (17, 8, '9m2026', '9m2025')]:
            t = self.page(source, page)
            s = t[t.index('Firm services'):].split('Lease', 1)[0]
            nums = [int(x.replace(',', '').replace('(', '-').replace(')', ''))
                    for x in re.findall(r'\(?[0-9][0-9,]*\)?', s)]
            width = 2 if source == 2 else 4
            assert len(nums) == 4 * width
            for j, period in enumerate([previous, current]):
                amounts = [nums[(i + 1) * width - 1 - j] for i in range(4)]
                assert sum(amounts[:3]) == amounts[3]
                dt = period if width == 2 else period[-4:] + '-09-30'
                self.record(dt, **{name + period: v for name, v in zip(('firm', 'fee', 'adj', 'transport'), amounts)})
            for name in ['firm', 'fee', 'adj', 'transport']:
                self.results[name + current + '_change'] = self.values[name + current][1] - self.values[name + previous][1]
        self.record(2024, lease2024=62, other2024=2, total2024=1882)
        self.record(2025, lease2025=63, other2025=3, total2025=3004, openingliab=113)
        assert 'Puget Pipeline provides services on a non-firm basis' in self.page(2, 14)
        self.results['canadian_service_min'] = self.values['firm2025'][1] + self.values['adj2025'][1]
        self.results['canadian_service_max'] = self.results['canadian_service_min'] + self.values['fee2025'][1]
        for year, source in [(2025, 106), (2026, 24)]:
            assert 'May 1, ' + str(year) in self.page(source, 1)
            for kind, p in [('spot', 2), ('firm', 3)]:
                t = self.page(source, p)
                if kind == 'firm':
                    assert '15 Year' in t and '< 75,000' in t
                m = re.search(r'Westridge Tank Metered ([.\d]+) Heavy Crude Petroleum ([.\d]+) ([.\d]+)', t)
                total, fixed, variable = map(D, m.groups())
                suffix = '25' if year == 2025 else ''
                self.record(f'{year}-05-01', **{kind + 'rate' + component + suffix: v for component, v in
                            [('fixed', fixed), ('variable', variable), ('total', total)]})
                self.results[f'{kind}{year}_published_residual'] = total - fixed - variable
                self.results[f'{kind}{year}_rate'] = round_to(total / D('6.2898'), 4)
        launch = {}
        t = self.page(134, 6)
        assert '33,915 135,216 210,717 379,848' in t and '300,000 412,000 704,000 471,000' in t
        for month, suffix, bpd, revenue in [(4, 'apr', 300000, 33915), (5, 'may', 412000, 135216), (6, 'jun', 704000, 210717)]:
            ym = f'2024-{month:02}'
            self.record(ym, **{'launchflow_' + suffix: bpd, 'launchrev_' + suffix: revenue})
            launch[ym,] = dict(days=days(ym), tmc_bbl_day=bpd, cer_bbl_day=round_to(self.daily[ym]),
                cer_less_tmc_bbl_day=round_to(self.daily[ym]-bpd), tmc_transportation_thousand_CAD=revenue)
        self.record('2024-06-30', launchflow_q2=471000, launchrev_q2=379848)
        self.compare('launch', 'month', launch)

    def context(self):
        # Issuer financial highlights (E004 p.4, E005 pp.4–5, E009 p.5) and CER snapshot E123.
        assert '20% heavy and 80% light' in self.page(3, 2)
        assert '300,000 barrels per day (b/d) to 890,000 b/d' in self.text(1)
        assert '555,000 348,000' in self.page(4, 4)
        assert '761,000 555,000' in self.page(5, 4)
        assert '806,000 746,000' in self.page(9, 5)
        assert 'The Permit is hereby revoked' in self.page(65, 5)
        assert 'June 9, 2021' in self.page(75, 55)
        assert 'March 11, 2010' in self.text(60)
        assert '529 kilometres' in self.text(60)
        self.record('2024-04-30', nameplate_old=300000)
        self.record('2024-05-01', nameplate_new=890000)
        self.record(2023, main2023=348000, puget2023=231000, west2023=41000)
        self.record(2024, main2024=555000, bc2024=80000, puget2024=234000, west2024=241000)
        self.record(2025, main2025=761000, bc2025=94000, puget2025=208000, west2025=459000, spot2025=32000)
        self.record('2025-09-30', main9m2025=746000, spot9m2025=21000)
        self.record('2026-09-30', main9m2026=806000, spot9m2026=94000)
        assert all(x in self.text(123) for x in ('707.5 Mb/d', '182.5 Mb/d', '55%', '82%', 'US$18.70', 'US$12.00'))
        self.record('2025-09-03', contractedcapacity=707500, spotcapacity=182500)
        self.record('2024-05', ramp=55)
        self.record('2025-06', published_utilization=82)
        self.record('2024-04', pricegap_before='18.70')
        self.record('2025-07', pricegap_after='12.00')
        self.record('2024-12-31', construction24='28.6', carrying24='5.1')
        self.record('2018-08-16', route18=72)
        self.record('2023-12-31', pending23=31, pendingcond23=10)
        self.results['nameplate_change'] = 890000 - 300000
        assert '72 per cent' in self.text(30)
        assert '31 leave to open applications and 10 conditions' in self.page(3, 4)
        assert 'August 31, 2018, KML completed' in self.text(166)
        assert 'June 09, 2021' in self.text(66) and 'has terminated the Keystone XL Pipeline' in self.text(66)
        assert 'October 30, 2026 - The Tribunal renders its Award' in self.text(158)
        assert 'US$6.25/bbl US$867 million' in self.page(138, 34)
        assert 'negative US$500 million' in self.page(138, 35)
        assert '380,000 b/d' in self.page(138, 48)
        assert '5310 person-months' in self.page(138, 89)
        self.record('2009-02-27', cdnscope=529)
        self.record('2010-03-11', early_volume=380000, early_toll='6.25', early_charges=867,
                    pgi_low=400, pgi_high=2000, muse=-500, early_work=5310, early_wages=58, early_property=8)
        t = self.text(61)
        assert all(term in t for term in ['830,000', '575,000', '115,000', 'US$1.3 billion', 'US$8.0 billion'])
        self.record('2020-03-31', capacity=830000, new=575000, shift=115000, ebitda='1.3', investment=8)
        self.results['original_toll_check'] = 380000 * D('6.25') * 365 / 1000000
        self.results['investment_cad'] = 8 * self.fx
        self.results['contracted'] = 575000 + 115000
        self.results['capacity_remainder'] = 830000 - self.results['contracted']
        self.results['announced_share'] = round_to(D(100) * self.results['contracted'] / 830000, 1)
        for key, rate in [('new', 575000), ('shift', 115000)]:
            self.results[key + '_annual_equivalent'] = rate * 365

    def cash(self):
        def extract(t, pattern):
            return [int(v.replace(',', '')) for v in re.search(pattern, t).groups()]
        t = self.page(67, 29)
        paid, repurchase = extract(t, r'Investment in KXL Expansion Project 10 \(([\d,]+)\).*?US Class A Interests 10 ([\d,]+)')
        tc = self.page(67, 45)
        assert 'January 8, 2021' in tc
        ca, us = extract(tc, r'Canadian Class A interests ([\d,]+) Contributions - US Class A interests ([\d,]+)')
        assert paid == ca + us
        t = self.page(72, 114)
        l23, l22, debt = extract(t, r'Liquidation proceeds received on KXL investment ([\d,]+) ([\d,]+).*?\(([\d,]+)\)')
        assert f'Expected credit loss allowance {debt:,}' in self.page(67, 49)
        assert 'June 16, 2021' in self.page(75, 23)
        pattern = r'Liquidation proceeds received on KXL investment 10 ([\d,]+) ([\d,]+)'
        l25, l24 = extract(self.page(74, 32), pattern)
        l26, check25 = extract(self.page(75, 38), pattern)
        assert l25 == check25
        assert '56,143' in self.page(75, 70) and '(57,440)' in self.page(75, 70)
        self.record('2021-03-31', invest=-paid, buyback=repurchase, cancontrib=ca, uscontrib=us, provision=debt)
        self.record('2022-03-31', guarantee=-debt)
        self.record('2026-03-31', liqcheck='119.3', carrying=1210, finance=56143, segloss=-57440)
        receipts = [l22, l23, l24, l25, l26]
        lines = ['invest', 'buyback', 'guarantee']
        for year, amount in enumerate(receipts, 2022):
            lines.append('liq' + str(year))
            self.record(f'{year}-03-31', **{lines[-1]: amount})
        running = 0
        cash = {}
        for key in lines:
            end, value = self.values[key]
            start = '2020-01-01' if end == '2021-03-31' else f'{int(end[:4])-1}-04-01'
            running += value
            cash[key,] = dict(start=start, end=end, signed_cash=value, running_selected_net=running, unit='thousand CAD')
        self.compare('cash_flows', 'key', cash)
        assert running == repurchase - paid - debt + sum(receipts)
        assert round_to(D(sum(receipts)) / 1000, 1) == self.values['liqcheck'][1]
        self.results['apmc_liquidations'] = sum(receipts)
        self.results['apmc_selected_net'] = running
        print('APMC nominal net, CAD thousands', running)

    def finish(self):
        # Key labels identify the output row. Numerical values and dates above are independent.
        labels = {r['key']: r for r in rows(self.tables / 'inputs.csv')}
        assert len(labels) == len(self.values) == len(rows(self.tables / 'inputs.csv'))
        measures = {}
        for key, (dt, value) in self.values.items():
            r = labels[key]
            assert dt == r['as_of']
            assert all(int(src[1:]) in self.files for src in r['sources'].split('|'))
            measures[r['project_id'], r['measure'], dt] = dict(value=value, currency=r['currency'], unit=r['unit'])
        assert len(measures) == len(self.values)
        self.compare('measures', 'project_id measure as_of', measures)
        self.compare('results', 'key', {(k,): dict(value=v) for k, v in self.results.items()})
        print(len(self.values), 'measures and', len(self.results), 'calculated results.')
        print(self.cells, 'cells across', len(self.checked), 'output files.')
        if self.issues:
            for issue in self.issues[:25]:
                print('Difference', issue)
            raise SystemExit(f'{len(self.issues)} differences. Review before use.')
        print('Recalculated quantities match the checked outputs.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tables', type=Path, required=True)
    parser.add_argument('--raw', type=Path, required=True)
    args = parser.parse_args()
    review = Review(args.tables, args.raw)
    review.sources()
    review.physical()
    review.market()
    review.price()
    review.timing()
    review.revenue()
    review.context()
    review.cash()
    review.finish()
