"""Audit table identities and distinguish audited revenue from benefit projections."""
from common import D, INPUTS, RESULTS, fmt, index, read_csv, require, save

FOLDER = INPUTS / "mine"
OUT = RESULTS / "mine"


def reconcile():
    inputs = read_csv(FOLDER / "reconciliation.csv")
    require(len(index(inputs, "period")) == 25, "24 years plus one tail")
    sums, stated = D(0), D(0)
    residuals = []
    for r in inputs:
        a, b = D(r["three_recipients_cad_m"]), D(r["displayed_combined_cad_m"])
        sums += a
        stated += b
        residuals.append(dict(period=r["period"], printed_less_components_cad_m=fmt(b - a, 1),
                              exceeds_rounding_limit=int(abs(b-a) > D("0.20"))))
    save(OUT / "audit.csv", residuals)
    lifetime = D("1984.1") + D("679.9") + D("1679.1")
    require(lifetime == D("4343.1"), "published total and published recipient totals")
    save(OUT / "checks.csv", [
        dict(period_rows=25, sum_displayed_totals=stated, sum_recipient_rows=sums, footer=lifetime,
             sum_displayed_less_footer=stated-lifetime, sum_recipients_less_footer=sums-lifetime,
             outside_rounding=sum(r["exceeds_rounding_limit"] for r in residuals),
             source="H003|H015|H017|H018")
    ])


def earnings():
    rates = index(read_csv(FOLDER / "exchange.csv"), "year")
    rows = []
    for i, year in enumerate(("2024", "2025")):
        fx = D(rates[year]["cad_per_usd"])
        def f(a, b):
            return D((a, b)[i])
        europe = f("612.0", "608.1")
        adjustment = f("-16.7", "7.8")
        dues = f("4.3", "5.7")
        charges = f("-31.1", "-26.0")
        ore = europe + adjustment + dues + charges
        hedge = f("45.5", "-8.5")
        revenue = ore + hedge
        costs = f("445.9", "410.2") + f("149.9", "179.5")
        gross = revenue - costs
        require(ore == f("568.5", "595.6") and revenue == f("614", "587.1")
                and gross == f("18.2", "-2.6"), year)
        rows.append(dict(year=year, europe_usd_m=europe, true_up_usd_m=adjustment,
                         port_dues_usd_m=dues, stocking_commission_usd_m=charges,
                         ore_revenue_usd_m=ore, hedge_usd_m=hedge, net_revenue_usd_m=revenue,
                         cost_of_goods_usd_m=costs, gross_result_usd_m=gross,
                         fx_cad_per_usd=fx, net_revenue_nominal_cad_m=fmt(revenue*fx),
                         source="H023|H024|H025|H037|H038|H043|FXAUSDCAD"))
    save(OUT / "revenue.csv", rows)


if __name__ == "__main__":
    reconcile()
    earnings()
