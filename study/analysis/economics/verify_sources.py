"""Local original-source checks. Requires pinned raw files and PyMuPDF.

Financial table cross-checks use word positions from a second PDF engine.
These checks supplement human review of column headings, periods and currency.
"""
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import fitz
import extract_monthly
from calculate import BASE, Inputs, read, require


def main():
    identifiers = set()
    originals = set()
    for row in read(BASE / 'sources.csv'):
        key = row['source_id']
        require(key not in identifiers and re.fullmatch('E[0-9]{3}',key),f'Source ID {key}')
        identifiers.add(key)
        matches = list((BASE/'raw').glob(key+'.*'))
        require(len(matches) == 1, f'Original count {key}')
        digest = sha256(matches[0].read_bytes()).hexdigest()
        require(digest == row['sha256'], f'Original changed {key}')
        require(row['url'].startswith('https://') and 0 < len(row['excerpt'].split()) <= 24, key)
        originals.add(digest)
    citations = set(re.findall(r'\[(E[0-9]+)\]', (BASE/'notes.md').read_text()))
    require(citations <= identifiers, f'Unknown prose sources {citations-identifiers}')
    print(f'{len(identifiers)} slices, {len(originals)} original hashes, {len(citations)} distinct prose citations')
    with TemporaryDirectory() as td:
        extract_monthly.main(dest=Path(td))
        outputs = list(Path(td).glob('*.csv'))
        require(len(outputs)==5,'Expected five reconstructed CSVs')
        for output in outputs:
            require(output.read_bytes()==(BASE/output.name).read_bytes(),f'Changed {output.name}')
    a = Inputs(BASE)
    values = {key:D(row['value']) for key,row in a.keys.items()}
    checked = set()

    def line(source,page,y):
        with fitz.open(BASE/'raw'/(source+'.pdf')) as pdf:
            words = sorted(pdf[page-1].get_text('words'),key=lambda w:w[0])
            # y in PDF points measured from the top.
            found = ' '.join(w[4] for w in words if abs(w[1]-y)<2)
            return [D(t.replace('(','-').replace(')','').replace(',','').replace(' ',''))
                    for t in re.findall(r'\(\d[\d,]*\)|-\s*\d[\d,]*|\d[\d,]*',found)]

    def check(source,page,y,keys,start=None):
        keys = keys.split()
        cells = line(source,page,y)
        pos = len(cells)-len(keys) if start is None else start
        for k,cell in zip(keys,cells[pos:pos+len(keys)],strict=True):
            require(cell == values[k], f'Disagrees with printed table {source} {k}')
            checked.add(k)

    check('E004',4,527,'main2024 main2023')
    check('E008',4,541,'puget2024 puget2023')
    check('E008',4,555,'west2024 west2023')
    for s,y,name in [('E006',528,'bc'),('E006',542,'puget'),('E007',556,'west'),('E005',571,'main')]:
        check(s,4,y,name+'2025 '+name+'2024')
    check('E009',5,341,'main9m2026 main9m2025')
    for source,y,kind in [('E012',339,'firm'),('E013',351,'fee'),('E014',362,'adj'),
                          ('E014',374,'transport'),('E015',386,'lease'),('E015',397,'other'),('E015',410,'total')]:
        check(source,19,y,kind+'2025 '+kind+'2024')
    for source,y,kind in [('E092',384,'firm'),('E092',397,'fee'),('E091',409,'adj'),('E091',422,'transport')]:
        check(source,8,y,kind+'9m2026 '+kind+'9m2025')
    check('E134',6,341,'launchrev_apr launchrev_may launchrev_jun launchrev_q2')
    check('E135',6,369,'launchflow_apr launchflow_may launchflow_jun launchflow_q2')
    check('E067',29,420,'invest')
    check('E068',29,431,'buyback')
    check('E069',45,606,'cancontrib')
    check('E069',45,619,'uscontrib')
    check('E071',29,325,'provision')
    check('E072',114,505,'guarantee')
    check('E073',114,492,'liq2023 liq2022')
    check('E074',32,468,'liq2025 liq2024')
    check('E075',38,452,'liq2026 liq2025')
    check('E077',55,346,'carrying',0)
    check('E079',23,155,'finance',0)
    check('E089',23,187,'segloss',0)
    check('E137',8,146,'pbo22_ref')
    check('E048',8,178,'pbo22_late pbo22_diff')
    grid = read(BASE / 'pbo_inputs.csv')
    for source,y,year in [('E045',391,'2022'),('E046',525,'2023')]:
        expected = [D(row['system_npv']) for row in grid if row['service_date'][:4]==year]
        require(line(source,16,y)==expected,f'Printed sensitivity mismatch {source}')
    print(f'{len(checked)} observations and {len(grid)} timing inputs checked against independent PDF extraction')


if __name__ == '__main__':
    main()
