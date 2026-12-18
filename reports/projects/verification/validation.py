"""Offline release gate. A build can check a review, never approve its own output."""
from collections import Counter
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

from derive import DATA, CLEAN, TABLES, ROOT, rows, csv_text, extracts

HERE = ROOT / "verification"
REPO = ROOT.parents[1]
sys.path.insert(0, str(ROOT / "sources"))
from build import collect

EXPECTED = dict(outcomes=17, projects=17, organizations=210, opposition=142,
                support=42, approvals=67, mechanisms=18, legislation=7, judgments=15)


def require(test, label):
    if not test:
        raise ValueError(label)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def inputs():
    # Include the published records, descriptions and prose. The generated guides
    # and reader must also equal the fresh output of the checked source builder.
    files = [*DATA.rglob("*.csv"), *(ROOT / "sources").glob("*.csv"),
             *(ROOT / "sources").glob("*.py"), *HERE.glob("*.csv"), HERE / "review-report.md",
             ROOT / "README.md", ROOT / "methods.md", ROOT / "guide.md", ROOT / "check.py",
             ROOT / "review.json", ROOT / "sources/reader.template", REPO / "translations/projects.fr.json",
             ROOT / "report.md", *(ROOT/"narrative").glob("*.md"),
             *(ROOT/"narrative").glob("*.csv"), *(ROOT/"narrative").glob("*.json"),
             ROOT / "narrative/article.py", REPO / "scripts/french.js", REPO / "src/js/report.js",
             *(REPO/"docs/analysis/tools"/f"check_{name}.py" for name in
               ("citations","coherence","structure","semantics","readability")), REPO / "src/js/research.js",
             REPO / "src/research.njk", *HERE.glob("*.py")]
    hashes = {str(p.relative_to(REPO)): digest(p) for p in sorted(files)}
    # Changes to unrelated French menus should not invalidate the research review.
    template = (REPO / "src/research.njk").read_text()
    labels = json.loads((REPO / "translations/ui.fr.json").read_text())
    research = {k: v for k, v in labels.items() if k in template}
    hashes["translations/ui.fr.json#research"] = sha256(
        json.dumps(research, sort_keys=True).encode()).hexdigest()
    return hashes


def check_review(review, current):
    require(review["status"] == "reviewed", "Review incomplete")
    date.fromisoformat(review["date"])
    require(set(review["reviews"]) == {"sources", "data", "courts"}, "Missing review scope")
    for name, item in review["reviews"].items():
        require(item["reviewer"] != item["author"] and item["result"] == "pass"
                and item["notes"].strip(), f"Missing independent review for {name}")
    expected = review["files"]
    changed = [k for k in current.keys() | expected.keys() if current.get(k) != expected.get(k)]
    require(not changed, "Evidence or findings changed since review. Review again before release: " + str(changed))


def verify():
    require(set(TABLES) == set(EXPECTED) == {p.stem for p in CLEAN.glob("*.csv")}, "Table coverage")
    for name, data in extracts():
        require((CLEAN / (name + ".csv")).read_text() == csv_text(data), "Stale extract " + name)
    documents = collect()
    refs = {p[0]: d for d in documents for p in d["parts"]}
    require(len(documents) == 474 and sum(len(d["parts"]) for d in documents) == len(refs) == 943,
            "Missing or duplicate library entry")
    receipts = rows(HERE / "receipts.csv")
    require(len(receipts) == len(refs) and {r["source_id"] for r in receipts} == refs.keys(), "Incomplete receipts")
    require(Counter(r["check"] for r in receipts) == {
        "Normalized excerpt matched":781, "OCR excerpt matched":21, "Table values matched":1,
        "PDF hash matched":82, "Award amounts matched":2, "Paragraph markers matched":52,
        "Legislative phrases matched":4}, "Unexpected archive result")
    for receipt in receipts:
        doc = refs[receipt["source_id"]]
        digest = receipt["sha256"]
        require(receipt["locator"] and re.fullmatch("[a-f0-9]{64}", digest) and
                doc.get("sha", digest) == digest, "Source mismatch " + receipt["source_id"])
    names = {r["project_id"]:r["short_name"] for r in rows(DATA/"projects.csv")}
    names["C39"] = "Bill C-39"
    leads = {r["project_id"] for r in rows(DATA/"outcomes.csv")}
    register, cited = [], {}
    for table in TABLES:
        entries = rows(CLEAN / (table + ".csv"))
        require(len(entries) == len({r["id"] for r in entries}) == EXPECTED[table], table)
        if table in ("outcomes", "projects", "mechanisms", "approvals"):
            require({r["project_id"] for r in entries} == leads, "Missing project in " + table)
        for r in entries:
            key, pid = r["id"], r["project_id"]
            require(all(v and v.strip() for v in r.values()) and names[pid] == r["project"], key)
            ids = r["sources"].split("|")
            require(len(ids) == len(set(ids)) and all(refs[s]["pid"] == pid for s in ids),
                    "Missing, duplicated or unrelated source for " + key)
            require(r["classification"] in {"Documented", "Inferred", "Unestablished"}, key)
            if table == "mechanisms":
                require((r["classification"] == "Unestablished") == (key in {"M09","M13"}), key)
            if table in ("opposition", "support"):
                continue  # These are filters of organizations.csv.
            require(key not in cited, "Duplicate claim " + key)
            cited[key] = ids
            finding = next(r[k] for k in ["result","action","effect","ruling","decision","rule","proposed_work"] if k in r)
            limit = r.get("limit") or r.get("qualification") or r.get("later_outcome") or ""
            actor = r.get("organization") or r.get("group") or r.get("court") or r.get("decision_maker") or ""
            register.append(dict(id=key, table=table, project=r["project"], actor_or_authority=actor,
                                 date=r.get("date", ""), finding=finding, qualification=limit,
                                 classification=r["classification"], sources=r["sources"]))
    extra = [r for path in sorted((DATA/"supporting").glob("*-locators.csv")) for r in rows(path)]
    for item in extra:
        require(item["source_id"] in cited[item["id"]] and item["locator"] and item["excerpt"], item)
    require({r["id"] for r in extra if r["id"].startswith("J")} ==
            {r["id"] for r in register if r["table"]=="judgments"}, "Court pinpoints missing")
    issues = rows(HERE/"discrepancies.csv")
    require(issues and all(r["status"] == "resolved" and r["resolution"].strip() for r in issues),
            "Unresolved verification issue")
    return register


def main():
    if not __debug__:
        raise SystemExit("Validation requires Python assertions.")
    register = verify()
    path = HERE / "claims.csv"
    if sys.argv[1:] == ["--write-claims"]:
        path.write_text(csv_text(register))
        print("Draft register updated. Independent review still required.")
        return
    require(not sys.argv[1:], "Unknown option")
    require(path.read_text() == csv_text(register), "Stale claim register")
    check_review(json.loads((HERE/"review.json").read_text()), inputs())
    for script in ([ROOT/"check.py"], [ROOT/"sources/build.py", "--check"]):
        subprocess.run([sys.executable, "-B", *script], check=True)
    print(f"Verified {len(register)} claims, {len(TABLES)} datasets and 943 references.")


if __name__ == "__main__":
    main()
