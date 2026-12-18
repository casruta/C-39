"""Aggregate the Alberta history and check selected Stage logs. No copying project rows."""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from common import CUTS, D, INPUTS, START, TRANSITION, fmt, group, index, load_json, number, period, require, save
from national import constant_2025
from sampling import save_ranks

OUT = INPUTS / "alberta"
NARROW = {"Industrial", "Oil and Gas", "Power", "Pipeline", "Pipelines"}
BROAD = NARROW | {"Institutional", "Infrastructure"}
SECTORS = {"broad": BROAD, "narrow": NARROW, "all": None}
NAMED = {548, 614, 617, 3031, 3579}
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
END = "2026-11"
STATES = ["Proposed", "Under Construction", "Completed", "Cancelled", "Unlinked"]


def mo(day):
    return int(day[:4]) * 12 + int(day[5:7]) - 1


def iso(m):
    return f"{m//12}-{m%12+1:02d}"


def log(path):
    match = re.search(r"var projectLogJSON = '(.*?)';", path.read_text(encoding="utf-8-sig"))
    require(match, f"no log {path}")
    stages = []
    for x in json.loads(match.group(1)):
        if x["Name"] == "Stage" and x["ProjectLogId"] == -999:
            month, year = x["DisplayDate"].split()
            stages.append((int(year)*12 + MONTHS.index(month), x["Stage"]))
    return sorted(stages)


def load(base, save_audit=False):
    observations = load_json(base / "ABhistory.json")
    dates = group(observations, "dategraphvalue")
    old = {x["name"].strip().casefold() for x in observations if x["snapshotprojectid"] is None}
    sequences = defaultdict(list)
    audit = []
    for day, items in sorted(dates.items()):
        keyed = [x for x in items if x["snapshotprojectid"] is not None]
        require(len({x["snapshotprojectid"] for x in keyed}) == len(keyed), f"duplicate on {day}")
        for r in keyed:
            sequences[r["snapshotprojectid"]].append(r)
        audit.append(dict(as_of=day, rows=len(items), with_key=len(keyed), unkeyed=len(items)-len(keyed),
                          missing_cost=sum(x["cost"] is None for x in items)))
    months = [mo(d) for d in sorted(dates) if d >= "2016-01"]
    require(months == list(range(mo("2016-01"), mo(END)+1)), "monthly coverage changed")
    a, b = [index([r["properties"] for r in load_json(base / f"AB{i}.json")], "id") for i in [11, 10]]
    require(b.keys() <= a.keys() and all(a[k]["stage"] == v["stage"] for k, v in b.items()), "feeds")
    records = []
    for key, seq in sequences.items():
        first, last = seq[0], seq[-1]
        stage = a[key]["stage"] if key in a else "Unlinked"
        require(stage in STATES, f"final status {stage}")
        require(first["stage"] in STATES[:2], first["stage"])
        pre = first["dategraphvalue"] < "2017"
        cost, recent = number(first["cost"]), number(last["cost"])
        require(all(c is None or c >= 0 for c in [cost, recent]), "negative cost")
        gap = mo(last["dategraphvalue"]) - mo(first["dategraphvalue"]) + 1 - len(seq)
        item = dict(id=key, date=first["dategraphvalue"], last=last["dategraphvalue"],
                    baseline=cost, last_cost=recent, pre=pre, sector=first["sector"], entry=first["stage"],
                    renamed=first["name"].strip().casefold() != last["name"].strip().casefold(),
                    collision=first["name"].strip().casefold() in old,
                    recoded=len({x["sector"] for x in seq}) > 1, final=stage,
                    previous_feed=key in b, gap=gap, months=len(seq))
        records.append(item)
    if save_audit:
        save(OUT / "coverage.csv", audit)
        measures = {"history_ids": len(sequences), "history_rows": len(observations),
                    "keyed_rows": sum(map(len, sequences.values())), "11_year_ids": len(a),
                    "10_year_ids": len(b), "history_only": len(sequences.keys()-a.keys()),
                    "feed_only": len(a.keys()-sequences.keys()),
                    "feed_only_cancelled": sum(a[i]["stage"] == "Cancelled" for i in a.keys()-sequences.keys())}
        save(OUT / "linkage.csv", (dict(metric=k, count=v) for k,v in measures.items()))
    return records


def draw(records):
    save_ranks(9, [r["id"] for r in records if r["date"] > TRANSITION.isoformat()
                   and (r["baseline"] or 0) > 100 and r["sector"] in ("Industrial", "Infrastructure")])
    for slot, status in [(11, "Completed"), (12, "Cancelled")]:
        save_ranks(slot, [r["id"] for r in records if r["id"] not in NAMED and r["sector"] in BROAD
                          and r["last"] >= START.isoformat() and (r["baseline"] or 0) > 100
                          and r["final"] == status])


def passes(row, cut=100):
    return row["sector"] in BROAD and (row["baseline"] or 0) > cut


def ledger(part):
    return {s.replace(" ", "_").lower(): sum(r["final"] == s for r in part) for s in STATES}


