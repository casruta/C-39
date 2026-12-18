"""Recount the article's comparisons from the published extracts. No downloads."""
import csv
from collections import Counter
import hashlib
import json
import re
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path
from statistics import median

DATA = Path(__file__).parent / "data"


def rows(name):
    with (DATA / (name + ".csv")).open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


def indexed(name, key):
    records = rows(name)
    result = {r[key]: r for r in records}
    assert len(result) == len(records), name
    return result


def check_alberta():
    rulings = indexed("rulings", "initial_file")
    notices = indexed("notices", "initial_file")
    assert len(rulings) == 51 and rulings.keys() == notices.keys()
    assert sum(r["target"] == "yes" for r in rulings.values()) == 3
    for key, r in rulings.items():
        n = notices[key]
        assert (r["issued"], r["organized"], r["outcome"]) == (
            n["issuance"], n["request"], n["decision"])
    for year, expected in [(False, [(15, 1), (19, 3)]), (True, [(9, 3), (7, 0)])]:
        for group, counts in zip(("yes", "no"), expected):
            subset = [r for r in rulings.values()
                      if (r["year"] == "2025") == year and r["organized"] == group]
            assert (len(subset), sum(r["outcome"] == "refusal" for r in subset)) == counts

    results = {}
    for row in rows("time"):
        paired = row["group"] == "both notice types"
        group = row["request"]
        waits = [(date.fromisoformat(r["issuance"]) - date.fromisoformat(r["application_notice"])).days
                 for r in notices.values() if r["request"] == group and r["application_notice"]
                 and (not paired or r["first_hearing_notice"])]
        assert len(waits) == int(row["application_notice_n"])
        assert median(waits) == float(row["application_notice_median_days"])
        results[paired, group] = len(waits), median(waits)
    assert results == {(False, "yes"): (21, 322), (False, "no"): (23, 134),
                       (True, "yes"): (20, 322.5), (True, "no"): (5, 312)}
    payments = [Decimal(r["signed_cad"]) for r in rows("costs")
                if r["beneficiary"] == "Indigenous" and r["initial_file"] == "27885"]
    assert len(payments) == 2 and sum(payments) == Decimal("86441.39")


def check_cases():
    projects = indexed("projects", "project_id")
    leads = {k for k, r in projects.items() if r["selection"] == "lead"}
    assert len(projects) == 27 and len(leads) == 17
    outcomes = indexed("outcomes", "project_id")
    assert outcomes.keys() == leads
    article = (DATA.parent / "report.md").read_text(encoding="utf8")
    plain = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", article)
    for key, r in outcomes.items():
        assert (r["project"], r["outcome"]) == (projects[key]["short_name"], projects[key]["case_status"])
        for column in ("proposed_work", "group_action", "documented_result"):
            assert r[column] and plain.count(r[column]) == 1, (key, column)
        assert r["selected_participants"] and r["decision_maker_or_operator"] and r["event"]
        assert "2015-11-04" <= r["event_date"] <= "2026-12-16"
    assert Counter(r["outcome"] for r in outcomes.values()) == {
        "regulator stopped": 9, "sponsor stopped": 5, "operating": 2, "facility closure": 1}
    stage_groups = {
        "refused at review": ("regulator stopped", {"AJX", "MOR", "GRM", "KIG", "MR2", "SAG"}),
        "approval overturned": ("regulator stopped", {"OST", "CLY", "NG"}),
        "withdrawn during review": ("sponsor stopped", {"KIN", "EAS", "FRO"}),
        "abandoned after approval": ("sponsor stopped", {"PNW"}),
        "partly built": ("sponsor stopped", {"KXL"}),
        "entered service": ("operating", {"TMX", "CGL"}),
        "operating mill closed": ("facility closure", {"NPU"}),
    }
    assert {r["stage"] for r in outcomes.values()} == stage_groups.keys()
    for stage, (outcome, ids) in stage_groups.items():
        assert {key for key, r in outcomes.items() if r["stage"] == stage} == ids
        assert all(outcomes[key]["outcome"] == outcome for key in ids)
    stopped = [projects[k] for k, r in outcomes.items() if r["outcome"].endswith(" stopped")]
    assert Counter(r["sector"] for r in stopped) == {
        "Mining": 5, "Oil sands": 1, "Pipeline": 3, "LNG": 2,
        "Renewables": 1, "Nuclear waste": 1, "Exploration": 1}
    assert {r["project_id"] for r in stopped if r["kind"] == "exploration"} == {"CLY"}
    assert "D158" in outcomes["KXL"]["sources"].split("|")
    actions = indexed("actions", "record_id")
    assert len(actions) == 210
    assert all(r["actor"] and r["objective"] and r["project_id"] in leads for r in actions.values())
    for row in rows("positions"):
        group = [r for r in actions.values() if r["actor_class"] == row["actor_class"]]
        adverse = {r["project_id"] for r in group if r["stance"] in ("opposition", "objection")}
        backing = {r["project_id"] for r in group if r["stance"] in ("support", "conditional_support")}
        assert adverse | backing <= leads
        assert len(adverse) == int(row["adverse_files"])
        assert len(backing) == int(row["favourable_files"])
        assert len(adverse & backing) == int(row["both_files"])
        if row["actor_class"] == "Indigenous":
            assert len(adverse & backing) == 8
    reviews = indexed("reviews", "item")
    assert len(reviews) == 68 and len({r["project_id"] for r in reviews.values()}) == 19
    assert sum(r["first"] == r["second"] for r in reviews.values()) == 55
    participants = rows("participants")
    for r in participants:
        assert reviews[r["item"]]["reviewed_grade"] == r["grade"]
        assert r["grade"] in ("direct", "substantial")
    selected = [r for r in participants if r["position"] in ("opposition", "objection")
                and "2015-11-04" <= r["action_date"] <= "2026-12-16"
                and "2015-11-04" <= r["decision_date"] <= "2026-12-16"
                and r["authority"] == "Canada" and r["treatment"] == "qualified"]
    assert len(selected) == 16 and len({r["event_id"] for r in selected}) == 12
    assert len({r["project_id"] for r in selected}) == 10
    rulings = indexed("rulings-reviewed", "event_id")
    for r in participants:
        ruling = rulings[r["event_id"]]
        assert r["project_id"] == ruling["project_id"] and r["decision_date"] == ruling["date"]
        assert r["item"] in ruling["items"].split("|")
    events = {r["event_id"] for r in selected}
    assert Counter(rulings[key]["decision_type"] for key in events) == {
        "procedure": 4, "authorization": 6, "commercial": 1, "recommendation": 1}
    by_class = {group: {r["event_id"] for r in selected if r["actor_class"] == group}
                for group in ("Indigenous", "environmental", "labour")}
    assert [len(v) for v in by_class.values()] == [9, 5, 0]
    assert len(by_class["Indigenous"] & by_class["environmental"]) == 2
    sources = indexed("sources", "source_id")
    for table in ("reviews", "actions", "participants", "gateway", "outcomes", "rulings-reviewed"):
        for record in rows(table):
            assert set(record["sources"].split("|")) <= sources.keys()


