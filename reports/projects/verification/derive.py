"""Rebuild the five clean extracts derived directly from the reviewed article data."""
import csv
import sys
from pathlib import Path
from io import StringIO

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CLEAN = DATA / "clean"
TABLES = ["outcomes", "projects", "organizations", "opposition", "mechanisms", "judgments", "approvals", "support", "legislation"]


def rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def csv_text(data):
    stream = StringIO()
    writer = csv.DictWriter(stream, fieldnames=data[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)
    return stream.getvalue()


def extracts():
    base = rows(DATA / "outcomes.csv")
    names = {r["project_id"]: r["project"] for r in base}
    yield "outcomes", [
        dict(id="O-" + r["project_id"], project_id=r["project_id"], project=r["project"],
             stage=r["stage"], date=r["event_date"], decision_maker=r["decision_maker_or_operator"],
             result=r["event"], proposed_work=r["proposed_work"], classification="Documented",
             sources=r["sources"] + ("|B720" if r["project_id"] == "MOR" else "")) for r in base]
    proposals = {
        "OST":"C308|C311", "CLY":"A245|A201", "NG":"A010|A011|A017|G005", "AJX":"B308",
        "MOR":"B387", "GRM":"B005", "KIG":"B325|B328", "MR2":"B141",
        "SAG":"C019", "KIN":"C201", "EAS":"D277", "KXL":"D141", "FRO":"D438",
        "PNW":"D343", "TMX":"E001|E002", "CGL":"D054|D046", "NPU":"C128|C109"
    }
    yield "projects", [
        dict(id="W-" + r["project_id"], project_id=r["project_id"], project=r["project"],
             proposed_work=r["proposed_work"], classification="Documented",
             sources=proposals[r["project_id"]]) for r in base]
    actions = [
        dict(id=r["record_id"], project_id=r["project_id"], project=names[r["project_id"]],
             organization=r["actor"], date=r["date"], group_type=r["actor_class"],
             position=r["stance"].replace("_", " "), action=r["action"],
             classification="Documented", sources=r["sources"])
        for r in rows(DATA / "actions.csv")]
    yield "organizations", actions
    yield "support", [r for r in actions if r["position"] in ("support", "conditional support")]
    yield "opposition", [r for r in actions if r["position"] in ("opposition", "objection")]


if __name__ == "__main__":
    for table, data in extracts():
        path = CLEAN / (table + ".csv")
        if "--check" in sys.argv:
            assert path.read_text() == csv_text(data), path
        else:
            path.write_text(csv_text(data))
        print(table, len(data))
