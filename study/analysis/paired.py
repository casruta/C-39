"""Compare prior judgements with masked recoding. These items are deliberately clustered."""
from collections import Counter
from common import D, REVIEW, RESULTS, fmt, group, index, percent, read_csv, require, save

OUT=RESULTS/"review"
GRADES=["direct","substantial","contributory","none","uncertain","unassessed"]
YES=set(GRADES[:3])


def statistics(label, pairs, categories):
    n=len(pairs)
    cross=Counter(pairs)
    first=Counter(x for x,_ in pairs)
    second=Counter(x for _,x in pairs)
    require(set(first)|set(second) <= set(categories),label)
    same=sum(x==y for x,y in pairs)
    expected=sum(first[c]*second[c] for c in categories)
    kappa=D(same*n-expected)/(n*n-expected) if n*n!=expected else None
    cells=[dict(test=label,first=x,second=y,items=cross[x,y]) for x in categories for y in categories]
    metrics=[]
    for x in categories:
        a=cross[x,x]
        b=first[x]-a
        c=second[x]-a
        d=n-a-b-c
        metrics.append(dict(test=label,category=x,both=a,first_only=b,second_only=c,neither=d,
                            positive_agreement_pct=percent(2*a,2*a+b+c),
                            negative_agreement_pct=percent(2*d,2*d+b+c)))
    return (dict(test=label,n=n,exact=same,observed_pct=percent(same,n),
                 expected_pct=percent(expected,n*n),kappa=fmt(kappa,3)),cells,metrics)


def legal():
    original=read_csv(REVIEW/"pairs/first.csv")
    ids=index(original,"item")
    questions=[]
    second=[]
    screens=[]
    for folder in ("law-1","law-2"):
        questions+=read_csv(REVIEW/folder/"review_items.csv")
        second+=read_csv(REVIEW/folder/"ratings.csv")
        screens+=read_csv(REVIEW/folder/"eligibility.csv")
    qa=index(questions,"item")
    ratings=index(second,"item")
    third=index(read_csv(REVIEW/"adjudication/resolutions.csv"),"item")
    disagreements={key for key,x in ids.items() if x["contribution"]!=ratings[key]["grade"]}
    require(qa.keys()==ids.keys()==ratings.keys() and len(ids)==68,"masked packet drift")
    require(third.keys()==disagreements,"resolution inventory differs")
    actions=read_csv(RESULTS/"cases/actions.csv")
    files=index(read_csv(RESULTS/"cases/cases.csv"),"project_id")
    evidence=index(read_csv(RESULTS/"cases/sources.csv"),"source_id")
    reviewed=[]
    for key,x in ids.items():
        y=ratings[key]; z=third.get(key,y)
        require(all(x[k]==qa[key][k] for k in ("project_id","actor","date","action","objective")),key)
        candidates=[r for r in actions if all(r[k]==x[k] for k in ("project_id","actor","date","action","objective"))]
        require(len(candidates)==1,key)
        cite=list(dict.fromkeys("|".join([x["sources"],y["sources"],z["sources"]]).split("|")))
        if key=="R1-24":
            cite.append("L021")
        require(set(cite)<=evidence.keys(),(key,cite))
        reviewed.append(dict(item=key,record_id=candidates[0]["record_id"],project_id=x["project_id"],
               actor=x["actor"],actor_class=x["actor_class"],date=x["date"],objective=x["objective"],
               first=x["contribution"],second=y["grade"],initial_agreement=int(key not in disagreements),
               scope=z["scope"],reviewed_grade=z["grade"],resolution="third reading" if key in third else "agreed",
               reason=z["reason"],sources="|".join(cite)))
    save(OUT/"actions.csv",reviewed)
    ss=index(screens,"project_id")
    first=index(read_csv(REVIEW/"pairs/first-screens.csv"),"project_id")
    require(first.keys()==ss.keys() and len(ss)==24,"screen coverage")
    early=[]
    for pid,x in first.items():
        early.append(dict(project_id=pid,first=x["screen"],second=ss[pid]["screen"],
                          retained=files[pid]["screen"],reason=files[pid]["screen_reason"]))
    save(OUT/"eligibility.csv",early)
    full=[(x["first"],x["second"]) for x in reviewed]
    tests=[("six grades",full,GRADES),
           ("documented change",[(int(a in YES),int(b in YES)) for a,b in full],[1,0]),
           ("in-period actions",[(x["contribution"],ratings[x["item"]]["grade"]) for x in original
                             if x["administration"] in ("Trudeau","Carney")],GRADES),
           ("eligibility",[(x["first"],x["second"]) for x in early],["eligible","indeterminate","context","excluded"])]
    summary,cells,details=[],[],[]
    for name, pairs, cats in tests:
        row,c,d=statistics(name,pairs,cats)
        summary.append(row); cells.extend(c); details.extend(d)
    save(OUT/"summary.csv",summary)
    save(OUT/"confusion.csv",cells)
    save(OUT/"agreement-by-class.csv",details)
    print(f"{len(reviewed)} reviewed actions on {len(group(reviewed,'project_id'))} project files")


