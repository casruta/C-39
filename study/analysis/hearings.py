"""Post-hoc process comparison. Notice type is not a pre-intervention control variable."""
from datetime import date
from statistics import median
from common import INPUTS, RESULTS, SOURCES, fmt, group, index, percent, read_csv, require, save
from rulings import days

IN = INPUTS / "auc"
OUT = RESULTS / "auc"


def clock(value):
    return fmt(median(value),1) if value else ""


def main():
    decisions = read_csv(OUT / "rulings.csv")
    hearings = group(read_csv(IN / "hearing-index.csv"), "initial_file")
    notes = index(read_csv(SOURCES / "auc/date-review.csv"),"document")
    for row in read_csv(IN / "hearing-index.csv") + read_csv(IN / "notices.csv"):
        if row["date_basis"] == "index only":
            d = row.get("notice",row.get("document"))
            require(notes.pop(d)["index_date"] == row["date"], d)
    require(not notes, "unmatched date verification")
    cases = []
    for r in decisions:
        key = r["initial_file"]
        h = hearings.get(key, [])
        h1 = h[0]["date"] if h else ""
        start = min(x for x in (h1,r["notice"]) if x) if h1 or r["notice"] else ""
        issue = r["issued"]
        require(not h1 or not r["notice"] or h1 >= r["notice"], key)
        if h:
            require(h[0]["sequence"] == "1" and "cancellation" not in h[0]["description"].lower(), key)
        cases.append(dict(initial_file=key, request=r["organized"], decision=r["outcome"],
                          application_notice=r["notice"], hearing_notices=len(h), first_hearing_notice=h1,
                          issuance=issue, first_public_notice_days=days(start,issue)[0],
                          application_notice_days=days(r["notice"],issue)[0],
                          before_hearing_notice_days=days(r["notice"],h1)[0] if h1 else "",
                          hearing_notice_days=days(h1,issue)[0],
                          hearing_date_conflict=int(key=="29372")))
    save(OUT/"notice-sequence.csv", cases)
    results = []
    for name, subset in [
        ("all", cases),
        ("hearing notice", [r for r in cases if r["hearing_notices"]]),
        ("both notice types", [r for r in cases if r["hearing_notices"] and r["application_notice"]]),
        ("hearing notice excluding year conflict", [r for r in cases if r["hearing_notices"] and
                                                  not r["hearing_date_conflict"]]),
        ("no hearing notice identified", [r for r in cases if not r["hearing_notices"]]),
    ]:
        for k in ("yes","no","unclear"):
            rs = [r for r in subset if r["request"]==k]
            result = dict(group=name,request=k,n=len(rs),refused=sum(r["decision"]=="refusal" for r in rs),
                          hearing_notice=sum(bool(r["hearing_notices"]) for r in rs))
            for col in ("first_public_notice","application_notice","before_hearing_notice","hearing_notice"):
                values = [r[col+"_days"] for r in rs if r[col+"_days"] != ""]
                result[col+"_n"] = len(values)
                result[col+"_median_days"] = clock(values)
            results.append(result)
    save(OUT/"notice-splits.csv", results)


if __name__ == "__main__":
    main()