def screening(population, what):
    result = []
    for scope, sectors in SECTORS.items():
        for entry in STATES[:2]:
            subset = [r for r in population if r["entry"] == entry and (not sectors or r["sector"] in sectors)]
            designs = ["first", "last"] if what == "carry" else ["first", "last", "through_2025", "cpi", "gfcf"]
            for design in designs:
                def value(r):
                    if design in ("first", "through_2025"):
                        return r["baseline"]
                    if design == "last":
                        return r["last_cost"]
                    return constant_2025(r["baseline"], r["date"][:4], design)
                eligible = [r for r in subset if design in ("first", "last") or r["date"] < "2026"]
                for cut in CUTS:
                    active = [r for r in eligible if (value(r) or 0) > cut]
                    result.append(dict(scope=scope, entry=entry, basis=design, gt_m=cut,
                                       total=len(eligible), missing=sum(value(r) is None for r in eligible),
                                       at_boundary=sum(value(r) == cut for r in eligible), above=len(active),
                                       **ledger(active), earlier_name=sum(r["collision"] for r in active),
                                       absent_shorter_feed=sum(not r["previous_feed"] for r in active),
                                       changed_sector=sum(r["recoded"] for r in active),
                                       changed_name=sum(r["renamed"] for r in active),
                                       internal_gaps=sum(r["gap"] > 0 for r in active)))
    save(OUT / f"screen-{what}.csv", result)


def trend(entries):
    series = []
    for dim in ("year", "sector", "period"):
        for r in entries:
            # The March 2025 monthly appearance is a boundary, even if timestamped month-end.
            r.update(year=r["date"][:4], period=period(r["date"][:7]))
        for key, part in sorted(group(entries, dim).items()):
            at_entry = [r for r in part if passes(r)]
            series.append(dict(dimension=dim, value=key, records=len(part),
                               missing=sum(r["baseline"] is None for r in part),
                               exactly_100=sum(r["baseline"] == 100 for r in part),
                               above_100=len(at_entry), **ledger(at_entry),
                               entered_above_now_below=sum(r["last_cost"] is not None and r["last_cost"] <= 100
                                                         for r in at_entry),
                               first_cost_missing_later_above=sum(r["baseline"] is None and passes_last(r) for r in part),
                               first_at_or_below_later_above=sum(r["baseline"] is not None and r["baseline"] <= 100 and
                                                                 passes_last(r) for r in part),
                               first_above_last_missing=sum(r["last_cost"] is None for r in at_entry)))
    save(OUT / "trends.csv", series)


def passes_last(r):
    return (r["last_cost"] or 0) > 100


def followup(row, base):
    """Compare two independently observed timing conventions conditional on a final label."""
    first, last = mo(row["date"]), mo(row["last"])
    if row["final"] == "Unlinked":
        return "unlinked", None, None
    stages = log(base / f"ab{row['id']}.html")
    terminal = [(m, s) for m, s in stages if s in STATES[2:4]]
    if not stages or stages[0] != (first, row["entry"]):
        return "entry conflict", None, None
    if row["final"] in STATES[:2]:
        if row["gap"] or terminal or last < mo(END) or stages[-1][1] != row["final"]:
            return "active conflict", None, None
        return "active", None, None
    if len(terminal) != 1 or stages[-1] != terminal[0] or terminal[0][1] != row["final"]:
        return "label conflict", None, None
    m = terminal[0][0]
    require(m >= first, "pre-entry terminal event")
    flag = {0: "same month", 1: "next month"}.get(m - last, "timing conflict")
    return ("timing conflict" if row["gap"] else flag), m, last + 1


def timelines(cohort, base):
    outcomes = defaultdict(Counter)
    classes = Counter()
    years = Counter()
    for r in cohort:
        flag, logged, following = followup(r, base)
        classes[(flag, r["final"])] += 1
        for design in ("agreed", "log", "next", "qualified"):
            t = following if design == "next" else logged
            if design in ("agreed", "qualified") and flag == "timing conflict":
                t = None
            # Additional exclusions identified when inspecting descriptions and linked records.
            if design == "qualified" and r["id"] in {10578, 4272, 10968}:
                t = None
            if t is not None and t <= mo(END):
                years[design, iso(t)[:4], r["final"]] += 1
            for horizon in (12, 24, 36, 48, 60):
                start = mo(r["date"])
                if start + horizon > mo(END):
                    continue
                if flag == "active" or (t is not None and t - start > horizon):
                    outcome = "active"
                elif t is None:
                    outcome = "unknown"
                else:
                    outcome = ("early_" if t - start <= 12 else "later_") + r["final"].lower()
                strata = ["all"]
                if horizon in (36, 48):
                    strata.extend(["2017-19" if r["date"] < "2020" else ("2020-23" if horizon == 36 else "2020-22"),
                                   "power" if r["sector"] == "Power" else "other",
                                   *[f"above_{c}" for c in CUTS[1:] if r["baseline"] > c]])
                for stratum in strata:
                    outcomes[design, stratum, horizon][outcome] += 1
    events = [dict(design=k[0], stratum=k[1], months=k[2], total=sum(c.values()),
                   **{j:c[j] for j in ("early_cancelled", "early_completed", "later_cancelled",
                                        "later_completed", "active", "unknown")})
              for k,c in sorted(outcomes.items())]
    save(OUT / "horizon.csv", events)
    save(OUT / "history-flags.csv", (dict(check=k[0], last_stage=k[1], count=n)
                                     for k,n in sorted(classes.items())))
    save(OUT / "calendar.csv", (dict(method=how, year=y, cancelled=years[how,str(y),"Cancelled"],
                                     completed=years[how,str(y),"Completed"])
                               for how in ("agreed", "log", "next", "qualified") for y in range(2017,2027)))


def main(base):
    records = load(base, True)
    draw(records)
    new = [r for r in records if not r["pre"]]
    carry = [r for r in records if r["pre"] and r["last"] >= START.isoformat()]
    screening(new, "new")
    screening(carry, "carry")
    proposals = [r for r in new if r["sector"] in BROAD and r["entry"] == "Proposed"]
    trend(proposals)
    timelines([r for r in proposals if passes(r)], base)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
