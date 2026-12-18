"""Build the portable indexes from the checked registers. No network access."""
import csv
from hashlib import sha256
from pathlib import Path
import sqlite3
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "downloads"
sys.path.insert(0, str(ROOT/"reports/projects"))
from narrative.article import editions
from build import collect


def rows(path):
    with (ROOT/path).open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


def write(filename, data):
    with (OUT/filename).open("w", encoding="utf8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(data[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)


def research():
    entries = rows("study/results/cases/sources.csv")
    for item in rows("study/sources/manifest.csv"):
        entries.append(dict(collection="Inventory and regulatory files", source_id=item["filename"],
                            publisher=item["collection"], jurisdiction=item["group"], title="",
                            url=item["url"], release="", retrieved=item["retrieved"],
                            locator="", excerpt="", sha256=item["sha256"]))
    sizes = {r["identifier"]:r["bytes"] for r in rows("study/sources/editions.csv")}
    assert {r['source_id'] for r in entries} == sizes.keys()
    assert len(sizes) == len(entries) == 3505
    assert len({r['sha256'] for r in entries}) == 1406
    for entry in entries:
        entry["bytes"] = sizes[entry["source_id"]]
    write("study-references.csv", entries)


def article():
    drafts = editions()
    (ROOT/"reports/projects/article.fr.md").write_text(drafts["fr"], encoding="utf8")
    docs = collect()
    receipts = {r["source_id"]:r for r in rows("reports/projects/verification/receipts.csv")}
    entries = []
    for doc in docs:
        for key, pinpoint, passage in doc["parts"]:
            receipt = receipts[key]
            entries.append(dict(project_id=doc["pid"], source_id=key, publisher=doc["publisher"],
                                title=doc["title"], date=doc["date"], url=doc["url"],
                                introduction=doc["intro"], locator=pinpoint, excerpt=passage,
                                check=receipt["check"], sha256=receipt["sha256"]))
    assert len(docs) == 474 and len(entries) == len(receipts) == 943
    assert {r["source_id"] for r in entries} == receipts.keys()
    write("article-references.csv",entries)
    tables = sorted((ROOT/"reports/projects/data/clean").glob("*.csv"))
    assert len(tables) == 9
    with ZipFile(OUT/"article-tables.zip", "w") as z:
        for path in tables:
            z.writestr(ZipInfo(path.name),path.read_bytes(),compress_type=ZIP_DEFLATED)


def copies():
    for name in ["study.html","projects.sqlite","brief.pdf"]:
        content = (ROOT/"study/build"/name).read_bytes()
        if name == "brief.pdf":
            assert (ROOT/"reports/projects/brief.pdf").read_bytes() == content
        else:
            (OUT/name).write_bytes(content)
    with sqlite3.connect((OUT/"projects.sqlite").as_uri()+"?mode=ro",uri=True) as db:
        assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    files = [p for p in OUT.iterdir() if p.is_file() and p.name != "SHA256SUMS"]
    files += [ROOT/"reports/projects"/n for n in ("README.md","article.fr.md","brief.pdf")]
    (OUT/"SHA256SUMS").write_text("".join(
        f"{sha256(p.read_bytes()).hexdigest()}  {p.relative_to(ROOT)}\n" for p in sorted(files)))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    research()
    article()
    copies()
