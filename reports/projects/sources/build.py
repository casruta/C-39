"""Generate the portable reader and GitHub guides from the article's reviewed tables."""
import csv
import json
import re
import sys
from collections import defaultdict
from html import escape
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / 'data'
ARTICLE = 'https://casruta.github.io/posts/canadian-development-projects/'
TABLES = {
    'outcomes': ('Project outcome', 'project_id', '{event}'),
    'actions': ('Group action', 'record_id', '{actor} · {action}'),
    'rulings-reviewed': ('Ruling', 'event_id', '{ruling} {limits}'),
    'participants': ('Request', 'item', '{actor_record} · {decision} · {decision_date}'),
    'reviews': ('Evidence review', 'item', '{actor} · {reason}'),
    'gateway': ('Forecast', 'scenario', '{scenario} at {rate} · {assumptions}'),
}


def rows(name, root=DATA):
    with (root / (name + '.csv')).open(encoding='utf8', newline='') as stream:
        return list(csv.DictReader(stream))


def indexed(name, key, root=DATA):
    data = rows(name, root)
    result = {r[key]: r for r in data}
    assert len(data) == len(result), name
    return result


def external(file):
    section = ''
    for line in (ROOT.parent / file).read_text().splitlines():
        if line.startswith('#'):
            section = re.sub('[^a-z0-9 -]', '', line.lstrip('# ').lower()).replace(' ', '-')
        for label, url in re.findall(r'\[([^\]]+)\]\((https://[^)]+)\)', line):
            yield label.replace('*', ''), url, section


def linkkey(url):
    # Preserve routes in registry fragments. Only strip PDF page numbers.
    return re.sub(r'#page=\d+$', '', unquote(url))


def cases():
    sources = indexed('sources', 'source_id')
    excerpts = indexed('passages', 'source_id', ROOT)
    intros = indexed('introductions', 'source_id', ROOT)
    assert sources.keys() == excerpts.keys()
    notes = {sources[k]['sha256']: r['introduction'] for k, r in intros.items()}
    assert len(notes) == len(intros) == 333
    use = defaultdict(list)
    for name, (label, key, text) in TABLES.items():
        for line, r in enumerate(rows(name), 2):
            ids = r['sources'].split('|')
            for code in ids:
                use[code].append([r.get('project_id', 'NG'), label, name, line, r[key], text.format(**r)])
    assert sources.keys() == use.keys()
    # A court reporter can contain two judgments. Separate them by title and project.
    grouped = defaultdict(list)
    for code, r in sources.items():
        pid, = {u[0] for u in use[code]}
        grouped[pid, r['sha256'], r['title']].append(code)
    for (pid, sha, title), codes in grouped.items():
        r = sources[codes[0]]
        intro = notes[sha]
        if pid == 'CHP' and '2017 SCC 41' in title:
            intro = 'The Supreme Court found consultation adequate and dismissed the Line 9 appeal.'
        parts = []
        links = {}
        for code in codes:
            src = sources[code]
            assert src['url'] == r['url']
            parts.append([code, src['locator'], excerpts[code]['excerpt']])
            for _, label, name, line, key, text in use[code]:
                item = links.setdefault((name, line), [label, name, line, key, text, []])
                item[-1].append(code)
        record = dict(pid=pid, title=title, publisher=r['publisher'], date=('2017-07-26 (amended 2017-10-30)' if '2017 SCC 40' in title else r['release'] or 'Undated'),
                      url=r['url'], intro=intro, parts=parts, uses=list(links.values()),
                      sha=sha, retrieved=r['retrieved'])
        # Use the letter's English wording for display. Keep its full subject searchable.
        if 'B300' in codes:
            record['originalTitle'] = title
            record['title'] = 'Yes Pípsell, No Ajax — Respecting the SSN’s Pípsell Decision'
        yield record


