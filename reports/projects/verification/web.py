"""Prepare self-contained research pages. Source material stays off the data page."""
import json
import sys
from derive import CLEAN, DATA, ROOT, TABLES, rows

sys.path.insert(0, str(ROOT / "sources"))
from build import collect


def pages():
    tables = {name: rows(CLEAN / (name + ".csv")) for name in TABLES}
    records = collect()
    projects = {r["project_id"]: r["short_name"] for r in rows(DATA / "projects.csv")}
    projects.update(C39="Bill C-39", AB="Alberta electricity comparison")
    keys = {r["pid"] for r in records}
    projects = {k: v for k, v in projects.items() if k in keys}
    refs = {p[0]: r for r in records for p in r["parts"]}
    for name, entries in tables.items():
        for row in entries:
            for code in row["sources"].split("|"):
                doc = refs[code]
                doc.setdefault("related", {}).setdefault(name, {})[row["id"]] = row["project"]
    for path in sorted((DATA / "supporting").glob("*-locators.csv")):
        for r in rows(path):
            refs[r["source_id"]].setdefault("extra", []).append(r)
    for r in rows(ROOT / "verification/receipts.csv"):
        doc = refs[r["source_id"]]
        doc["sha"] = r["sha256"]
        doc.setdefault("checks", {})[r["source_id"]] = r["check"]
    for r in records:
        r["related"] = {key: list(ids) for key, ids in r.get("related", {}).items()}
    review = json.loads((ROOT / "verification/review.json").read_text())
    return {name: json.dumps(dict(projects=projects, reviewed=review["date"], **payload),
                             ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
            for name, payload in (("data", dict(tables=tables)), ("sources", dict(records=records)))}


if __name__ == "__main__":
    print(json.dumps(pages(), ensure_ascii=False))
