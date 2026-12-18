"""Fixed-horizon status bounds. No imputation of proposals, opponents or losses."""
from common import CUTS, INPUTS, RESULTS, group, index, read_csv, require, save, percent

BASE = INPUTS / "alberta"
OUT = RESULTS / "alberta"
COUNTS = ("proposed", "under_construction", "completed", "cancelled", "unlinked")


def screens():
    cover = read_csv(BASE / "coverage.csv")
    links = {r["metric"]:int(r["count"]) for r in read_csv(BASE / "linkage.csv")}
    require(sum(int(r["rows"]) for r in cover) == links["history_rows"], "coverage")
    require(sum(int(r["with_key"]) for r in cover) == links["keyed_rows"], "keys")
    require(links["11_year_ids"] - links["feed_only"] == links["history_ids"] - links["history_only"],
            "link total")
    screens = read_csv(BASE / "screen-new.csv")
    for group_name in ("new", "carry"):
        data = read_csv(BASE / f"screen-{group_name}.csv")
        for key, part in group(data, "scope", "entry", "basis").items():
            require([int(r["gt_m"]) for r in part] == list(CUTS), key)
            maximum = int(part[0]["total"]) - int(part[0]["missing"])
            for row in part:
                n = int(row["above"])
                require(n == sum(int(row[c]) for c in COUNTS), key)
                require(n + int(row["at_boundary"]) <= maximum, key)
                maximum = n
    trends = read_csv(BASE / "trends.csv")
    base = next(r for r in screens if (r["scope"], r["entry"], r["gt_m"], r["basis"])
                == ("broad", "Proposed", "100", "first"))
    out = []
    for dim, part in group(trends, "dimension").items():
        for col,new in [("records", "total"), ("missing","missing"), ("exactly_100","at_boundary"),
                        ("above_100","above")] + [(c,c) for c in COUNTS]:
            require(sum(int(r[col]) for r in part) == int(base[new]), f"{dim} {col}")
        for row in part:
            n, miss, included = (int(row[k]) for k in ("records","missing","above_100"))
            out.append(dict(dimension=dim, level=row["value"], candidates=n, missing_cost=miss,
                            missing_pct=percent(miss,n), known_gt_100=included, possible_gt_100=included+miss,
                            recorded_cancelled=row["cancelled"], recorded_completed=row["completed"],
                            unlinked=row["unlinked"]))
    save(OUT / "coverage.csv", out)
    selected = []
    for r in screens:
        if r["entry"] != "Proposed":
            continue
        n, m = int(r["above"]), int(r["missing"])
        selected.append(dict(scope=r["scope"], basis=r["basis"], strict_gt_m=r["gt_m"], eligible_known=n,
                             at_most_including_missing=n+m, missing=m, **{c:int(r[c]) for c in COUNTS}))
    save(OUT / "thresholds.csv", selected)
    right = next(r for r in screens if r["basis"] == "last" and r["scope"] == "broad" and
                 r["entry"] == "Proposed" and r["gt_m"] == "100")
    movers = {k:sum(int(r[k]) for r in trends if r["dimension"] == "year") for k in
              ("entered_above_now_below","first_cost_missing_later_above",
               "first_at_or_below_later_above","first_above_last_missing")}
    require(int(base["above"]) - movers["entered_above_now_below"] - movers["first_above_last_missing"] +
            movers["first_cost_missing_later_above"] + movers["first_at_or_below_later_above"] == int(right["above"]),
            "threshold movements")
    save(OUT / "movement.csv", [dict(initial=base["above"], last=right["above"], **movers)])


def horizons():
    rows = read_csv(BASE / "horizon.csv")
    summaries = []
    for r in rows:
        event = {k:int(v) for k,v in r.items() if k not in ("design","stratum","months","total")}
        n = int(r["total"])
        require(sum(event.values()) == n and min(event.values()) >= 0, "event identity")
        if int(r["months"]) == 12:
            require(event["later_cancelled"] == event["later_completed"] == 0, "early status")
        for origin in [0, 12]:
            if origin == int(r["months"]):
                continue
            early = event["early_cancelled"] + event["early_completed"] if origin else 0
            denominator = n - early
            require(denominator >= 0, "risk set")
            c = event["later_cancelled"] + (0 if origin else event["early_cancelled"])
            b = event["later_completed"] + (0 if origin else event["early_completed"])
            u = event["unknown"]
            summaries.append(dict(method=r["design"], stratum=r["stratum"], from_month=origin,
                                  through_month=r["months"], calendar_eligible=n, known_early_exits_removed=early,
                                  denominator=denominator, cancelled=c, completed=b,
                                  no_terminal_label=event["active"], unresolved=u,
                                  lower_pct=percent(c,denominator), upper_pct=percent(c+u,denominator)))
    for (design, months), selected in group(rows, "design", "months").items():
        if months not in ("36","48"):
            continue
        main = next(r for r in selected if r["stratum"] == "all")
        for pair in [("2017-19", "2020-23" if months == "36" else "2020-22"), ("power", "other")]:
            for k in event.keys() | {"total"}:
                require(sum(int(r[k]) for r in selected if r["stratum"] in pair) == int(main[k]), k)
    save(OUT / "bounds.csv", summaries)
    flags = read_csv(BASE / "history-flags.csv")
    main = read_csv(BASE / "screen-new.csv")[0]
    require(sum(int(r["count"]) for r in flags) == int(main["above"]), "timeline accounting")
    calendar = read_csv(BASE / "calendar.csv")
    for status in ("cancelled", "completed"):
        valid = sum(int(r["count"]) for r in flags if r["last_stage"].lower() == status
                    and r["check"] in ("next month", "same month"))
        require(sum(int(r[status]) for r in calendar if r["method"] == "agreed") == valid, status)


if __name__ == "__main__":
    screens()
    horizons()