def alberta():
    rulings = indexed('rulings', 'initial_file')
    notices = indexed('notices', 'initial_file')
    for line, r in enumerate(rows('documents'), 2):
        pid, key = r['proceeding'], r['source_id']
        ruling, notice = rulings[pid], notices[pid]
        title = ruling['plant'] + ' · ' + r['document_type']
        where = 'Proceeding ' + pid
        table = 'notices'
        if key == ruling['decision']:
            table = 'rulings'
            outcome = {'approval': 'approved', 'refusal': 'refused', 'partial': 'partly approved'}[ruling['outcome']]
            intro = f"The Commission {outcome} the {ruling['plant']} application."
            where = ruling['outcome_locator']
            if ruling['request_locator'].startswith(key):
                where += ' · ' + ruling['request_locator']
            note = 'This is the initial decision. The study recorded organized objections as ' + {
                'yes': 'present.', 'no': 'none found.', 'unclear': 'unclear.'}[ruling['organized']]
        elif key == '28295-D02-2026':
            table = 'documents'
            intro = 'The Commission issued the Caroline approval with revised conditions on siting and reclamation security.'
            where = 'Paragraphs 1–3 and 48–50'
            note = 'Follow-up only. The initial decision remains the endpoint of the timing comparison.'
        elif key == '29312-D02-2025':
            table = 'rulings'
            intro = 'The later Rising Sun report gives the reasons for the earlier refusal.'
            where = ruling['request_locator']
            note = 'This passage identifies the objection. The earlier decision supplies the date and result.'
        elif r['document_type'] == 'Notice of hearing':
            intro = f"The Commission announced a hearing for {ruling['plant']}."
            note = ('First hearing notice for the timing comparison.' if notice['first_hearing_notice'] == r['date']
                    else 'Additional hearing notice. The comparison uses the first recorded notice.')
            if notice['hearing_date_conflict'] == '1':
                note += ' The index gives 10 January 2025. Page 3 of the notice gives 10 January 2024. The comparison uses the index date.'
        else:
            assert r['document_type'] == 'Notice of application'
            intro = f"The Commission gave public notice of the {ruling['plant']} application."
            note = 'The timing comparison counts calendar days from the application notice to the initial decision.'
            if key == '28641-F0011':
                title = 'Viking Solar Project (Valhalla Solar) · Notice of application'
                intro = 'The application notice uses Viking Solar Project. The decision calls it Valhalla Solar Farm.'
        n = line if table == 'documents' else next(i for i, row in enumerate(rows(table), 2) if row['initial_file'] == pid)
        yield dict(pid='AB', title=title, publisher='Alberta Utilities Commission', date=r['date'],
                   url=r['url'], intro=intro, parts=[[key, where, '']],
                   uses=[['Alberta comparison', table, n, pid, note, [key]]])
    for key in dict.fromkeys(r['order'] for r in rows('costs')):
        awards = [(i, r) for i, r in enumerate(rows('costs'), 2) if r['order'] == key]
        r = awards[0][1]
        label = 'interim award' if r['role'] == 'interim' else 'balance after the interim award'
        uses = []
        for i, award in awards:
            group = 'Indigenous participants' if award['beneficiary'] == 'Indigenous' else 'a local group'
            note = f"The order allocates CAD {float(award['signed_cad']):,.2f} to {group}."
            uses.append(['Participation costs', 'costs', i, key, note, [key]])
        yield dict(pid='AB', title='Airport City Solar · Costs order', publisher='Alberta Utilities Commission',
                   url=r['source'], date=r['date'], intro='The Commission set the ' + label + ' for participation costs.',
                   parts=[[key, ' and '.join(v['locator'] for _, v in awards), '']], uses=uses)


def legislation():
    for label, url, section in external('methods.md'):
        if 'www.parl.ca/' not in url:
            continue
        language = 'French' if '/fr/' in url else 'English'
        status = 'legisinfo' in url
        code = ('C39-HISTORY-' if status else 'C39-TEXT-') + language[:2].upper()
        yield dict(pid='C39', title='Bill C-39 · ' + ('Legislative history' if status else 'Third reading') + ' · ' + language,
                   publisher='Parliament of Canada', url=url, date='45th Parliament, 1st session',
                   intro=('Parliament lists the bill’s stages and the date of royal assent.' if status else
                          'The House text sets out the pipeline review deadlines, exceptions and transition rules.'),
                   parts=[[code, 'Status and stages' if status else 'Clauses 119, 128, 155 and 158', '']],
                   uses=[['Legislation', 'methods', 0, label,
                          'Checks the chronology. Royal assent and commencement are separate events.' if status else
                          'Checks who decides at the 300 km threshold and when the review clock starts. The study used the House text.', [code]]])


def collect():
    records = [*cases(), *alberta(), *legislation()]
    article = list(external('README.md'))
    # A single PDF can contain several decisions. Match each citation by
    # passage identity, checking the URL separately against that document.
    text = (ROOT.parent / 'narrative/en.md').read_text()
    ids = [code for group in re.findall(r'\{\{([^}]+)\}\}', text) for code in group.split(',')]
    by_id = {part[0]: r for r in records for part in r['parts']}
    for r in records:
        r['citations'] = []
        assert r['uses'] and r['intro'] and r['url'].startswith('https://')
    for code, (label, url, section) in zip(ids, article, strict=True):
        record = by_id[code + '-EN' if code.startswith('C39-') else code]
        assert linkkey(url) == linkkey(record['url']), (code, url)
        record['citations'].append([label, url, section])
    urls = {linkkey(r['url']) for r in records}
    for file in ['README.md', 'report.md', 'guide.md', 'methods.md']:
        for _, url, _ in external(file):
            assert linkkey(url) in urls, url
    assert article and len(article) == sum(len(r['citations']) for r in records)
    assert len({p[0] for r in records for p in r['parts']}) == 803 + 134 + 2 + 4
    return sorted(records, key=lambda r: (not r['citations'], not any(u[0]=='Project outcome' for u in r['uses']), r['pid'], r['date']))


