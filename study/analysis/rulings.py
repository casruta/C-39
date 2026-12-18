"""Reconcile two readings and summarize initial rulings, response mechanisms and clocks."""
from datetime import date
from statistics import median
from collections import Counter

from common import (CUTS, INPUTS, RESULTS, REVIEW, SOURCES, D, fmt, group, index,
                    read_csv, save, percent, require, period)

IN = INPUTS / "auc"
OUT = RESULTS / "auc"
S = SOURCES / "auc"
SECOND = REVIEW / "auc-independent"
OUTCOMES = ("approval","partial","refusal")
VARIABLES = ("outcome","organized","target","concern")
PAUSE_START = date(2023, 8, 3)
PAUSE_END = date(2024, 3, 1)   # exclusive
# Narrow sensitivity excludes expert-only requests, joint household, generally supportive
# municipality and the file with compliance terms / an applicant commitment.
EDGE = {"29312","28866","28302","27582"}


def agree(first, second, valid):
    overrides = {(r["decision"],r["variable"]):r for r in read_csv(REVIEW / "auc-rulings.csv")}
    require(len(overrides) == len(read_csv(REVIEW / "auc-rulings.csv")), "duplicate reconciliation")
    counts, consensus = [], {}
    for d in valid:
        consensus[d] = {}
        for var in VARIABLES:
            a = first[d][var]
            b = second[d]["any_concern" if var == "concern" else var]
            if a == b:
                final = a
            else:
                require((d, var) in overrides, f"unresolved discrepancy {d} {var}")
                final = overrides.pop((d,var))["resolved"]
            require(final in (OUTCOMES if var=="outcome" else ("yes","no","unclear")), var)
            consensus[d][var] = final
            counts.append(dict(decision=d, variable=var, first=a, second=b, result=final,
                               agreed=int(a==b)))
    require(not overrides, "stale adjudication")
    save(OUT / "adjudication.csv", counts)
    summary = []
    for var, part in group(counts, "variable").items():
        n = len(part)
        observed = sum(r["agreed"] for r in part)
        f, s = [Counter(r[k] for r in part) for k in ("first","second")]
        expected_pairs = sum(v*s[k] for k,v in f.items())
        kappa = D(n*observed - expected_pairs) / (n*n-expected_pairs) if n*n != expected_pairs else None
        summary.append(dict(field=var, records=n, agree=observed, disagreements=n-observed,
                            agreement_pct=percent(observed,n), kappa_unweighted=fmt(kappa,3)))
    save(OUT / "agreement.csv", summary)
    return consensus


def days(start, end):
    if not start:
        return "", ""
    a,b = [date.fromisoformat(x) for x in (start,end)]
    require(b>=a, f"reversed clock {start} {end}")
    span = (b-a).days
    overlap = max(0, (min(b,PAUSE_END)-max(a,PAUSE_START)).days)
    return span, overlap


def combine():
    first = index(read_csv(REVIEW / "auc-first.csv"),"decision")
    second = index(read_csv(SECOND / "sealed.csv"),"decision")
    titles = index(read_csv(IN / "titles.csv"),"decision")
    title_check = index(read_csv(SECOND / "screening.csv"),"decision")
    require(titles.keys() == title_check.keys() and first.keys()==second.keys(), "different screening sets")
    for key,r in titles.items():
        require((r["scope"] in OUTCOMES) == (title_check[key]["include"]=="yes"), key)
        require(r["issued"] == title_check[key]["when"] and r["report"].split("/")[-1] == title_check[key]["source"], key)
    valid = [d for d in first if first[d]["outcome"] in OUTCOMES]
    require(valid == [d for d in first if second[d]["include"]=="yes"], "different include rules")
    consensus = agree(first, second, valid)
    notices = index(read_csv(IN / "notices.csv"),"initial_file")
    filed = index(read_csv(S / "process.csv"),"initial_file")
    matches = index(read_csv(IN / "matches.csv"),"initial_file")
    cross = index(read_csv(S / "match-review.csv"),"initial_file")
    require(set(cross) == set(matches) == {d[:5] for d in valid}, "missing registry check")
    cases = []
    for key in sorted(valid, key=lambda d:(titles[d]["issued"],d)):
        f,s,r = first[key],second[key],consensus[key]
        file = key[:5]
        require(s["issue_date"] == titles[key]["issued"], key)
        issue = s["issue_date"]
        app = s["application_date"]
        if file in filed and file!="28641":
            require(filed[file]["date"] == app, f"{key} application date")
        elapsed,pause = days(app,issue)
        require(str(elapsed) == s["elapsed_days"], f"{key} duration")
        n = notices.get(file,{})
        notice = n.get("date","")
        nt, np = days(notice,issue)
        if app and notice:
            require(app <= notice, "notice precedes application "+key)
        require(period(issue)==s["administration"],key)
        require(s["link_quote"] or s["direct_link"]!="yes",f"unanchored link {key}")
        if s["direct_link"] == "yes":
            require(r["organized"]=="yes", "no qualifying request")
        match = matches[file]
        hits = [n for n in CUTS if match[f"first_gt_{n}"]=="yes"]
        cases.append(dict(initial_file=file,decision=key, plant=f["plant"], issued=issue, year=issue[:4],
                          administration=period(issue), mw=f["mw"], **r, group_evidence=s["group"],
                          scope_candidate=match["first_gt_100"], highest_crossed_m=max(hits) if hits else "",
                          match=cross[file]["link"], registry_ids=cross[file]["registry_ids"],
                          last_stage=match["registry_status"], first_registry_month=match["first_seen"],
                          later_listing="" if not match["first_seen"] else int(match["first_seen"]>issue[:7]),
                          mechanism_reader2=s["direct_link"], mechanism_detail=s["link_type"],
                          date_origin=s["application_basis"], application=app,
                          application_days=elapsed, application_pause_days=pause, notice=notice,
                          notice_basis=n.get("date_basis",""), notice_days=nt, notice_pause_days=np,
                          revision=s["revision"], revision_type=s["revision_basis"],
                          request_locator=s["request_pinpoint"], outcome_locator=s["outcome_pinpoint"],
                          url=titles[key]["report"]))
    save(OUT / "rulings.csv", cases)
    return cases


