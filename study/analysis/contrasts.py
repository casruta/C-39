"""Durability of the Alberta contrasts, and the two-year harness adapter."""
from common import ROOT, RESULTS, D, fmt, index, read_csv, save, percent, write_json, require
from collections import Counter
import sys
sys.path.insert(0,str(ROOT / "docs/tools"))
from check_claims import claim

O=RESULTS/"auc"


def contrasts(rows):
    out=[]
    breakdown=[]
    for section, subset in [
        ("2023–25",rows),
        *((str(y),[r for r in rows if r["year"]==str(y)]) for y in (2023,2024,2025)),
        *((f"omit {y}",[r for r in rows if r["year"]!=str(y)]) for y in (2023,2024,2025)),
        *((p,[r for r in rows if r["administration"]==p]) for p in ("Trudeau","Carney")),
        ("below 100 MW",[r for r in rows if D(r["mw"])<100]),
        ("100 MW and above",[r for r in rows if D(r["mw"])>=100]),
        ("aligned over 100m",[r for r in rows if r["match"]=="aligned" and r["scope_candidate"]=="yes"]),
    ]:
        arms={}
        for flag in ["yes","no","unclear"]:
            sel=[r for r in subset if r["organized"]==flag]
            counts=Counter(x["outcome"] for x in sel)
            n=len(sel)
            vals=dict(division=section,request=flag,rulings=n,refusal=counts["refusal"],partial=counts["partial"],
                      approval=counts["approval"],refusal_pct=percent(counts["refusal"],n,2),
                      partial_or_refusal_pct=percent(counts["refusal"]+counts["partial"],n,2),
                      design_recorded=sum(r["revision_type"]=="design" for r in sel),
                      other_revision_recorded=sum(r["revision"]=="yes" and r["revision_type"]!="design" for r in sel),
                      ids="|".join(sorted(r["initial_file"] for r in sel)))
            breakdown.append(vals)
            arms[flag]=vals
        a,b,c=arms.values()
        def delta(cols):
            if a["rulings"]*b["rulings"]==0:
                return ""
            def frac(x):
                return D(sum(x[k] for k in cols))/x["rulings"]
            return fmt(100*(frac(a)-frac(b)))
        out.append(dict(division=section,yes_refusals=a["refusal"],yes_n=a["rulings"],no_refusals=b["refusal"],
                        no_n=b["rulings"],unknown=c["rulings"],refusal_gap_pp=delta(["refusal"]),
                        adverse_ruling_gap_pp=delta(["refusal","partial"]),
                        recorded_design_gap_pp=delta(["design_recorded"])))
    save(O/"splits.csv",breakdown)
    save(O/"differences.csv",out)
    require(out[-1]["yes_n"]==out[-1]["no_n"]==3,"matched subset changed")


def adapter(rows):
    """Handle only a comparable flow count. Never use this for project intervention effects."""
    def obs(y):
        return dict(metric="Initial rulings in the wind and solar title screen",geography="Alberta",
                    unit="rulings",denominator="none",prices="none",year=y,
                    coverage="AUC initial generation rulings, matched English title terms, December 2026 edition",
                    period_basis="calendar year issued",source=f"results/auc/rulings.csv, year = {y}",status="observed",
                    value=sum(r["year"]==str(y) for r in rows))
    raw=[dict(key="AUC-issued",a=obs(2023),b=obs(2025),small_base=20)]
    computed=[claim(**x) for x in raw]
    write_json(ROOT/"observations.json",raw)
    write_json(ROOT/"claims.json",computed)
    (ROOT/"headlines.txt").write_text("For the screened decisions only. The count peaked in 2024.\n"+
                           "\n".join(x["headline"] for x in computed)+"\n",encoding="utf8")


if __name__=="__main__":
    r=read_csv(O/"rulings.csv")
    index(r,"decision")
    contrasts(r)
    adapter(r)
