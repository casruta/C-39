"""Rebuild Canadian project economics tables with Python's standard library.

Run with python calculate.py or specify --input and --output directories.
A merged measures.csv and sources.csv can be supplied with --measures and --sources.
All calculations use unrounded Decimal inputs. Rounding only affects displays.
"""
import argparse
from calendar import monthrange
import csv
from datetime import date
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

BASE = Path(__file__).resolve().parent
BBL = 'bbl/day'
MCAD = 'million CAD'
KCAD = 'thousand CAD'
MATCH = ('project_id', 'measure', 'as_of', 'unit', 'currency', 'sources')
TM = 'Trans Mountain'
OLD = 'Trans Mountain archive'
KS = 'Existing Keystone'
POINTS = ['Burnaby', 'Sumas', 'Westridge']
# Last complete pre-service and first complete post-service years are 2023 and 2025.
WINDOWS = [
    (TM, '2023', '2023-01', '2023-12'), (TM, '2024', '2024-01', '2024-12'),
    (TM, '2025', '2025-01', '2025-12'), (TM, '9m2025', '2025-01', '2025-09'),
    (TM, '9m2026', '2026-01', '2026-09'), (TM, 'before2024', '2024-01', '2024-04'),
    (TM, 'after2024', '2024-05', '2024-12'), (TM, 'pre12', '2023-05', '2024-04'),
    (TM, 'post12', '2024-05', '2025-04'), (OLD, 'archive2023', '2023-01', '2023-12'),
    (KS, 'keystone2025', '2025-01', '2025-12')]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def num(x):
    n = D(x)
    require(n.is_finite(), f'Non-finite input {x}')
    return n


def display(x, places='0.001'):
    return format(D(x).quantize(D(places), rounding=ROUND_HALF_UP), 'f')


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write(path, header, rows):
    with path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(header.split(','))
        writer.writerows(rows)


def join(*entries):
    return '|'.join(sorted({s for ids in entries for s in ids.split('|') if s}))


def identity(row):
    return tuple(row[q] for q in MATCH)


class Inputs:
    """Link model keys to observations by fields instead of row position."""
    def __init__(self, directory, measures=None, sources=None):
        self.directory = directory
        self.sources = {r['source_id'] for r in read(sources or directory / 'sources.csv')}
        self.keys = {}
        index = {}
        for row in read(directory / 'inputs.csv'):
            k = identity(row)
            require(k not in index and row['key'] not in index.values(), f'Duplicate input {k}')
            index[k] = row['key']
        for row in read(measures or directory / 'measures.csv'):
            k = identity(row)
            if k in index:
                name = index[k]
                require(name not in self.keys, f'Duplicate observation {name}')
                self.validate(row['sources'])
                num(row['value'])
                self.keys[name] = row
        require(set(index.values()) == set(self.keys), 'Missing measure or unit, date or scope changed')

    def validate(self, sources):
        require(set(sources.split('|')) <= self.sources, f'Unresolved source {sources}')

    def value(self, name, unit):
        row = self.keys[name]
        require(row['unit'] == unit, f'Unit mismatch for {name}')
        return num(row['value'])

    def refs(self, fields):
        return join(*(self.keys[x]['sources'] for x in fields))


def months(first, last):
    year, month = map(int, first.split('-'))
    while f'{year}-{month:02d}' <= last:
        yield f'{year}-{month:02d}', monthrange(year, month)[1]
        year, month = (year+1, 1) if month == 12 else (year, month+1)


