"""Reconcile six legal denominators to underlying case events and source identifiers."""
from common import REVIEW, RESULTS, index, read_csv, require, save

def check():
    root = REVIEW / "consultation"
    sources = index(read_csv(RESULTS / "cases/sources.csv"), "source_id")
    events = index([x for x in read_csv(RESULTS / "cases/events.csv") if x["axis"] == "judicial"], "record_id")
    screens = index(read_csv(root / "judicial-screen.csv"), "record_id")
    additional=read_csv(root / "supplementary-rulings.csv")
    alternate=index(additional,"citation")
    for key, event in events.items():
        if key in screens:
            continue
        r=alternate[" ".join(event["event"].split()[:3])]
        require(event["project_id"]==r["project_id"] and event["date"]==r["date"], (key,r))
        require(set(r["sources"].split("|")) <= sources.keys(), r)
        screens[key]=dict(record_id=key,project_id=r["project_id"],event_date=r["date"],screening=r["inclusion"],
            reason=r["outcome"],linked_citations=r["citation"],sources=r["sources"])
    require(screens.keys() == events.keys() and len(screens)==107, "Judicial screening needs an update")
    save(RESULTS/"review/judicial-events.csv",screens.values())
    for key, r in screens.items():
        e = events[key]
        require((r["project_id"], r["event_date"]) == (e["project_id"], e["date"]), key)
        require(set(r["sources"].split("|")) <= sources.keys(), key)
    judgments = read_csv(root / "rulings.csv")
    index(judgments, "citation")
    require(len(judgments) == 16, "Ruling inventory")
    for r in judgments:
        require(set(r["sources"].split("|")) <= sources.keys(), r)
        if r["inclusion"] in {"core", "agreement", "expanded"}:
            require(events[r["event_id"]]["project_id"] == r["project_id"], r)
    rows = []
    for a, b, choices in [
        ("four direct", "four and agreement", {"core"}),
        ("captured direct", "captured and agreement", {"core", "expanded"}),
        ("extra permit", "extra permit and agreement", {"core", "expanded", "additional_reasons"})
    ]:
        for scope, keep in ((a, choices), (b, choices | {"agreement"})):
            inc = [r for r in judgments if r["inclusion"] in keep]
            adverse = [r for r in inc if r["adverse_authorization"] == "yes"]
            require(all(r["consultation"] in {"defect", "upheld"} for r in inc), scope)
            rows.append(dict(scope=scope,
                 adverse_with_defect=sum(r["consultation"]=="defect" for r in adverse),
                 adverse_authorizations=len(adverse),
                 consultation_defects=sum(r["consultation"]=="defect" for r in inc),
                 consultation_decisions=len(inc), distinct_challenges=len({r["challenge_id"] for r in inc}),
                 distinct_decisions=len({r["citation"] for r in inc})))
    require(read_csv(root / "counts.csv") == [{k:str(v) for k,v in r.items()} for r in rows], "check counts")
    for scenario in read_csv(root / "supplementary-counts.csv"):
        keep={"core","additional_final"}
        if scenario["scope"]!="four_files":
            keep.add("expanded")
        if scenario["scope"].endswith("plus_permits"):
            keep.add("additional_reasons")
        if scenario["consultation_scope"]=="with_agreement":
            keep.add("agreement")
        if scenario["unit"]=="court_decision":
            keep.add("additional_lower")
        incl=[r for r in judgments+additional if r["inclusion"] in keep]
        consulted=[r for r in incl if r["consultation"] in {"defect","upheld"}]
        require([r["citation"] for r in consulted]==scenario["consultation_citations"].split("|"),scenario)
        strict=[r for r in incl if r["adverse_authorization"]=="yes"]
        partial=[r for r in incl if r["adverse_authorization"]=="partial"]
        counts=dict(consultation_decisions=len(consulted),consultation_defects=sum(r["consultation"]=="defect" for r in consulted),
                    adverse_with_defect=sum(r["consultation"]=="defect" for r in strict),adverse_findings=len(strict),
                    adverse_including_partial=len(strict)+len(partial),
                    adverse_including_partial_by_instrument=len(strict)+len({r["scope"] for r in partial}))
        require(all(int(scenario[k])==v for k,v in counts.items()), (scenario,counts))
    print(f"{len(screens)} judicial events accounted for. Eighteen court counts reproduced.")

if __name__ == "__main__":
    check()
