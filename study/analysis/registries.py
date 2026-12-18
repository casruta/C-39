"""Reconcile different margins before publication."""
from common import CUTS, INPUTS, RESULTS, group, read_csv, require, save

BASE = INPUTS / "registry"
OUT = RESULTS / "registry"


def count(records, col):
    return sum(int(r[col]) for r in records)


def aggregate():
    rows = read_csv(BASE / "iaac.csv")
    table = []
    for (start, label), records in sorted(group(rows, "start_period", "state").items()):
        groups = group(records, "dimension")
        totals = {count(part, "assessments") for part in groups.values()}
        require(len(groups) == 4 and len(totals) == 1, "assessment totals differ")
        table.append(dict(start_period=start, state=label, assessments=totals.pop(),
                          latest_update=max(r["last_update"] for r in records)))
    require(count(table, "assessments") == 6600, "IAAC")
    save(OUT / "assessment-states.csv", table)
    bc = read_csv(BASE / "bc.csv")
    require(count(bc, "records") == 648, "BC")
    summary = []
    for subset, part in sorted({**group(bc, "status"), "All": bc}.items()):
        n, missing = count(part, "records"), count(part, "missing")
        for cut in (0,) + CUTS:
            def amount(r):
                return int(r[f"gt_{cut}"]) if cut else int(r["records"])
            summary.append(dict(listing=subset, base=n, missing_cost_base=missing, screen="all" if not cut
                                else f">{cut}m", records=sum(map(amount, part)),
                                involvement=sum(amount(r) for r in part if r["involvement"] == "TRUE"),
                                statements=sum(amount(r) for r in part if r["public_statement_field"] == "1"),
                                both=sum(amount(r) for r in part if r["involvement"] == "TRUE" and
                                         r["public_statement_field"] == "1")))
    save(OUT / "bc-involvement.csv", summary)


if __name__ == "__main__":
    aggregate()