def physical(a, conversion):
    q, crude = {}, {}
    feeds = {TM: 'E100', OLD: 'E104', KS: 'E105'}
    for row in read(a.directory / 'monthly_inputs.csv'):
        series, month, point = (row[k] for k in ['series', 'month', 'point'])
        key = series, month, point
        require(key not in q and feeds[series] == row['source_id'], f'Invalid monthly row {key}')
        products = 3 if point == 'Burnaby' or (series == TM and
                       (point == 'Westridge' or month < '2024-10')) else 2
        require(int(row['reported_products']) == products, f'Missing product {key}')
        qty = num(row['throughput_thousand_m3_day'])
        require(qty >= 0, f'Negative throughput {key}')
        crude[key] = num(row['crude_thousand_m3_day']) * 1000
        require(0 <= crude[key] <= qty * 1000, f'Crude volume inconsistent {key}')
        q[key] = qty * 1000 * conversion
    rows, daily, used = [], {}, set()
    for s, label, start, end in WINDOWS:
        points = POINTS if s != KS else ['Haskett']
        span = dict(months(start, end))
        days = sum(span.values())
        subs = {}
        for p in points:
            pairs = [(s, month, p) for month in span]
            require(set(pairs) <= set(q), f'Missing month for {label} {p}')
            used.update(pairs)
            subs[p] = sum(q[k] * span[k[1]] for k in pairs)
        if s != KS:
            subs['All delivery points'] = sum(subs.values())
        for p, barrels in subs.items():
            refs = join(feeds[s], 'E101|E102|E103')
            a.validate(refs)
            rate = barrels / days
            daily[label, p] = rate
            if s == TM and p == 'All delivery points' and 'main'+label in a.keys:
                firm_report = a.value('main'+label, BBL)
                require(display(rate, '1E3') == display(firm_report, '1'), f'Mainline check {label}')
                refs = join(refs, a.refs(['main'+label]))
            rows.append([s, label, p, start, end, days, display(barrels, '1'),
                         display(rate, '0.01'), refs])
    require(used == set(q), 'Unexpected month or point')
    return rows, daily, q, crude


def market(a, crude):
    """Compare separately reported contexts. The geographic groups overlap transport modes."""
    aggregate = {}
    for r in read(a.directory / 'national_inputs.csv'):
        series = r['series']
        code, basis = {'Oil Type': ('E111','daily average'), 'PADD': ('E110','daily average'),
                       'Rail': ('E114','monthly total')}[series]
        require((r['source_id'], r['period_basis']) == (code, basis), 'Mismatch in export series')
        key = series, r['period'], r['category']
        require(key not in aggregate, f'Duplicate export observation {key}')
        aggregate[key] = (num(r['m3']), num(r['bbl']))
    require(len(aggregate) == 69, 'Coverage error in annual or rail data')
    out = []
    for year in ['2023','2024','2025']:
        for series, parts, tol in [
                ('Oil Type', ['Light','Medium','Heavy'], '0.000002'),
                ('PADD', ['PADD I','PADD II','PADD III','PADD IV','PADD V','Other'], '0.3')]:
            for i in [0,1]:
                parts_sum = sum(aggregate[series, year, name][i] for name in parts)
                reported = aggregate[series, year, 'Total'][i]
                require(abs(parts_sum - reported) <= D(tol), f'Parts mismatch {year} {series}')
                require(abs(reported - aggregate['Oil Type',year,'Total'][i]) <= D('0.051'),
                        f'National total mismatch {year} {series}')
        days = dict(months(year+'-01', year+'-12'))
        denom = sum(days.values())
        def row(name, unit, value, refs):
            a.validate(refs)
            out.append((year, name, unit, value, refs))
        # Keep national series in the publisher's own units, without re-conversion.
        for i, unit in enumerate(['m³/day', BBL]):
            row('Canadian crude exports, all modes',unit,aggregate['Oil Type',year,'Total'][i],
                'E110|E111|E112|E113')
            row('Canadian crude exports, rail', unit,
                D(sum(aggregate['Rail',month,'Total'][i] for month in days))/denom,'E114|E115')
        for p in ['PADD II','PADD III','PADD V','Other']:
            row('Canadian crude exports, '+p,BBL,aggregate['PADD',year,p][1],'E110|E112|E113|E128')
        # Keep the throughput industry convention separate from the customs/export series.
        # Only heavy and light are included here, even if the point also carries refined products.
        export_points = sum(crude[TM,m,p] * d for m,d in days.items() for p in ['Sumas','Westridge'])
        row('Sumas and Westridge crude deliveries labelled export','m³/day',
            export_points / denom, 'E100|E101|E102|E116|E123|E133')
    baseline = {(name, unit):x for year,name,unit,x,refs in out if year=='2023'}
    market_rows = [[year,name,unit,display(x,'0.01'),display(x-baseline[name,unit],'0.01'),refs]
                   for year,name,unit,x,refs in out]
    return market_rows