def support():
    packet=REVIEW/"support"
    initial=index(read_csv(packet/"first.csv"),"record_id")
    second=index(read_csv(packet/"ratings.csv"),"record_id")
    require(initial.keys()==second.keys() and len(initial)==41,"support packet")
    sources=index(read_csv(packet/"extracts.csv"),"source_id")
    cases=index(read_csv(RESULTS/"cases/cases.csv"),"project_id")
    actions=read_csv(RESULTS/"cases/actions.csv")
    checked=[]
    for k,x in initial.items():
        y=second[k]
        require(cases[x["project_id"]]["selection"]=="lead" and set(y["sources"].split("|"))<=sources.keys(),k)
        candidates=[z for z in actions if all(x[field]==z[field] for field in ("actor","date","project_id"))
                    and set(x["sources"].split("|"))<=set(z["sources"].split("|"))]
        require(len(candidates)==1,(k,candidates))
        current=candidates[0]
        conflict=bool(set(x["sources"].split("|"))&{"D485","B011","B012","B016"})
        project=y["scope"]=="project"
        organization=project and not conflict and y["voice"]=="institutional"
        checked.append(dict(project_id=x["project_id"],record_id=current["record_id"],old_id=k,
                            actor_class=x["actor_class"],actor=x["actor"],date=x["date"],
                            first_stance=x["stance"],current_stance=current["stance"],scope=y["scope"],
                            voice=y["voice"],condition=y["condition"],conflicting_account=int(conflict),
                            clear_institutional=int(organization),reason=y["reason"],sources=current["sources"]))
    # Explicit supplements keep the masked packet frozen and independently reproducible.
    for y in read_csv(packet/"additional.csv"):
        entries=[z for z in actions if y["anchor"] in z["sources"].split("|") and z["actor"]==y["actor"]]
        require(len(entries)==1,y)
        z=entries[0]
        require(z["stance"] in {"support","conditional_support"} and z["actor_class"]=="labour",z)
        checked.append(dict(project_id=z["project_id"],record_id=z["record_id"],old_id="",
                     actor_class=z["actor_class"],actor=z["actor"],date=z["date"],
                     first_stance=z["stance"],current_stance=z["stance"],scope=y["scope"],
                     voice=y["voice"],condition=y["condition"],conflicting_account=0,
                     clear_institutional=int(y["scope"]=="project" and y["voice"]=="institutional"),
                     reason=y["reason"],sources=z["sources"]))
    index(checked,"record_id")
    save(OUT/"support-scope.csv",checked)
    rows=[]
    for name, predicate in [
            ("initial candidates",lambda x:bool(x["old_id"])),
            ("all candidates with supplements",lambda x:True),
            ("project including attributed and individual accounts",lambda x:x["scope"]=="project"),
            ("project excluding conflicting accounts",lambda x:x["scope"]=="project" and not x["conflicting_account"]),
            ("institutional project",lambda x:x["clear_institutional"]),
            ("institutional excluding explicit conditions",lambda x:x["clear_institutional"] and x["condition"]=="no"),
            ("institutional excluding equity partners",lambda x:x["clear_institutional"] and
                not x["actor"].startswith(("Natural Law Energy","Aboriginal Equity Partners")))]:
        for label in ("Indigenous","labour","both classes"):
            subset=[x for x in checked if (label=="both classes" or x["actor_class"]==label) and predicate(x)]
            pids=sorted({x["project_id"] for x in subset})
            rows.append(dict(scope=name,actor_class=label,actions=len(subset),files=len(pids),lead_files=17,
                             dated_or_documented_by_pct=percent(len(pids),17),ids="|".join(pids)))
    save(OUT/"support-summary.csv",rows)


if __name__=="__main__":
    legal()
    support()