def exposures(records):
    yield "organized", records, "organized"
    yield "target", records, "target"
    yield "any concern", records, "concern"
    yield "edge cases removed", [r for r in records if r["initial_file"] not in EDGE], "organized"
    yield "target direct only", [dict(r, direct="no" if r["initial_file"] in {"27486","29226"}
                                      else r["target"]) for r in records], "direct"
    for dim in ["year","administration"]:
        for label,part in sorted(group(records,dim).items()):
            yield f"{dim} {label}", part, "organized"
    yield "below 100 MW", [r for r in records if D(r["mw"])<100], "organized"
    yield "100 MW or more", [r for r in records if D(r["mw"])>=100], "organized"
    for label, links in [("aligned", ["aligned"]), ("including related versions", ["aligned","family"])]:
        for cut in CUTS:
            selected = [r for r in records if r["match"] in links and (r["highest_crossed_m"] or 0)>=cut]
            yield f"{label} above {cut}m", selected, "organized"
    for value in ("yes","no"):
        yield f"assign unclear to {value}", [dict(r, forced=value if r["organized"]=="unclear" else r["organized"])
                                             for r in records], "forced"


def outcomes(records):
    rows = []
    for name, cases, var in exposures(records):
        for request in ["yes","no","unclear"]:
            part = [r for r in cases if r[var] == request]
            counts = {j:sum(r["outcome"]==j for r in part) for j in OUTCOMES}
            require(sum(counts.values())==len(part), "exhaustive disposition")
            n = len(part)
            rows.append(dict(analysis=name, request=request, base=len(cases), rulings=n, **counts,
                             approval_pct=percent(counts["approval"],n), refusal_pct=percent(counts["refusal"],n),
                             partial_or_refusal_pct=percent(counts["partial"]+counts["refusal"],n)))
    save(OUT / "outcomes.csv", rows)
    sensitivity = []
    for name in ("organized","target","any concern","edge cases removed"):
        yes,no,unknown = [r for r in rows if r["analysis"]==name]
        def contrast(a,b):
            return 100*(D(a[0])/a[1]-D(b[0])/b[1])
        a,b = [(r["refusal"],r["rulings"]) for r in (yes,no)]
        possibilities = []
        for remove in (True,False):
            v = a if remove else b
            for event in (0,1):
                if v[0] < event or v[1]-v[0] < 1-event or v[1] < 2:
                    continue
                changed = (v[0]-event,v[1]-1)
                possibilities.append(contrast(changed,b) if remove else contrast(a,changed))
        sensitivity.append(dict(analysis=name, request_refused=a[0], request_n=a[1],
                                others_refused=b[0], others_n=b[1], unclear_n=unknown["rulings"],
                                raw_difference_pp=fmt(contrast(a,b)), delete_one_min_pp=fmt(min(possibilities)),
                                delete_one_max_pp=fmt(max(possibilities))))
    save(OUT / "one-ruling-sensitivity.csv",sensitivity)


def time_checks(records):
    summaries = []
    for start in ("notice","application"):
        for request in ["yes","no","unclear"]:
            arm = [r for r in records if r["organized"]==request]
            with_clock = [r for r in arm if r[start]]
            checks = {"all dated":with_clock,
                      "no pause overlap":[r for r in with_clock if not r[start+"_pause_days"]],
                      "overlaps pause":[r for r in with_clock if r[start+"_pause_days"]],
                      "approval":[r for r in with_clock if r["outcome"]=="approval"],
                      "below 100 MW":[r for r in with_clock if D(r["mw"])<100],
                      "100 MW or more":[r for r in with_clock if D(r["mw"])>=100],
                      "revision recorded":[r for r in with_clock if r["revision"]=="yes"],
                      "no revision identified":[r for r in with_clock if r["revision"]=="no"]}
            if start=="notice":
                checks["confirmed document"]=[r for r in with_clock if r["notice_basis"]=="index and PDF"]
            else:
                for category in ("submission","filing","registration"):
                    checks[category]=[r for r in with_clock if r["date_origin"]==category]
            for check,part in checks.items():
                t=[r[start+"_days"] for r in part]
                summaries.append(dict(clock=start, request=request, subset=check, original_arm=len(arm),
                                      any_date=len(with_clock), n=len(t), minimum=min(t, default=""),
                                      median_days=fmt(median(t),1) if t else "", maximum=max(t, default="")))
    save(OUT / "calendar-days.csv",summaries)


if __name__ == "__main__":
    records = combine()
    outcomes(records)
    time_checks(records)
