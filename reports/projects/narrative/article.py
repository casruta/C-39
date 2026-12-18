"""Render linked editions from aligned prose. Never update review decisions here."""
import csv
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BLOG = ROOT.parents[1]
sys.path[:0] = [str(BLOG/'docs/analysis/tools'), str(ROOT/'sources')]
from build import legislation
from check_citations import render, verify_citations
from check_coherence import scan, verify_reading
from check_structure import validate_narrative


def index(name, key='source_id'):
    with (ROOT/name).open(encoding='utf8', newline='') as f:
        rows = list(csv.DictReader(f))
    result = {r[key]:r for r in rows}
    if len(result) != len(rows):
        raise ValueError('Duplicate ID in ' + name)
    return result


def records(language):
    sources = index('data/sources.csv')
    receipts = index('verification/receipts.csv')
    excerpts = index('sources/passages.csv')
    extras = index('narrative/extra.csv','id')
    bills = {r['parts'][0][0]: r for r in legislation()}
    labels = index('narrative/labels.csv','id')
    if not extras.keys() <= labels.keys():
        raise ValueError('Unreferenced additional locator')
    for key, item in labels.items():
        title = item[language]
        if key in sources:
            r = sources[key]
            if receipts[key]['sha256'] != r['sha256']:
                raise ValueError('Mismatched edition ' + key)
            r['excerpt'] = excerpts[key]['excerpt']
            if key in extras:
                r.update(extras[key])
            if item['printed']:
                r['locator'] += ', printed p. ' + item['printed']
            year = r['release'][:4]
            if year not in title:
                title += ', ' + year
        else:
            code = key + '-' + language.upper()
            doc = bills[code]
            r = dict(doc, locator=doc['parts'][0][1], excerpt=doc['intro'],
                     sha256=receipts[code]['sha256'])
        yield key, dict(r, label=title, pin=item['pin'])


def editions(write=False, *, prompts=False):
    templates = {l:(HERE/(l+'.md')).read_text() for l in ('en','fr')}
    registers = {l:dict(records(l)) for l in templates}
    drafts = {l:render(text, registers[l]) for l,text in templates.items()}
    verify_citations(templates, registers, drafts)
    for lang, draft in drafts.items():
        validate_narrative(draft, lang)
        if re.search(r'https?://', templates[lang]):
            raise ValueError('Cite external records using the checked register')
    pairs = zip(drafts['en'].splitlines(),drafts['fr'].splitlines(),strict=True)
    mapping = {}
    for en,fr in pairs:
        if bool(en) != bool(fr) or (en in mapping and mapping[en] != fr):
            raise ValueError('Misaligned translation ' + en)
        if en:
            mapping[en] = fr
    files = {ROOT/'README.md': drafts['en'],
             BLOG/'translations/projects.fr.json':json.dumps(mapping,ensure_ascii=False,indent=2)+'\n'}
    for path, content in files.items():
        if write:
            path.write_text(content)
        elif path.read_text() != content:
            raise ValueError('Stale generated article ' + str(path))
    if prompts:
        for lang, text in drafts.items():
            for warning in scan(text, lang):
                print(warning)
    elif not write:
        verify_reading(drafts, json.loads((HERE/'outline.json').read_text()),
                       json.loads((HERE/'resolutions.json').read_text()))
    return drafts


if __name__ == '__main__':
    if sys.argv[1:] not in ([], ['--write'], ['--prompts']):
        raise SystemExit('Use --write to render drafts, --prompts for review, or no arguments to verify.')
    editions('--write' in sys.argv, prompts='--prompts' in sys.argv)
