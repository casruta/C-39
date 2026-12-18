"""Annualize like-for-like historical flows and display exposures without adding them."""
from common import ROOT, INPUTS, RECORDS, RESULTS, D, fmt, index, read_csv, require, save

def scaled(annual, reference, now):
    require(reference > 0 and now > 0, "price index")
    return annual * now / reference

def gateway():
    inputs=index(read_csv(RECORDS/"G/measures.csv"), "measure")
    prices=index(read_csv(INPUTS/"national/prices.csv"), "year")
    out=RESULTS/"exposure"
    flows=[]
    for name, r in inputs.items():
        if not name.startswith("Model projection — "):
            continue
        measure=name.split(" — ")[1]
        if "2019–48" in r["basis"]:
            start=2019
        elif "2015–48" in r["basis"]:
            start=2015
        else:
            continue
        years=2048-start+1
        total=D(r["value"])
        avg=total/years
        cad=r["currency"]=="CAD"
        flows.append(dict(component=measure,first_year=start,last_year=2048,years=years,
              historical_unit="million 2012 CAD" if cad else r["unit"],
              undiscounted_sum=total,simple_mean=fmt(avg,3),
              mean_2025_cpi_million_cad=fmt(scaled(avg,D(prices["2012"]["cpi"]),D(prices["2025"]["cpi"])),3) if cad else "",
              qualification=r["scope"],sources=r["sources"]))
    f=index(flows,"component")
    require(f["Pipeline revenues"]["simple_mean"]=="831.067","Gateway service receipts")
    require(f["Government revenue"]["undiscounted_sum"]==sum(f[x+" government revenue"]["undiscounted_sum"] for x in ["Federal","Provincial"]),"tax reconciliation")
    save(out/"gateway-means.csv",flows)
    values=[]
    for name,x in inputs.items():
        if not name.startswith("Modelled social net benefit at "):
            continue
        rate, label=name.replace("Modelled social net benefit at ","").split(" — ")
        values.append(dict(scenario=label,rate=rate,npv_2012_million_cad=x["value"],
                same_pv_in_2025_purchasing_power_million_cad=fmt(scaled(D(x["value"]),D(prices["2012"]["cpi"]),D(prices["2025"]["cpi"])),2),
                assumptions=x["scope"],sources=x["sources"]))
    base=index([r for r in values if r["rate"]=="8%"],"scenario")
    upside=D(base["Base"]["npv_2012_million_cad"])-D(base["No higher oil price"]["npv_2012_million_cad"])
    require(upside==23742,"net price sensitivity")
    save(out/"gateway-welfare.csv",values)
    ajax=read_csv(RESULTS/"minerals/ajax-checks.csv")[0]
    kxl=index(read_csv(ROOT/"analysis/economics/results.csv"),"key")["original_toll_check"]
    save(out/"receipts.csv",[
        dict(file="NG",proposition="Pipeline transport",average_annual_million=f["Pipeline revenues"]["simple_mean"],
             basis="CAD 2012",horizon="2019–48",calculation="Table 3.4, 24932 / 30",limit="Full modelled network operations, before expenses",sources=f["Pipeline revenues"]["sources"]),
        dict(file="AJX",proposition="Mine sales",average_annual_million=ajax["annual_equivalent_usd_m"],
             basis="USD, technical study",horizon="18 years",calculation="Life of mine model, 9806.3 / 18",limit="All mine production, before costs, model has varying production",sources=ajax["source"]),
        dict(file="KXL",proposition="Contracted transport",average_annual_million=kxl["value"],
             basis="USD, early terms",horizon=kxl["period"],calculation=kxl["formula"],limit=kxl["interpretation"],sources=kxl["sources"])])
    print(f"{len(flows)} annual equivalents and {len(values)} welfare cases. No cross-project sum.")

if __name__=="__main__":
    gateway()