def utilization(a, monthly, conversion):
    capacity = {}
    for r in read(a.directory / 'capacity_inputs.csv'):
        k = r['month']
        require(k not in capacity and r['source_id'] == 'E130', f'Capacity duplicate {k}')
        capacity[k] = num(r['available_thousand_m3_day'])*1000*conversion
        require(capacity[k] > 0, f'Bad capacity {k}')
    require(set(capacity) == set(dict(months('2023-01','2026-09'))), 'Incomplete available capacities')
    out = []
    refs = 'E100|E101|E103|E123|E129|E130|E131'
    a.validate(refs)
    for label,start,end in [('ramp','2024-05','2024-05'),('regulator','2024-06','2025-06')] + [
            (label,start,end) for s,label,start,end in WINDOWS if s==TM]:
        span = dict(months(start, end))
        days = sum(span.values())
        actual = {m:sum(monthly[TM,m,p] for p in POINTS) for m in span}
        delivered = sum(actual[m]*d for m,d in span.items())
        available = sum(capacity[m]*d for m,d in span.items())
        ratios = {m:actual[m]*100/capacity[m] for m in span}
        weighted = delivered*100/available
        mean = sum(ratios.values())/len(ratios)
        more = ''
        if label in ('ramp','regulator'):
            source_key = 'ramp' if label=='ramp' else 'published_utilization'
            more = a.refs([source_key])
            expected = a.value(source_key,'percent')
            require(display(mean, '1') == display(weighted, '1') == display(expected, '1'), 'Regulatory utilization mismatch')
        out.append([label,start,end,days,display(delivered/days,'1'),display(available/days,'1'),
                    display(weighted,'0.01'),display(mean,'0.01'),display(min(ratios.values()),'0.01'),
                    display(max(ratios.values()),'0.01'),join(refs,more)])
    return out


def common_prices(a):
    index = {}
    for r in read(a.directory / 'price_inputs.csv'):
        vector = r['vector']
        required = {'v62471023':('2017=100','E118'), 'v41693271':('2002=100','E119'),
                    'FXUSDCAD':('CAD/USD','E117')}[vector]
        k = vector, r['date']
        require(k not in index and (r['unit'],r['source_id'])==required, 'Index basis change')
        index[k] = num(r['value'])
        require(index[k] > 0, 'Invalid price index')
    require(len(index) == 7, 'Unexpected index series')
    rows = []
    for y in ['2023','2024','2025']:
        v = a.value('reg'+y,MCAD)
        gdp = v*index['v62471023','2025']/index['v62471023',y]
        cpi = v*index['v41693271','2025']/index['v41693271',y]
        refs = join(a.refs(['reg'+y]),'E118|E119')
        a.validate(refs)
        if y == '2023':
            base_gdp,base_cpi = gdp,cpi
        rows.append([y,display(v,'0.1'),display(gdp,'0.1'),display(cpi,'0.1'),
                     display(gdp-base_gdp,'0.1'),display(cpi-base_cpi,'0.1'),MCAD,refs])
    fx_date = a.keys['investment']['as_of']
    return rows,index['FXUSDCAD',fx_date]


def timing(a):
    grid = {}
    for row in read(a.directory / 'pbo_inputs.csv'):
        a.validate(row['sources'])
        require((row['unit'], row['model_date'], row['utilization'], row['construction_billion_CAD'])
                == (MCAD, '2020-12-08', 'reference', '12.6'), 'Mismatched PBO scenario')
        key = row['after_20_years'], row['long_term_rate_percent'], row['service_date']
        require(key not in grid, f'Repeated PBO scenario {key}')
        grid[key] = num(row['system_npv']), row['sources']
    first, last = '2022-12-31', '2023-12-31'
    require(len(grid) == 12, 'Incomplete PBO grid')
    rows = []
    for service in ['contract', 'cost of service']:
        for rate in ['8.0', '8.5', '9.0']:
            early, e = grid[service, rate, first]
            late, l = grid[service, rate, last]
            rows.append(['2020-12-08', '12.6', 'reference', service, rate, first, last,
                         early, late, late - early, MCAD, join(e, l)])
    return rows