def generate():
    records = collect()
    keys = {r['pid'] for r in records}
    projects = {r['project_id']: r['short_name'] for r in rows('projects') if r['project_id'] in keys}
    projects.update(C39='Bill C-39', AB='Alberta electricity comparison')
    outcomes = {r['project_id']: r['documented_result'] for r in rows('outcomes')}
    assert projects.keys() == keys
    folder = ROOT / 'by-project'
    files = {}
    source_title = 'Sources: ' + (ROOT.parent / 'README.md').read_text().splitlines()[0].removeprefix('# ')
    index = ['# ' + source_title, '',
             '[Article](../README.md) · [Methods](../methods.md) · [Source index](../data/sources.csv) · [File guide](../guide.md)', '',
             'Choose a project to read a short introduction to each document, see the passages I used and follow the links to the original publisher. Each entry shows which records cite those passages. The article links to some documents more than once.', '',
             'The project files contain 803 passages from 333 document editions. Two Supreme Court judgments share a volume. The Alberta comparison adds 134 records and two costs orders. Parliament supplies four links in English and French.', '',
             '## How to check a claim', '',
             'For [Ostrander Point](by-project/OST.md), look for C308 in the original approval to check the turbine count. Then find C345, paragraph 144, to verify revocation. The linked review explains how the naturalists’ appeal affected that decision. A request alone shows what a group wanted. Check the reasons and the later outcome separately.', '',
             'Excerpts are short search aids, sometimes fragments. For a registry landing page, use the document number and locator. The SHA-256 values in the source index identify the downloaded editions. Publisher copies may change.', '']
    for section, ids in [('Article projects', outcomes.keys()), ('Legislation', ['C39']),
                         ('Other cases in the published tables', keys - outcomes.keys() - {'C39','AB'}),
                         ('Alberta comparison', ['AB'])]:
        index.extend(['## ' + section, ''])
        for pid in sorted(ids, key=lambda p: projects[p]):
            group = [r for r in records if r['pid'] == pid]
            index.append(f"- [{projects[pid]}](by-project/{pid}.md) · {len(group)} entries")
            lines = ['# ' + projects[pid], '', '[All sources](../README.md) · [Methods](../../methods.md)', '']
            if pid in outcomes:
                lines.extend([outcomes[pid], ''])
            for r in group:
                lines.extend(['## ' + r['parts'][0][0] + ' · ' + r['title'], '',
                              f"[{r['publisher']}](<{r['url']}>) · {r['date']}", '', r['intro'], ''])
                for label, url, sec in r['citations']:
                    lines.extend([f"[Article section]({ARTICLE}#{sec}) · [{label}](<{url}>)", ''])
                for code, loc, quote in r['parts']:
                    lines.extend(['**' + code + '** · ' + loc, ''])
                    if quote:
                        lines.extend(['> ' + quote, ''])
                lines.extend(['**Use in the analysis**', ''])
                for label, name, n, key, text, codes in r['uses']:
                    path = f'../../data/{name}.csv' if n else '../../methods.md#bill-c-39'
                    lines.append(f"- [{label} · {key}]({path}) · {', '.join(codes)} — {text}")
                lines.append('')
            files[folder / (pid + '.md')] = '\n'.join(lines)
        index.append('')
    index.extend(['## Rebuild the library', '',
                  'The [introductions](introductions.csv) describe each edition by its first reference. The [passages](passages.csv) preserve the short extracts from the matching research register. The linked data files supply the analysis and its qualifications. Run `python3 reports/projects/sources/build.py` to regenerate these pages and the standalone reader. Add `--check` to compare with the committed files.', ''])
    files[ROOT / 'README.md'] = '\n'.join(index)
    payload = json.dumps(dict(projects=projects, outcomes=outcomes, records=records), ensure_ascii=False,
                         separators=(',', ':')).replace('<',r'\u003c')
    template = (ROOT / 'reader.template').read_text().replace('{{SOURCE_TITLE}}', escape(source_title))
    files[ROOT / 'index.html'] = template.replace('/*DATA*/', payload)
    for file, content in files.items():
        if '--check' in sys.argv:
            assert file.read_text() == content, file
        else:
            file.parent.mkdir(exist_ok=True)
            file.write_text(content)
    print('Verified', len(records), 'entries and', len(projects), 'subject guides.')


if __name__ == '__main__':
    generate()
