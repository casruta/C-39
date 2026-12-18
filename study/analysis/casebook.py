"""Integrate the purposive files. Observations are neither successes nor independent events."""
from __future__ import annotations
from collections import Counter, defaultdict
from datetime import date
import hashlib
import re
from urllib.parse import urlsplit
from common import (ROOT, RESULTS, RECORDS, AS_OF, INPUTS, CUTS, REVIEW, D, group, index, period,
                    fmt, norm, number, percent, read_csv, require, save)

TABLES = ("cases", "actions", "events", "measures", "searches", "sources")
LABELS = ("Indigenous","environmental","labour")
PHASES = ("Trudeau","Carney")
WINDOW = (*PHASES,"boundary","unknown","pre-period")
DESIGN = ROOT / "data" / "design"
OUT = RESULTS / "cases"
PREFIX = dict(actions="A",events="E",measures="M",searches="Q")
GROUPS = ("ABCDF","EGHK","IJ")
STANCES = ("opposition","objection","support","conditional_support","mixed","neutral","unknown")
GRADES = ("direct","substantial","contributory","uncertain","none","unassessed")


def identity(table, row):
    """Within-edition identifiers. A transcription change deliberately invalidates a match."""
    fields = [s for k,s in row.items() if k != "sources"]
    return PREFIX[table] + "-" + hashlib.sha256("\x1f".join(fields).encode()).hexdigest()[:12]


def check_day(value, asof=True):
    require(bool(re.fullmatch(r"\d{4}(?:-\d\d(?:-\d\d)?)?", value)), value)
    t = date.fromisoformat(value + {4:"-01-01",7:"-01",10:""}[len(value)])
    require(not asof or t<=AS_OF, f"event beyond observation date {value}")


def registry():
    content = defaultdict(list)
    for folder in sorted(RECORDS.iterdir()):
        for table in TABLES:
            p = folder / (table + ".csv")
            if not p.exists():
                continue
            for r in read_csv(p):
                if table in PREFIX:
                    r = {"record_id":identity(table, r), **r}
                content[table].append({"collection":folder.name,**r})
    refs = index(content["sources"],"source_id")
    cases = index(content["cases"],"project_id")
    for row in content["sources"]:
        url = urlsplit(row["url"])
        require(url.scheme=="https" and url.hostname and not url.username, row["source_id"])
        require(re.fullmatch(row["collection"]+r"\d{3,4}",row["source_id"]),row["source_id"])
        require(bool(re.fullmatch("[0-9a-f]{64}", row["sha256"])), row["source_id"])
        require(0<len(row["excerpt"].split())<=24 and row["locator"] and row["publisher"] and row["title"],row["source_id"])
        date.fromisoformat(row["retrieved"])
    for table in PREFIX:
        index(content[table],"record_id")
        require({r["project_id"] for r in content[table]} <= cases.keys(), table)
    for table in ("cases","actions","events","measures"):
        for r in content[table]:
            keys = r["sources"].split("|")
            require(set(keys)<=refs.keys() and len(set(keys))==len(keys), (table, r["project_id"], keys))
            if table in ("actions","events"):
                check_day(r["date"])
                r["administration"]=period(r["date"])
            if table=="actions":
                require(r["stance"] in STANCES and r["actor_class"] in (*LABELS,"other"),r)
                require(r["contribution"] in GRADES,r)
            elif table=="events":
                require(r["axis"] in ("commercial","design","construction","regulatory","judicial","policy"),r)
            elif table=="measures":
                check_day(r["as_of"])
                require(number(r["value"]) is not None and r["unit"],r)
            else:
                check_day(r["last_event"])
                require(r["screen"] in ("eligible","indeterminate","excluded","context"),r)
    return content


def unique_positions(rows):
    buckets = defaultdict(set)
    for r in rows:
        if r["actor_class"] in LABELS:
            buckets[r["stance"]].add(r["project_id"])
    buckets["adverse"] = buckets["opposition"] | buckets["objection"]
    buckets["favourable"] = buckets["support"] | buckets["conditional_support"]
    buckets["both"] = buckets["adverse"] & buckets["favourable"]
    return buckets