def cash(a):
    # Only signed investing lines are summed. APMC is the investor, not the entire state.
    flows = ['invest', 'buyback', 'guarantee'] + [f'liq{y}' for y in range(2022, 2027)]
    amounts = {f: a.value(f, KCAD) for f in flows}
    require(all((v < 0 if f in ['invest', 'guarantee'] else v > 0) for f, v in amounts.items()),
            'Unexpected investing flow sign')
    require(a.value('cancontrib', KCAD) + a.value('uscontrib', KCAD) == -amounts['invest'],
            'Capital contributions mismatch')
    require(a.value('provision', KCAD) == -amounts['guarantee'], 'Guarantee amount mismatch')
    liquidation = sum(amounts[f] for f in flows[3:])
    require(display(liquidation/1000, '0.1') == display(a.value('liqcheck', MCAD), '0.1'),
            'Liquidations disagree with APMC cumulative receipt')
    running = D(0)
    rows = []
    for f in flows:
        row = a.keys[f]
        end = row['as_of']
        expected_year = {'invest':'2021','buyback':'2021','guarantee':'2022'}.get(f, f[-4:])
        require(end == expected_year+'-03-31', f'Fiscal period mismatch for {f}')
        start = '2020-01-01' if end[:4] == '2021' else f'{int(end[:4])-1}-04-01'
        running += amounts[f]
        rows.append([f, start, end, row['measure'], amounts[f], running, KCAD, row['sources']])
    return rows, running, liquidation, flows