def check_forecasts():
    values = {(r["scenario"], r["rate"]): int(r["npv_2012_million_cad"]) for r in rows("gateway")}
    assert values["Base", "8%"] == 23533
    assert values["No higher oil price", "8%"] == -209
    assert values["Base", "8%"] - values["No higher oil price", "8%"] == 17851 + 9367 - 3476
    assert values["Half price effect for five years", "8%"] == 3651
    assert values["No higher oil price", "5%"] == 1632


def check_meaning(root, english):
    from check_semantics import verify
    from narrative.article import editions

    translations = json.loads((root.parents[1] / "translations/projects.fr.json").read_text(encoding="utf8"))
    french = "\n".join(translations[line] if line else "" for line in english.split("\n"))
    drafts = editions()
    assert drafts == {"en": english, "fr": french}
    outcomes = indexed("outcomes", "project_id")
    objections = {row["project_id"] for row in rows("actions")
                  if row["stance"] in {"opposition", "objection"}}
    assert objections == outcomes.keys(), "Check which projects drew objections"
    stopped = sum(row["outcome"].endswith(" stopped") for row in outcomes.values())
    for lang, projects, proposals in [
        ("en", r"(?:Canadian )?(?:development )?projects", "proposals"),
        ("fr", "projets", "propositions"),
    ]:
        finding, = [line for line in drafts[lang].splitlines()
                    if re.search(rf"\b17\s+{projects}\b", line) and "14 " in line]
        counts = Counter(o["outcome"] for o in outcomes.values())
        expected = [sum(r["stage"] == "refused at review" for r in outcomes.values()),
                    sum(r["stage"] == "approval overturned" for r in outcomes.values()),
                    counts["sponsor stopped"], counts["operating"], counts["facility closure"]]
        assert [int(n) for n in re.findall(r"^\|[^|]+\| (\d+) \|", drafts[lang], re.M)] == expected, lang
        assert re.findall(rf"\b(\d+)\s+{projects}\b", finding) == [str(len(outcomes))], lang
        assert re.findall(rf"\b(\d+)\s+{proposals}\b", finding) == [str(stopped)], lang
    verify(drafts, root / "review/lexicon.json", root / "sources/passages.csv",
           root / "review/semantic-review.json")


def check_publication():
    root = DATA.parent
    sys.path.insert(0, str(root.parents[1] / "docs/analysis/tools"))
    from check_editorial import check_editorial
    from check_structure import validate

    check_meaning(root, (root / "README.md").read_text(encoding="utf8"))
    record = json.loads((root / "review.json").read_text(encoding="utf8"))
    for path, expected in record["reviewed_files"].items():
        assert hashlib.sha256((root / path).read_bytes()).hexdigest() == expected, path
    validate((root / "report.md").read_text(encoding="utf8"), include_abstract=False)
    check_editorial(root, record)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions are enabled.")
    check_alberta()
    check_cases()
    check_forecasts()
    check_publication()
    print("Verified the Canadian projects article against the published extracts.")
