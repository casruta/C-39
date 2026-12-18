"""Map reviewed requests to common decisions. Keep financial association at the file level."""
from collections import Counter
from common import ROOT, RESULTS, REVIEW, D, fmt, read_csv, save, require, group, index, percent, period

C=RESULTS/"cases"
R=RESULTS/"review"
OUT=RESULTS/"decisions"
CLASSES=["Indigenous","environmental","labour"]
EXCLUDED={"R1-10":"2015-05-08","R1-22":"2015-05","R1-29":"2015-04-20"}
QUALIFY={"direct","substantial"}


def linked():
    act=index(read_csv(R/"actions.csv"),"item")
    raw=index(read_csv(C/"actions.csv"),"record_id")
    keys=read_csv(ROOT/"data/design/decision-links.csv")
    events=index(read_csv(C/"events.csv"),"record_id")
    files=index(read_csv(C/"cases.csv"),"project_id")
    seen=set()
    log,links=[],[]
    index(keys,"event_id")
    for k in keys:
        e=events[k["event_id"]]
        p=k["project_id"]
        require(e["project_id"]==p and e["administration"] in {"Carney","Trudeau"},k)
        items=k["items"].split("|")
        a=[act[j] for j in items]
        require(all(r["project_id"]==p and r["reviewed_grade"] in QUALIFY for r in a),k)
        require(not seen.intersection(items),items)
        seen.update(items)
        associated=[]
        for r in a:
            rr=raw[r["record_id"]]
            row=dict(item=r["item"],project_id=p,event_id=k["event_id"],decision=k["decision"],
                     decision_date=e["date"],actor_class=r["actor_class"],actor_record=r["actor"],
                     position=rr["stance"],action_date=rr["date"],grade=r["reviewed_grade"],
                     reviewed_scope=r["scope"],first_and_second_agree=r["initial_agreement"],
                     authority=k["authority"],treatment=k["treatment"],record_id=rr["record_id"],
                     sources=r["sources"])
            associated.append(row)
        links.extend(associated)
        log.append(dict(**k,date=e["date"],period=e["administration"],case_status=files[p]["case_status"],
                        distinct_action_records=len(a),classes="|".join(sorted(set(x["actor_class"] for x in a))),
                        grades="|".join(sorted(set(x["reviewed_grade"] for x in a))),
                        ruling=e["event"],sources=e["sources"]))
    require(seen|EXCLUDED.keys()=={item for item,y in act.items() if y["reviewed_grade"] in QUALIFY},seen)
    require(all(period(x)=="pre-period" for x in EXCLUDED.values()),"exclusions")
    log.sort(key=lambda r:r["date"])
    links.sort(key=lambda r:(r["decision_date"],r["item"]))
    save(OUT/"decisions.csv",log)
    save(OUT/"participants.csv",links)
    sel=[]
    for name, test in [
        ("all reviewed",lambda x:True),
        ("Canadian authorities or sponsor",lambda x:x["authority"]=="Canada"),
        ("scope resolved",lambda x:x["treatment"]=="qualified"),
        ("initial agreement only",lambda x:x["first_and_second_agree"]=="1"),
        ("direct only",lambda x:x["grade"]=="direct"),
        ("adverse position",lambda x:x["position"] in ("opposition","objection")),
        ("adverse position in period",lambda x:x["position"] in ("opposition","objection")
            and period(x["action_date"]) in ("Carney","Trudeau")),
        ("adverse in period Canadian scope resolved",lambda x:x["position"] in ("opposition","objection")
            and period(x["action_date"]) in ("Carney","Trudeau") and x["authority"]=="Canada"
            and x["treatment"]=="qualified"),
        ("adverse Canadian resolved and strict capital",lambda x:x["position"] in ("opposition","objection")
            and period(x["action_date"]) in ("Carney","Trudeau") and x["authority"]=="Canada"
            and x["treatment"]=="qualified" and files[x["project_id"]]["screen"]=="eligible"),
        ("strict capital screen",lambda x:files[x["project_id"]]["screen"]=="eligible"),
        ("excluding Mary River",lambda x:x["project_id"]!="MR2")]:
        for label in ["union of classes", *CLASSES]:
            y=[x for x in links if test(x) and (x["actor_class"]==label or label=="union of classes")]
            ev=set(r["event_id"] for r in y)
            ppl=set((r["event_id"],r["actor_record"]) for r in y)
            projects=sorted(set(r["project_id"] for r in y))
            sel.append(dict(test=name,actor_class=label,action_records=len(y),actor_label_decision_pairs=len(ppl),
                            decisions=len(ev),files=len(projects),file_ids="|".join(projects)))
    save(OUT/"sensitivity.csv",sel)
    # No actor dollar sums. Membership can overlap across applications, stages and labels.
    vals=index(read_csv(C/"capital.csv"),"project_id")
    associations=[]
    for actor, acts in sorted(group(links,"actor_record").items()):
        for pid,fil in group(acts,"project_id").items():
            val=vals.get(pid,{})
            associations.append(dict(as_recorded=actor,actor_class=fil[0]["actor_class"],project_id=pid,
                decisions=len({x["event_id"] for x in fil}),items="|".join(x["item"] for x in fil),
                domestic_cost_basis=val.get("tier","unavailable"),nominal_low_m=val.get("nominal_low_m",""),
                nominal_high_m=val.get("nominal_high_m",""),cost_sources=val.get("source_key",""),
                attributable_gdp="unidentified"))
    save(OUT/"by-label-and-file.csv",associations)
    return log


def coverage(log):
    cases=read_csv(C/"cases.csv")
    byproject=group(log,"project_id")
    rows=[]
    for category in ["province","sector","kind","case_status","cohort"]:
        sections={}
        for x in cases:
            v=x[category]
            v="multi-region" if category=="province" and "|" in v else v
            sections.setdefault(v,[]).append(x)
        for name, subset in sorted(sections.items()):
            pids=sorted(x["project_id"] for x in subset)
            others=[p for p in pids if p in byproject]
            rows.append(dict(dimension=category,group=name,all_files=len(pids),
                  lead_files=sum(x["selection"]=="lead" for x in subset),
                  linked_files=len(others),linked_decisions=sum(len(byproject[p]) for p in others),
                  file_ids="|".join(pids),linked_ids="|".join(others)))
    save(OUT/"coverage.csv",rows)
    # Histories with verified changes are purposively selected. Keep project lists as well as counts.
    p=index(read_csv(C/"presence.csv"),"project_id")
    states=[]
    for flag in ("any_target_adverse","any_target_opposition","Indigenous_adverse",
                 "environmental_adverse","labour_adverse"):
        files=[r for r in cases if r["selection"]=="lead" and p[r["project_id"]][flag]=="1"]
        for cat in ("operating","sponsor stopped","regulator stopped","facility closure"):
            ids=sorted(r["project_id"] for r in files if r["case_status"]==cat)
            states.append(dict(marker=flag,outcome=cat,files=len(ids),selected=len(files),
                               share_pct=percent(len(ids),len(files)),ids="|".join(ids)))
    save(OUT/"selected-outcomes.csv",states)


if __name__=="__main__":
    coverage(linked())
