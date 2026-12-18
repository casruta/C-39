"""Run with python -m unittest -v test_calculate from this directory."""
from decimal import Decimal as D
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from unittest import TestCase

from calculate import BASE, Inputs, build, read, write


class Reproduce(TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        for name in ['sources','measures','inputs','parameters','date_inputs','pbo_inputs',
                     'monthly_inputs','price_inputs','capacity_inputs','national_inputs']:
            copyfile(BASE / (name+'.csv'), self.folder / (name+'.csv'))

    def tables(self):
        return build(Inputs(self.folder))

    def edit(self, filename, callback):
        path = self.folder / filename
        rows = read(path)
        fields = list(rows[0])
        callback(rows)
        write(path, ','.join(fields), [[r[k] for k in fields] for r in rows])

    def test_rebuild_exact(self):
        for name,(header,rows) in self.tables().items():
            with self.subTest(name=name):
                dest = self.folder / name
                write(dest, header, rows)
                self.assertEqual(dest.read_bytes(), (BASE / name).read_bytes())

    def test_calendar_and_scope(self):
        tables = self.tables()
        days = {row[1]:row[5] for row in tables['physical.csv'][1]}
        self.assertEqual([days[k] for k in ['2023','2024','2025','9m2026','pre12','post12']], [365,366,365,273,366,365])
        self.assertEqual(days['before2024'] + days['after2024'], 366)
        results = {r[1]:D(r[3]) for r in tables['results.csv'][1]}
        self.assertEqual(results['nameplate_change'],590000)
        self.assertEqual(results['flow_2025_vs_2023_all'],D('413354.62'))
        self.assertEqual(results['barrels_change'],150874435)
        self.assertEqual(results['flow_post12_vs_pre12_all'],D('352083.43'))
        self.assertEqual(results['flow_2025_vs_archive2023_all'],D('415236.54'))
        self.assertEqual(results['court_to_certificate'],295)
        self.assertEqual(results['court_to_restart'],357)
        self.assertEqual(results['canadian_service_min'],2620)
        self.assertEqual(results['canadian_service_max'],2938)
        self.assertEqual(results['spot2026_published_residual'],D('0.0001'))
        self.assertEqual(results['original_toll_check'],D('866.875'))
        self.assertEqual(results['contracted'],690000)
        self.assertEqual(results['apmc_liquidations'],119329)
        self.assertEqual(results['apmc_selected_net'],-1320016)
        self.assertEqual(results['pbo22_levels'],-1100)
        self.assertEqual([r[9] for r in tables['timing.csv'][1]],[-1100,-1000,-1000,-700,-700,-700])
        self.assertEqual([r[6] for r in tables['use.csv'][1]][:2],['55.11','81.70'])
        self.assertEqual([r[5] for r in tables['launch.csv'][1]],[33915,135216,210717])

    def test_annual_export_and_rail(self):
        market = self.tables()['market.csv'][1]
        means = {(r[1],r[2]):D(r[4]) for r in market if r[0]=='2025'}
        self.assertEqual(means['Canadian crude exports, all modes','bbl/day'],D('398083.89'))
        self.assertEqual(means['Canadian crude exports, rail','bbl/day'],D('-21042.65'))
        self.assertEqual(means['Sumas and Westridge crude deliveries labelled export','m³/day'],D('62883.17'))

    def test_missing_month(self):
        self.edit('monthly_inputs.csv',lambda rows: rows.pop(0))
        with self.assertRaisesRegex(ValueError,'Missing month'):
            self.tables()

    def test_duplicate_month(self):
        self.edit('monthly_inputs.csv',lambda rows: rows.append(rows[0]))
        with self.assertRaisesRegex(ValueError,'Invalid monthly'):
            self.tables()

    def test_mixed_magnitude(self):
        self.edit('measures.csv',lambda rows: next(r for r in rows if r['measure']=='APMC guarantee payment').update(unit='million CAD'))
        with self.assertRaisesRegex(ValueError,'unit'):
            self.tables()

    def test_sign_and_duplicate_provision(self):
        def change(rows):
            r = next(r for r in rows if r['measure']=='APMC guarantee payment')
            r['value'] = '1035002'
        self.edit('measures.csv', change)
        with self.assertRaisesRegex(ValueError,'flow sign'):
            self.tables()

    def test_non_cash_amount_not_summed(self):
        rows = self.tables()['cash_flows.csv'][1]
        self.assertNotIn('provision',[r[0] for r in rows])
        self.assertNotIn('finance',[r[0] for r in rows])
        self.assertEqual(sum(r[4] for r in rows),rows[-1][5])

    def test_scenarios_must_match(self):
        self.edit('pbo_inputs.csv', lambda rows: rows[9].update(construction_billion_CAD='13.9'))
        with self.assertRaisesRegex(ValueError,'PBO scenario'):
            self.tables()

    def test_tariff_change(self):
        def change(rows):
            r = next(r for r in rows if r['measure']=='Uncommitted total tariff' and r['as_of']=='2026-05-01')
            r['value']='88.50'
        self.edit('measures.csv',change)
        with self.assertRaisesRegex(ValueError,'Tariff component'):
            self.tables()

    def test_total_mixed_with_components(self):
        self.edit('national_inputs.csv',lambda rows: rows.append(rows[0]))
        with self.assertRaisesRegex(ValueError,'Duplicate export'):
            self.tables()

    def test_fiscal_period_not_calendar(self):
        ledger = self.tables()['cash_flows.csv'][1]
        self.assertEqual(ledger[0][1:3],['2020-01-01','2021-03-31'])
        self.assertEqual(ledger[2][1:3],['2021-04-01','2022-03-31'])

    def test_reconciliation(self):
        self.edit('measures.csv',lambda rows: next(r for r in rows if r['measure']=='Transportation regulatory adjustment' and r['as_of']=='2025').update(value='-36'))
        with self.assertRaisesRegex(ValueError,'Transportation identity'):
            self.tables()

    def test_general_deflator_units(self):
        self.edit('price_inputs.csv',lambda rows: rows[0].update(unit='2002=100'))
        with self.assertRaisesRegex(ValueError,'Index basis'):
            self.tables()
