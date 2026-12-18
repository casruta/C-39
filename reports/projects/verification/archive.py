"""Audit local snapshots without replacing approved receipts.

python -B archive.py STUDY_ROOT BILL_FOLDER [--write]
Requires Python 3.12, PyMuPDF 1.26.6 and Tesseract 5 with English data
and Poppler pdftoppm.
STUDY_ROOT contains sources/local/{cases,raw} and sources/manifest.csv.
BILL_FOLDER holds c-39, frinfo, third-reading and troisieme-lecture.
A match confirms text presence after normalization, not the author's inference.
"""
import argparse
import csv
import hashlib
import html
import io
import json
import os
import re
import subprocess
import unicodedata
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / 'data'


def read(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def norm(text):
    return ''.join(c for c in unicodedata.normalize('NFKD', text.casefold()) if c.isalnum())


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def require(test, detail):
    if not test:
        raise ValueError(detail)


def plain(path):
    text = path.read_text(encoding='utf-8', errors='replace')
    if path.suffix == '.json':
        return norm(json.dumps(json.loads(text), ensure_ascii=False))
    return norm(html.unescape(re.sub('<[^>]*>', ' ', text)))


def scan(image):
    return norm(subprocess.check_output(
        ['tesseract', 'stdin', 'stdout'], input=image,
        env={**os.environ, 'OMP_THREAD_LIMIT': '1'}, stderr=subprocess.PIPE).decode())


def case_group(args):
    path, records = args
    output = []
    with pymupdf.open(path) if path.suffix == '.pdf' else io.BytesIO() as pdf:
        texts, ocr = {}, {}
        if path.suffix != '.pdf':
            text = scan(path.read_bytes()) if path.suffix == '.jpg' else plain(path)
        for row, excerpt in records:
            code, locator = row['source_id'], row['locator']
            needle = norm(excerpt)
            require(needle, code)
            status = 'NO MATCH'
            if path.suffix == '.pdf':
                # The source index compresses adjacent table cells and leaves
                # the units' base years in its locator. Confirm the full row.
                if code == 'D529':
                    table = 'Construction capital expenditures $22.9 billion (2010) $20.6 billion (2014)'
                    require(excerpt == 'Construction capital $22.9 billion $20.6 billion', code)
                    require(norm(table) in norm(pdf[76].get_text()), code)
                    output.append((code, row['sha256'], 'Table values matched',
                                   'PDF p. 77, table 2.3-1, construction capital expenditures in 2010 and 2014 dollars'))
                    continue
                pg = re.search(r'PDF pp?\.\s*(\d+)', locator)
                start = int(pg[1]) - 1 if pg else 0
                require(0 <= start < len(pdf), code)
                for i in dict.fromkeys([start, *range(len(pdf))]):
                    if i not in texts:
                        texts[i] = norm(pdf[i].get_text())
                    if needle in texts[i]:
                        status = 'Normalized excerpt matched'
                        locator = f'PDF p. {i+1}'
                        break
                else:
                    if needle in ''.join(texts[i] for i in range(len(pdf))):
                        status = 'Normalized excerpt matched across pages'
                    elif pg:
                        end = re.search(r'PDF pp\.\s*\d+[–-](\d+)', locator)
                        for i in range(start, int(end[1]) if end else start+1):
                            if i not in ocr:
                                # Smaller raster improves recognition in this French scan.
                                if code == 'D233':
                                    png = subprocess.check_output(['pdftoppm', '-f', '16', '-l', '16',
                                        '-singlefile', '-scale-to', '1080', '-png', str(path)])
                                else:
                                    png = pdf[i].get_pixmap(dpi=220).tobytes()
                                ocr[i] = scan(png)
                            if needle in ocr[i]:
                                status = 'OCR excerpt matched'
                                locator = f'PDF p. {i+1}'
                                break
            elif needle in text:
                status = 'OCR excerpt matched' if path.suffix == '.jpg' else 'Normalized excerpt matched'
            if status == 'NO MATCH':
                print('Investigate', code, locator, flush=True)
            output.append((code, row['sha256'], status, locator))
    return output


def cases(home):
    files = {p.stem: p for p in (home / 'local/cases').glob('*')}
    excerpts = {row['source_id']: row['excerpt'] for row in read(ROOT/'sources/passages.csv')}
    groups = defaultdict(list)
    seen = {}
    for row in read(DATA/'sources.csv'):
        code = row['source_id']
        path = files[code]
        key = path.stat().st_dev, path.stat().st_ino
        if key not in seen:
            seen[key] = digest(path)
        require(seen[key] == row['sha256'], code)
        groups[row['sha256']].append((row, excerpts[code]))
    with ProcessPoolExecutor(3) as workers:
        for group in workers.map(case_group, [(files[g[0][0]['source_id']], g) for g in groups.values()]):
            yield from group


def alberta(home):
    manifest = {r['url']:r for r in read(home/'manifest.csv')}
    locators = defaultdict(list)
    for r in read(DATA/'rulings.csv'):
        for field in ('request_locator', 'outcome_locator'):
            key, loc = r[field].split(' ', 1)
            locators[key].append(loc)
    costs = defaultdict(list)
    documents = {r['source_id']: r['url'] for r in read(DATA/'documents.csv')}
    for r in read(DATA/'costs.csv'):
        documents[r['order']] = r['source']
        costs[r['order']].append(r)
    require(len(documents) == 136, 'Alberta register')
    for code, url in documents.items():
        ref = manifest[url]
        path = home / 'local/raw' / ('auc' + code + '.pdf')
        sha = digest(path)
        require(sha == ref['sha256'] and path.name == ref['filename'], code)
        with pymupdf.open(path) as pdf:
            status, loc = 'PDF hash matched', 'Document ' + code
            if locators[code]:
                checked = []
                for value in locators[code]:
                    number, page = map(int, re.findall(r'\d+', value))
                    require(1 <= page <= len(pdf), value)
                    marker = r'(?m)^\s*'+str(number)+r'\.'
                    if re.search(marker, pdf[page-1].get_text()):
                        checked.append(value)
                    else:
                        # Three paragraphs begin one page before the passage used.
                        require(page > 1 and re.search(marker, pdf[page-2].get_text()), value)
                        checked.append(f'¶{number} (PDF pp. {page-1}–{page})')
                status, loc = 'Paragraph markers matched', ' and '.join(checked)
            if costs[code]:
                text = ''.join(page.get_text() for page in pdf)
                for award in costs[code]:
                    require(f"{float(award['signed_cad']):,.2f}" in text, code)
                status = 'Award amounts matched'
                loc = ' and '.join(r['locator'] for r in costs[code])
        yield code, sha, status, loc


def bills(folder):
    records = [
        ('HISTORY-EN', 'c-39', ['received royal assent on Wednesday, December 16, 2026']),
        ('HISTORY-FR', 'frinfo', ['a reçu la sanction royale le mercredi 16 décembre 2026']),
        ('TEXT-EN', 'third-reading', ['Less than 300 km of New Right of Way',
                                     '300 km or More of New Right of Way', '300 days', '180 days']),
        ('TEXT-FR', 'troisieme-lecture', ['Nouvelle emprise d’une longueur de moins de trois cents kilomètres',
                                        'trois cents kilomètres ou plus', 'trois cents jours', 'cent quatre-vingts jours'])]
    for code, name, phrases in records:
        path = folder / name
        text = plain(path)
        require(all(norm(p) in text for p in phrases), name)
        loc = 'Royal assent' if 'HISTORY' in code else 'Pipeline certificates, new right of way and time limits'
        yield 'C39-' + code, digest(path), 'Legislative phrases matched', loc


def supplemental(home):
    # Keep additional pinpoints separate from the original evidence index.
    files = {p.stem: p for p in (home / 'local/cases').glob('*')}
    count = 0
    for path in sorted((DATA / 'supporting').glob('*-locators.csv')):
        for r in read(path):
            file = files[r['source_id']]
            if file.suffix == '.pdf':
                page = int(re.search(r'PDF p\. (\d+)', r['locator'])[1])
                with pymupdf.open(file) as doc:
                    text = norm(doc[page - 1].get_text())
                if norm(r['excerpt']) not in text:
                    text = norm(subprocess.check_output(['pdftotext', '-f', str(page), '-l',
                                str(page), '-layout', str(file), '-']).decode())
            else:
                text = plain(file)
            require(norm(r['excerpt']) in text, r)
            count += 1
    print(count, 'additional pinpoints matched')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('study', type=Path)
    parser.add_argument('bill_folder', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    home = args.study / 'sources'
    supplemental(home)
    rows = [*alberta(home), *bills(args.bill_folder), *cases(home)]
    require(len({r[0] for r in rows}) == len(rows) == 943, 'Unexpected source coverage')
    print(Counter(r[2] for r in rows))
    require(not any(r[2] == 'NO MATCH' for r in rows), 'Missing excerpts')
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(['source_id','sha256','check','locator'])
    writer.writerows(sorted(rows))
    path = HERE / 'receipts.csv'
    result = stream.getvalue().encode('utf-8')
    if args.write:
        path.write_bytes(result)
    else:
        require(path.read_bytes() == result, 'Receipts have changed')


if __name__ == '__main__':
    main()
