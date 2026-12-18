"""National resource inventory accounting, retaining each report's own vintage."""
from common import CUTS, D, INPUTS, RESULTS, SOURCES, fmt, group, index, percent, read_csv, require, save

OUT = RESULTS / "national"
BASE = INPUTS / "national"
PRICE = index(read_csv(BASE / "prices.csv"), "year")


def constant_2025(amount, year, basis):
    if amount in (None, "") or str(year) not in PRICE:
        return None
    return D(str(amount)) * D(PRICE["2025"][basis]) / D(PRICE[str(year)][basis])


def accounting():
    data = read_csv(SOURCES / "national" / "annual.csv")
    require([int(r["vintage"]) for r in data] == list(range(2015, 2026)), "missing update")
    completed = []
    for old, row in zip(data, data[1:]):
        year = int(row["vintage"])
        if not row["adds"]:
            require(year == 2025, "unexpected unavailable flow")
            continue
        gross = int(old["active"]) + int(row["adds"])
        exits = sum(int(row[k]) for k in ("completed", "interrupted", "removed"))
        require(gross - exits == int(row["active"]), f"stock difference {year}")
        prior_bn = D(row["prior_bn_in_vintage"])
        implied = prior_bn + D(row["added_bn"]) - sum(D(row[k]) for k in
                                                   ("completed_bn", "interrupted_bn", "removed_bn"))
        revised = D(row["active_bn"]) - implied
        extra = {f"interrupted_{b}_2025_bn": fmt(constant_2025(row["interrupted_bn"], year, b), 3)
                 for b in ("cpi", "gfcf")}
        completed.append(dict(vintage=year, boundary=int(year == 2016),
                              prior_n=old["active"], added=row["adds"], completed=row["completed"],
                              interrupted=row["interrupted"], other_removals=row["removed"],
                              active=gross - exits, interrupted_reported_bn=row["interrupted_bn"],
                              **extra, prior_restatement_bn=fmt(prior_bn - D(old["active_bn"]), 3),
                              unallocated_change_bn=fmt(revised, 3), wording=row["interrupt_scope"]))
    save(OUT / "balance.csv", completed)
    bands = []
    for start, end in ((2017, 2020), (2021, 2024)):
        rows = [r for r in completed if start <= r["vintage"] <= end]
        sums = {k: sum(int(r[k]) for r in rows) for k in ("added", "completed", "interrupted", "other_removals")}
        bands.append(dict(first=start, last=end, **sums, opening=rows[0]["prior_n"], closing=rows[-1]["active"],
                          includes_holds=int(start >= 2021)))
    save(OUT / "updates.csv", bands)


def thresholds():
    rows = read_csv(BASE / "mpistock.csv")
    groups = group(rows, "dimension", "strict_gt_million")
    derived = []
    overall = {}
    for d in (0,) + CUTS:
        overall[d], = groups["all", str(d)]
    for (dim, cut), subset in sorted(groups.items()):
        t = int(cut)
        require(sum(int(r["records"]) for r in subset) == int(overall[t]["records"]), (dim, t))
        require(sum(D(r["value_million"]) for r in subset) == D(overall[t]["value_million"]), (dim, t))
        require(sum(int(r["at_boundary"]) for r in subset) == int(overall[t]["at_boundary"]), (dim, t))
    for (dim, label), subset in sorted(group(rows, "dimension", "level").items()):
        subset.sort(key=lambda r: int(r["strict_gt_million"]))
        require([int(r["strict_gt_million"]) for r in subset] == [0, *CUTS], "missing cut")
        for prev, row in zip(subset, subset[1:]):
            n, val = int(row["records"]), D(row["value_million"])
            require(n + int(row["at_boundary"]) <= int(prev["records"]) and
                    val <= D(prev["value_million"]), "non-nested screen")
            derived.append(dict(dimension=dim, level=label, strict_gt_million=row["strict_gt_million"],
                                base_records=subset[0]["records"], above=n, at_boundary=row["at_boundary"],
                                percent_records=percent(n, int(subset[0]["records"])),
                                above_bn=fmt(val / 1000, 3),
                                percent_value=percent(val, D(subset[0]["value_million"]))))
    save(OUT / "thresholds.csv", derived)
    pairs = read_csv(BASE / "mpipairs.csv")
    summary = []
    for movement, subset in sorted(group(pairs, "movement").items()):
        m = {k: sum(int(r[k]) for r in subset) for k in
             ("records", "paired", "higher", "lower", "crossed_up", "crossed_down")}
        stock = [r for r in rows if r["dimension"] == "movement" and r["level"] == movement and
                 r["strict_gt_million"] == "0"][0]
        require(m["records"] == int(stock["records"]), "prior status mismatch")
        require(m["paired"] in (0, m["records"]), "partial pairing")
        old = sum(D(r["paired_prior_m"]) for r in subset)
        new = sum(D(r["paired_current_m"]) for r in subset)
        if m["paired"]:
            require(new == D(stock["value_million"]), "current total mismatch")
        change = fmt((new - old) / 1000, 3) if m["paired"] else ""
        summary.append(dict(movement=movement, **m, current_bn=fmt(D(stock["value_million"]) / 1000, 3),
                            paired_revision_bn=change))
    save(OUT / "changes.csv", summary)


if __name__ == "__main__":
    accounting()
    thresholds()