def build(a):
    parameters = read(a.directory / 'parameters.csv')
    require(len(parameters) == 1 and parameters[0]['unit'] == 'bbl/m³'
            and parameters[0]['source_id'] == 'E103', 'Conversion parameters')
    conversion = num(parameters[0]['value'])
    require(conversion == D('6.2898'), 'Incompatible volume conversion')
    physical_rows, daily, monthly, crude = physical(a, conversion)
    market_rows = market(a, crude)
    use_rows = utilization(a, monthly, conversion)
    price_rows, exchange = common_prices(a)
    require(a.value('contractedcapacity',BBL) + a.value('spotcapacity',BBL) == a.value('nameplate_new',BBL),
            'Capacity allocation does not reconcile')
    timing_rows = timing(a)
    cash_rows, running, liquidation, flows = cash(a)
    results = []

    def add(project, key, window, result, unit, formula, desc, refs, places='1'):
        a.validate(refs)
        require(key not in {r[1] for r in results}, f'Duplicate result {key}')
        results.append([project, key, window, display(result, places), unit, formula, desc, refs])

    def tm(*args):
        add('TMX', *args)

    def kxl(*args):
        add('KXL', *args)

    tm('nameplate_change', '2024-05-01', a.value('nameplate_new', BBL) - a.value('nameplate_old', BBL),
       BBL, 'nameplate_new - nameplate_old', 'Nominal capacity change at launch. Daily mix matters.',
       a.refs(['nameplate_old', 'nameplate_new']))
    for earlier, later, window in [('2023', '2025', 'Calendar 2025 less 2023'),
                                   ('pre12', 'post12', '12 months from May 2024 less prior 12 months'),
                                   ('9m2025','9m2026','January to September 2026 less 2025'),
                                   ('archive2023', '2025', 'Calendar 2025 less archived 2023')]:
        points = POINTS + ['All delivery points'] if earlier == '2023' else ['All delivery points']
        for p in points:
            delta = daily[later, p] - daily[earlier, p]
            refs = join('E100|E101|E102|E103', 'E104' if earlier == 'archive2023' else '')
            key = 'flow_' + later + '_vs_' + earlier + '_' + p.split()[0].lower()
            tm(key, window, delta, BBL, f'{p} daily rate {later} - {earlier}',
               'Observed change in mean flow. All products. No causal adjustment.', refs, '0.01')
            if earlier == '2023' and p == 'All delivery points':
                tm('barrels_change', window, delta * 365, 'bbl',
                   'flow_2025_vs_2023_all × 365 using unrounded means',
                   'Both calendar years have 365 days. No production inference.', refs)
    tm('archive_gap', '2023', daily['2023','All delivery points'] - daily['archive2023','All delivery points'],
       BBL, '2023 all delivery points - archive2023 all delivery points',
       'Publication sensitivity. The two vintages are never spliced.', 'E100|E101|E102|E103|E104', '0.01')

    dates = {}
    for r in read(a.directory / 'date_inputs.csv'):
        name = r['milestone']
        require(name not in dates, f'Duplicate milestone {name}')
        dates[name] = date.fromisoformat(r['date']), r['source_id']
        a.validate(r['source_id'])
    ordered = ['court','direction','certificate','restart','weld','clearance','service']
    require(set(dates) == set(ordered) and
            all(dates[x][0] < dates[y][0] for x,y in zip(ordered, ordered[1:])), 'Milestone order')
    for u, v in [('court','certificate'), ('court','restart'), ('clearance','service')]:
        (start, e), (end, l) = dates[u], dates[v]
        tm(u+'_to_'+v, f'{start} to {end}', (end-start).days, 'days', v+' date - '+u+' date',
           'Elapsed calendar time only. Intervals overlap and cannot be summed.', join(e,l))

    launch_rows = []
    for code, month in [('apr','2024-04'), ('may','2024-05'), ('jun','2024-06')]:
        company = a.value('launchflow_'+code, BBL)
        regulator = sum(monthly[TM,month,p] for p in POINTS)
        revenue = a.value('launchrev_'+code, KCAD)
        refs = join(a.refs(['launchflow_'+code,'launchrev_'+code]),'E100|E101|E103|E123')
        launch_rows.append([month,dict(months(month,month))[month],company,display(regulator,'0.01'),
                            display(regulator-company,'0.01'),revenue,refs])
    require(sum(r[5] for r in launch_rows)==a.value('launchrev_q2',KCAD),'Launch revenue total')
    q_days = sum(r[1] for r in launch_rows)
    quarter = sum(r[2]*r[1] for r in launch_rows)/q_days
    require(q_days==91 and display(quarter,'1E3') == display(a.value('launchflow_q2',BBL),'1'),
            'Launch volumes do not reconcile')
    tm('pbo22_levels', 'Published 2022-06-22', a.value('pbo22_late',MCAD)-a.value('pbo22_ref',MCAD),
       MCAD, 'pbo22_late - pbo22_ref', 'Reported change is -1200. The two displayed levels imply a different change.',
       a.refs(['pbo22_late','pbo22_ref','pbo22_diff']))
    for year in ['2024', '2025', '9m2025', '9m2026']:
        amounts = {k:a.value(k+year, MCAD) for k in ['firm','fee','adj','transport']}
        require(sum(amounts[k] for k in ['firm','fee','adj']) == amounts['transport'],
                f'Transportation identity {year}')
        if year[:2] != '9m':
            require(amounts['transport'] + a.value('lease'+year, MCAD) + a.value('other'+year, MCAD)
                    == a.value('total'+year, MCAD), f'Consolidation {year}')
    for old, new, period in [('2024','2025','Calendar 2025 less 2024'),
                             ('9m2025','9m2026','January to September 2026 less 2025')]:
        for field in ['firm', 'fee', 'adj', 'transport']:
            l, e = field + new, field + old
            tm(l+'_change', period, a.value(l, MCAD)-a.value(e, MCAD), MCAD, l+' - '+e,
               'Reported nominal change on the same accounting basis. Includes both pipeline systems for fee and total.',
               a.refs([e,l]))
    # Only the fixed and signed regulatory lines are identified as entirely TMPL.
    for bound, fields in [('min',['firm2025','adj2025']),
                          ('max',['firm2025','adj2025','fee2025'])]:
        tm('canadian_service_'+bound, '2025', sum(a.value(k, MCAD) for k in fields), MCAD,
           ' + '.join(fields), 'Combined Canadian lines only, conditional on non-negative fee revenue for each country. No expansion attribution.',
           join(a.refs(fields), 'E010|E013|E016|E017|E096|E097'))

    for year, suffix in [('2025','25'), ('2026','')]:
        for term in ['firm','spot']:
            keys = [term+'rate'+f+suffix for f in ['fixed','variable','total']]
            fixed, variable, printed = (a.value(k, 'CAD/m³') for k in keys)
            residual = printed - fixed - variable
            require(abs(residual) <= D('0.0001'), f'Tariff component mismatch {year} {term}')
            tm(term+year+'_published_residual', year+'-05-01', residual, 'CAD/m³',
               f'{keys[2]} - {keys[0]} - {keys[1]}', 'Preserve the printed total to its published precision.',
               a.refs(keys), '0.0001')
            tm(term+year+'_rate', year+'-05-01', printed/conversion, 'CAD/bbl',
               keys[2]+' / unit_conversion', 'Edmonton to Westridge tank-metered heavy service, excluding extra charges. No extrapolation.',
               join(a.refs(keys), 'E103'), '0.0001')

    # Original 2009 record only. Its toll cannot be carried to the later 2020 proposal.
    origin = a.value('early_volume',BBL) * a.value('early_toll','USD/bbl') * 365 / 1000000
    require(display(origin,'1')==display(a.value('early_charges','million USD'),'1'), 'Original PGI tariff model')
    kxl('original_toll_check','Hypothetical 2013 at original filing terms',origin,'million USD',
        'early_volume × early_toll × 365 / 1000000','Reproduction of PGI 2013 conditional toll expense. No 2020 or Canada-only interpretation.',
        join(a.refs(['early_volume','early_toll','early_charges']),'E154|E155'),'0.001')
    kxl('investment_cad','2020-03-31',a.value('investment','billion USD')*exchange,'billion CAD',
        'investment × FXUSDCAD on announcement day','Nominal currency translation of North American scope. No domestic allocation.',
        join(a.refs(['investment']),'E117'),'0.0001')
    kxl('contracted', '2020-03-31', a.value('new', BBL)+a.value('shift', BBL), BBL, 'new + shift',
        'Cross-border service, proposed. Includes existing commitments to be shifted.', a.refs(['new','shift']))
    gross = a.value('new', BBL) + a.value('shift', BBL)
    require(0 < gross <= a.value('capacity', BBL), 'Gross contract scale')
    kxl('capacity_remainder', '2020-03-31', a.value('capacity', BBL)-gross, BBL, 'capacity - new - shift',
        'Proposed technical capacity less announced contract volumes. No assumed use.', a.refs(['capacity','new','shift']))
    kxl('announced_share', '2020-03-31', 100*gross/a.value('capacity', BBL), 'percent',
        '100 × (new + shift) / capacity', 'Share of proposed capacity, conditional on service.',
        a.refs(['capacity','new','shift']), '0.1')
    for key in ['new','shift']:
        kxl(key+'_annual_equivalent', '365-day illustration at 2020 terms', 365*a.value(key,BBL), 'bbl',
            key+' × 365', 'Scale of contracted service only. No forecast of realized throughput.', a.refs([key]))
    kxl('apmc_liquidations','Through 2026-03-31',liquidation,KCAD,' + '.join(flows[3:]),
        'Cumulative nominal receipts. Original contract buyback excluded.',a.refs(flows[3:]+['liqcheck']))
    kxl('apmc_selected_net','2020-01-01 to 2026-03-31',running,KCAD,' + '.join(flows),
        'Signed APMC investing cash. Excludes financing, non-cash allowances and any settlements outside the period.',
        join(a.refs(flows),'E070|E078|E088|E090|E158'))
    return {
        'results.csv': ('project_id,key,period,value,unit,formula,interpretation,sources',results),
        'launch.csv': ('month,days,tmc_bbl_day,cer_bbl_day,cer_less_tmc_bbl_day,tmc_transportation_thousand_CAD,sources',launch_rows),
        'market.csv': ('year,series,unit,annual_daily_mean,change_from_2023,sources',market_rows),
        'use.csv': ('window,first_month,last_month,days,mean_bbl_day,mean_available_bbl_day,aggregate_use_percent,mean_monthly_percent,min_monthly_percent,max_monthly_percent,sources',use_rows),
        'prices.csv': ('year,reported_regulatory_revenue,at_2025_gdp_prices,at_2025_cpi,change_since_2023_at_2025_gdp_prices,change_since_2023_at_2025_cpi,unit,sources',price_rows),
        'physical.csv': ('series,window,point,first_month,last_month,days,barrels,barrels_per_day,sources',physical_rows),
        'timing.csv': ('model_date,construction_billion_CAD,utilization,after_20_years,long_term_rate_percent,early_service,late_service,early_npv,late_npv,late_less_early,unit,sources',timing_rows),
        'cash_flows.csv': ('key,start,end,component,signed_cash,running_selected_net,unit,sources',cash_rows),
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--input',type=Path,default=BASE)
    cli.add_argument('--output',type=Path,default=BASE)
    cli.add_argument('--measures',type=Path)
    cli.add_argument('--sources',type=Path)
    args = cli.parse_args()
    tables = build(Inputs(args.input, args.measures, args.sources))
    args.output.mkdir(exist_ok=True,parents=True)
    for name,(header,rows) in tables.items():
        write(args.output / name, header, rows)
        print(f'{name}  {len(rows)} rows')


if __name__ == '__main__':
    main()