def participation(tables, files):
    cases = []
    for r in files:
        p = r["project_id"]
        related = {k:[x for x in tables[k] if x["project_id"]==p] for k in PREFIX}
        window = [x for x in related["actions"] if x["administration"] in PHASES]
        summary = dict(project_id=p, **{k:len(v) for k,v in related.items()})
        for label in (*LABELS,"any_target"):
            subset = [x for x in window if label=="any_target" or x["actor_class"]==label]
            positions = unique_positions(subset)
            for name in ("adverse","opposition","favourable"):
                summary[label+"_"+name]=int(p in positions[name])
        cases.append(summary)
    save(OUT/"presence.csv",cases)
    output = []
    sets = [("original leads",[x for x in files if x["selection"]=="lead"]),
            ("pilot selection",[x for x in files if x["pilot_slot"] and x["selection"]!="reserve"]),
            ("main collection",[x for x in files if x["collection"] in GROUPS[0]]),
            ("all files", files),
            ("strict inception screen",[x for x in files if x["screen"]=="eligible"])]
    for frame, selected in sets:
        ids = {x["project_id"] for x in selected}
        for window in ("in period","including earlier",*PHASES):
            for label in (*LABELS,"any_target"):
                actions = [a for a in tables["actions"] if a["project_id"] in ids
                           and a["actor_class"] in LABELS and (label=="any_target" or a["actor_class"]==label)
                           and (window=="including earlier" or a["administration"]==window or
                                (window=="in period" and a["administration"] in PHASES))]
                positions = unique_positions(actions)
                row = dict(frame=frame,window=window,actor_class=label,files=len(ids),records=len(actions))
                for name in (*STANCES,"adverse","favourable","both"):
                    row[name+"_files"]=len(positions[name])
                for name in ("adverse","opposition","favourable"):
                    row[name+"_ids"]="|".join(sorted(positions[name]))
                output.append(row)
    save(OUT/"participation.csv",output)
    by_state = []
    positions = index(cases,"project_id")
    for frame, selected in sets:
        for state, subset in sorted(group(selected, "case_status").items()):
            for exposed in (1,0):
                ids = sorted(x["project_id"] for x in subset
                             if positions[x["project_id"]]["any_target_adverse"] == exposed)
                by_state.append(dict(frame=frame,case_status=state,adverse_record="located" if exposed else "incomplete",
                                     files=len(ids),ids="|".join(ids)))
    save(OUT/"observed-status.csv",by_state)
    # Exact reported label only. Do not split coalitions or merge leadership bodies by fuzzy matching.
    parties = []
    for (label,actor), records in sorted(group(tables["actions"],"actor_class","actor").items()):
        dated = [r for r in records if r["administration"] in PHASES]
        pos = unique_positions(dated)
        parties.append(dict(actor_class=label,as_recorded=actor,first_record=min(r["date"] for r in records),
                            in_period_records=len(dated),in_period_files=len(set(r["project_id"] for r in dated)),
                            all_file_ids="|".join(sorted(set(r["project_id"] for r in records))),
                            target_adverse_ids="|".join(sorted(pos["adverse"])),
                            target_favourable_ids="|".join(sorted(pos["favourable"])),
                            records="|".join(r["record_id"] for r in records)))
    save(OUT/"reported-actors.csv",parties)
    events = []
    for table in ("events","actions"):
        for period_name in WINDOW:
            rows = [r for r in tables[table] if r["administration"]==period_name]
            events.append(dict(table=table,period=period_name,records=len(rows),
                               files=len({r["project_id"] for r in rows})))
    save(OUT/"periods.csv",events)


def capital(tables,files):
    basis = read_csv(DESIGN/"cost-selection.csv")
    index(basis,"project_id")
    values = tables["measures"]
    series = index(read_csv(INPUTS/"national"/"prices.csv"),"year")
    def monetary(r):
        return number(r["value"]) * {"million CAD": D(1), "billion CAD": D(1000)}[r["unit"]]
    output = []
    for line in basis:
        pid = line["project_id"]
        candidates = [r for r in values if r["project_id"]==pid and line["source_key"] in r["sources"].split("|")
                      and r["unit"] in ("million CAD","billion CAD")]
        if len(candidates)>1 and line["other_endpoint"]:
            require(len(candidates)==2 and all(line["other_endpoint"] in r["sources"].split("|")
                                              for r in candidates), pid)
        else:
            require(len(candidates)==1, (pid, [x["measure"] for x in candidates]))
        yr=line["basis_year"]
        row=dict(**line,as_of=candidates[0]["as_of"],measures="|".join(r["record_id"] for r in candidates))
        for val in ("nominal","cpi","gfcf"):
            if val!="nominal" and yr not in series:
                require(yr=="2026","unknown deflator year")
                row[val+"_low_m"]=row[val+"_high_m"]=""
                for cut in CUTS:
                    row[f"{val}_gt_{cut}"]="unknown"
                continue
            factor = (D(1) if val=="nominal" else D(series["2025"][val])/D(series[yr][val]))
            lo,hi=min(map(monetary,candidates))*factor,max(map(monetary,candidates))*factor
            row[val+"_low_m"]=fmt(lo,3)
            row[val+"_high_m"]=fmt(hi,3)
            for cut in (100,250,500,1000,5000):
                row[f"{val}_gt_{cut}"]="yes" if lo>cut else "no" if hi<=cut else "straddles"
        output.append(row)
    require({r["project_id"] for r in output if r["tier"]=="inception"} ==
            {r["project_id"] for r in files if r["screen"]=="eligible"}, "strict screen")
    save(OUT/"capital.csv",output)
    summary=[]
    for n,cat in enumerate(["inception","subsequent","component","contextual"]):
        tiers=["inception","subsequent","component","contextual"][:n+1]
        sel=[x for x in output if x["tier"] in tiers]
        for b in ("nominal","cpi","gfcf"):
            for c in (100,250,500,1000,5000):
                ids=sorted(r["project_id"] for r in sel if r[f"{b}_gt_{c}"]=="yes")
                summary.append(dict(through=cat,basis=b,strict_gt_m=c,benchmarks=len(sel),
                                    unknown=sum(x[f"{b}_gt_{c}"]=="unknown" for x in sel),
                                    above=len(ids),ids="|".join(ids)))
    save(OUT/"cost-sensitivity.csv",summary)


def main():
    tables = registry()
    cases = index(tables["cases"],"project_id")
    design = read_csv(DESIGN/"families.csv")
    require(cases.keys() <= index(design,"project_id").keys(),"unidentified project")
    files = [{**x,**cases[x["project_id"]]} for x in design if x["project_id"] in cases]
    tables["cases"]=files
    for name in TABLES:
        data = list(tables[name])
        if name in PREFIX:
            data.sort(key=lambda r:(r["project_id"], r.get("date",r.get("as_of","")),r["record_id"]))
        save(OUT/(name+".csv"),data)
    participation(tables,files)
    capital(tables,files)
    print(", ".join(f"{len(tables[n])} {n}" for n in TABLES))


if __name__ == "__main__":
    main()
