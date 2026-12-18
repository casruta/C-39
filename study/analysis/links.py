"""Build short, stable links from case chapters to quoted evidence and original sources."""
import html
from pathlib import Path
import re
from urllib.parse import quote
from common import ROOT, RESULTS, group, index, read_csv, require

BASE = ROOT/"research"
PAGES = BASE/"evidence"
END = "<!-- generated evidence links -->"
SUBJECTS = {"A":"Court proceedings", "B":"Mining decisions", "C":"Industrial and siting decisions",
            "D":"Energy projects", "E":"Pipeline economics", "F":"Registry comparisons",
            "G":"Northern Gateway scenarios", "H":"Mary River reconciliation",
            "I":"Hydro One", "J":"Electricity supply", "K":"Mineral forecasts", "L":"Additional checks", "M":"Additional legal records",
            "N":"Additional project checks", "Q":"Consultation rulings", "R":"Endorsements"}


def escape(value):
    raw = html.escape(" ".join(value.split()), quote=False)
    return re.sub(r"([\[\]_*~`])",r"\\\1",raw)


def page(code):
    return f"{code[0]}-{int(code[1:])//100:02d}.md"


def cite(r):
    source = quote(r["url"],safe=":;/#%&?=@+,$~.-_!")
    dt=escape(r["release"] or "Undated")
    return (f'## {r["source_id"]}\n\n**{escape(r["publisher"])}** · {dt}  \n'
            f'[{escape(r["title"])}](<{source}>)  \n{escape(r["locator"])}\n\n'
            f'> {escape(r["excerpt"])}\n\n'
            f'Retrieved {r["retrieved"]} · SHA-256 prefix `{r["sha256"][:16]}`\n')


def make():
    PAGES.mkdir(exist_ok=True)
    rows=read_csv(RESULTS/"cases"/"sources.csv")
    by_id=index(rows,"source_id")
    to_write={}
    for r in rows:
        to_write.setdefault(page(r["source_id"]),[]).append(r)
    directory=["# From a claim to the original record", "",
        "Each link in the [case chapters](../cases/README.md) opens a short extract. Select the document title to inspect the source at the cited page or paragraph. A citation can identify one cell or phrase from a much longer record. Several citations may come from one document. A quotation identifies its speaker’s claim. The analysis evaluates that claim separately.", "",
        "See the [complete table](../../results/cases/sources.csv) for each original URL and SHA-256 digest, including multiple versions. Some sites limit direct access. Document dates and retrieval dates can differ. A blank date or an undated page leaves publication timing open.", "",
        "| Series | Extract range | Passages |","| --- | --- | ---: |"]
    for name, items in sorted(to_write.items()):
        parts=sorted(items, key=lambda r:int(r["source_id"][1:]))
        title=SUBJECTS[name[0]]
        a,b=parts[0]["source_id"],parts[-1]["source_id"]
        directory.append(f"| {title} | [{a} to {b}]({name}) | {len(parts)} |")
        content=[f"# {title} · {a} to {b}\n", "[Evidence index](README.md) · [Full register](../../results/cases/sources.csv)\n"]
        content.extend(cite(r) for r in parts)
        (PAGES/name).write_text("\n".join(content),encoding="utf8")
    (PAGES/"README.md").write_text("\n".join(directory)+"\n",encoding="utf8")
    require({x.name for x in PAGES.glob("*.md")} == {"README.md",*to_write}, "obsolete page")
    n=0
    for path in [*sorted((BASE/"cases").glob("*.md")), BASE/"consultation.md"]:
        if not path.exists():
            continue
        body=path.read_text(encoding="utf8").split(END)[0].rstrip()
        labels=sorted(set(re.findall(r"\[([A-NQR]\d{3,4})\](?!\()",body)))
        require(set(labels)<=by_id.keys(), (path,set(labels)-by_id.keys()))
        if not labels:
            continue
        prefix = "../" if path.parent.name == "cases" else ""
        refs=[f"[{key}]: {prefix}evidence/{page(key)}#{key.lower()}" for key in labels]
        path.write_text(body+"\n\n"+END+"\n\n"+"\n".join(refs)+"\n",encoding="utf8")
        n+=len(refs)
    print(f"{len(rows)} passages in {len(to_write)} pages, {n} chapter references")


if __name__=="__main__":
    make()
