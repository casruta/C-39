"""What the filed mining forecasts imply, separate from attributable economic effects."""
from common import D, INPUTS, RECORDS, RESULTS, fmt, index, number, read_csv, require, save

OUT = RESULTS/"minerals"


def main():
    inputs = read_csv(RECORDS/"K"/"measures.csv")
    price = index(read_csv(INPUTS/"national"/"prices.csv"), "year")
    cpi = D(price["2025"]["cpi"]) / D(price["2019"]["cpi"])

    def get(name, unit, geo=None):
        subset = [r for r in inputs if r["measure"] == name and (not geo or r["geography"] == geo)]
        require(len(subset)==1 and subset[0]["unit"]==unit, (name, unit, geo))
        return number(subset[0]["value"])

    fiscal = []
    for s in ("low","reference","high"):
        coal = get("Coal benchmark "+s, "USD/tonne")
        prov, fed, royalties = [get(label+" "+s,"million CAD/year")
                                for label in ["Alberta tax","Federal tax","Alberta royalty"]]
        npvs = [get(label+" NPV8 "+s,"million CAD")
                for label in ["Alberta tax","Federal tax","Alberta royalty"]]
        total = prov + fed + royalties
        fiscal.append(dict(case=s, benchmark_usd_t=coal, alberta_tax_m=prov, federal_tax_m=fed,
                           alberta_royalty_m=royalties, annual_2019_cad_m=total,
                           annual_2025_cpi_cad_m=fmt(total*cpi,1),
                           alberta_tax_npv8_m=npvs[0], federal_tax_npv8_m=npvs[1],
                           royalty_npv8_m=npvs[2], npv8_2019_cad_m=sum(npvs),
                           source="K006|K007|K011|K012|K013|K014|K015|K016|K019|K026|K027|K070|K071|K072|K073|K074|K075|K076|K078"))
    save(OUT/"grassy-fiscal.csv",fiscal)
    gdp = []
    for phase, label, unit, time in [("build","construction","million CAD","person-years"),
                                     ("annual operations","operations","million CAD/year","person-years/year")]:
        ga, gb = [get("GDP supported by "+label,unit,g) for g in ("AB","BC")]
        ja, jb = [get("Employment supported by "+label,time,g) for g in ("AB","BC")]
        gdp.append(dict(phase=phase,gdp_ab=ga,gdp_bc=gb,gdp_two_provinces=ga+gb,gdp_unit=unit,
                        work_ab=ja,work_bc=jb,work_total=ja+jb,work_unit=time,
                        source="K001|K002|K003|K004|K005|K018|K025"))
    save(OUT/"grassy-model.csv",gdp)

    life = get("Model life","years")
    copper = get("Payable copper","million lb")
    gold, silver = [get("Payable "+k,"thousand oz") for k in ["gold","silver"]]
    a, b, c = [get("Long-run "+k,"USD/"+u) for k,u in [("copper","lb"),("gold","oz"),("silver","oz")]]
    cash = get("Study revenue","million USD")
    cases = []
    for m in [D("0.80"), D("1.00"), D("1.20")]:
        cu, au, ag = copper*a*m, gold*b/1000, silver*c/1000
        revenue = cu+au+ag
        cases.append(dict(copper_shift_pct=fmt(100*(m-1),0), copper_usd_lb=fmt(a*m,3),
                          payable_copper_m=fmt(cu,3), payable_gold_m=fmt(au,3), payable_silver_m=fmt(ag,4),
                          total_usd_m=fmt(revenue,3), annual_equivalent_usd_m=fmt(revenue/life,3),
                          source="K042|K044|K045|K046|K053|K055"))
    save(OUT/"ajax-price.csv",cases)
    # Rounded average ore grades support a diagnostic only. 1 international pound = 0.45359237 kg.
    produced = get("Produced copper","million lb")
    ore = get("Mill feed","thousand tonnes")  # kt, equal to millions of kg
    grade = D("0.29")/100
    in_ground = ore * grade / D("0.45359237")
    fixed = copper*a+(gold*b+silver*c)/1000
    gross_margin = cash-get("Study operating expense","million USD")
    require(abs(gross_margin-get("Study EBITDA","million USD"))<=D("0.55"),"EBITDA reconciliation")
    save(OUT/"ajax-checks.csv", [dict(study_revenue_usd_m=cash,annual_equivalent_usd_m=fmt(cash/life,3),
        static_usd_m=fmt(fixed,3), study_less_static_usd_m=fmt(cash-fixed,3),
        copper_contained_mlb_approx=fmt(in_ground,2),
        copper_approx_recovery_pct=fmt(100*produced/in_ground,1),
        copper_study_recovery_pct=get("Study copper recovery","percent"),
        implied_grade_pct=fmt(produced*D("0.45359237")*10000/(ore*get("Study copper recovery","percent")),5),
        copper_payable_to_produced_pct=fmt(100*copper/produced,2),
        gold_payable_to_produced_pct=fmt(100*gold/get("Produced gold","thousand oz"),2),
        study_less_opex_usd_m=gross_margin,
        ebitda_less_difference_usd_m=get("Study EBITDA","million USD")-gross_margin,
        source="K038|K042|K043|K044|K045|K046|K048|K051|K053|K057|K063|K065")])


if __name__ == "__main__":
    main()
