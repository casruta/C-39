"""Check the input tables against their dictionary and write a short summary of them.

Run from the study directory. Without options this rewrites data/inputs/SUMMARY.md.
With --check it changes nothing and fails if the guide, dictionary or summary is out of date.
"""
import argparse
import re

from common import D, INPUTS, group, index, read_csv, require

SUMMARY = INPUTS / "SUMMARY.md"
CURRENT = ("proposed", "under_construction", "completed", "cancelled", "unlinked")
FORMATS = {
    "integer": r"\d+", "decimal": r"-?\d+(\.\d+)?", "flag": r"[01]", "year": r"(19|20)\d\d",
    "month": r"(19|20)\d\d-(0[1-9]|1[0-2])", "date": r"(19|20)\d\d-(0[1-9]|1[0-2])-([0-2]\d|3[01])",
    "url": r"https://\S+", "sha256": r"[0-9a-f]{64}", "text": r"\S(.*\S)?"}


def tables():
    """Load every input table after checking it against the dictionary."""
    described = group(read_csv(INPUTS / "dictionary.csv"), "file")
    paths = {p.relative_to(INPUTS).as_posix(): p for p in INPUTS.glob("*/*.csv")}
    require(described.keys() == paths.keys(), f"dictionary files {described.keys() ^ paths.keys()}")
    guide = (INPUTS / "README.md").read_text(encoding="utf8")
    result = {}
    for name, columns in sorted(described.items()):
        rows = read_csv(paths[name])
        require(rows, f"empty table {name}")
        require(list(rows[0]) == [c["column"] for c in columns], f"columns of {name}")
        entry = re.search(rf"^\| \[{re.escape(name)}\]\({re.escape(name)}\) \|.*\| ([\d,]+) \|", guide, re.M)
        require(entry and int(entry[1].replace(",", "")) == len(rows), f"guide entry for {name}")
        for c in columns:
            require(c["type"] in FORMATS and c["description"] and c["key"] in ("yes", "no"), (name, c))
            for r in rows:
                value = r[c["column"]]
                require(re.fullmatch(FORMATS[c["type"]], value) if value else c["blank"],
                        f"{name}, {c['column']}: {value!r}")
        keys = [c["column"] for c in columns if c["key"] == "yes"]
        require(keys and len({tuple(r[k] for k in keys) for r in rows}) == len(rows), f"key of {name}")
        result[name] = rows
    return result


def total(rows, *columns):
    return sum(D(r[c]) for r in rows for c in columns)


def reconcile(data):
    """Check totals that must hold inside and between tables."""
    for r in data["alberta/coverage.csv"]:
        require(total([r], "with_key", "unkeyed") == int(r["rows"]), r)
    for r in data["alberta/horizon.csv"]:
        require(total([r], "early_cancelled", "early_completed", "later_cancelled", "later_completed",
                      "active", "unknown") == int(r["total"]), r)
    for name, column in [("screen-new", "above"), ("screen-carry", "above"), ("trends", "above_100")]:
        for r in data[f"alberta/{name}.csv"]:
            require(total([r], *CURRENT) == int(r[column]), (name, r))
    link = {r["metric"]: int(r["count"]) for r in data["alberta/linkage.csv"]}
    require(total(data["alberta/coverage.csv"], "rows") == link["history_rows"], "history rows")
    require(total(data["alberta/coverage.csv"], "with_key") == link["keyed_rows"], "keyed rows")
    for name, measures in [("alberta/trends.csv", ["records", "above_100"]),
                           ("registry/iaac.csv", ["assessments"])]:
        for m in measures:
            require(len({total(part, m) for part in group(data[name], "dimension").values()}) == 1, (name, m))
    for cut, part in group(data["national/mpistock.csv"], "strict_gt_million").items():
        for m in ("records", "value_million"):
            require(len({total(p, m) for p in group(part, "dimension").values()}) == 1, (cut, m))


def money(value):
    return f"{D(value):,.0f}"


def share(part, whole):
    return f"{100 * D(part) / D(whole):.0f}%"


def describe(data):
    snap = data["alberta/coverage.csv"]
    new = index([r for r in data["alberta/screen-new.csv"] if (r["scope"], r["entry"], r["basis"]) ==
                 ("broad", "Proposed", "first")], "gt_m")["100"]
    stock = index([r for r in data["national/mpistock.csv"] if r["dimension"] == "all"], "strict_gt_million")
    industry = sorted((r for r in data["national/mpistock.csv"] if r["dimension"] == "industry"
                       and r["strict_gt_million"] == "0"), key=lambda r: -D(r["value_million"]))
    federal = [r for r in data["registry/iaac.csv"] if r["dimension"] == "start_year"]
    states = {k: total(v, "assessments") for k, v in group(federal, "state").items()}
    bc = data["registry/bc.csv"]
    prices = index(data["national/prices.csv"], "year")
    years = sorted(prices)
    titles, orders = data["auc/titles.csv"], data["auc/orders.csv"]
    matched = [r for r in data["auc/matches.csv"] if r["first_seen"]]
    fx = sorted(data["mine/exchange.csv"], key=lambda r: D(r["cad_per_usd"]))
    # Four figures rounded to one decimal can differ from their total by 0.2.
    gaps = [(r["period"], D(r["displayed_combined_cad_m"]) - D(r["three_recipients_cad_m"]))
            for r in data["mine/reconciliation.csv"]]
    gaps = [(p, g) for p, g in gaps if abs(g) > D("0.2")]
    keyless = [r for r in snap if int(r["unkeyed"])]
    index_only = {n: sum(r["date_basis"] == "index only" for r in data[f"auc/{n}.csv"])
                  for n in ("notices", "hearing-index")}
    lines = [
        "# What the input tables contain", "",
        "This page is written by [input_guide.py](../../analysis/input_guide.py). Edit the script, not this page. "
        "The [guide](README.md) explains each table and its source.", "",
        "## Alberta registry", "",
        f"- {len(snap)} snapshots run from {snap[0]['as_of']} to {snap[-1]['as_of']}. The first has "
        f"{money(snap[0]['rows'])} listings and the last has {money(snap[-1]['rows'])}.",
        f"- Listings without a project ID appear in {len(keyless)} snapshots, most recently on "
        f"{keyless[-1]['as_of']}. Those listings cannot be followed over time.",
        f"- {money(new['total'])} broad-industry proposals were first listed from 2017 on. {money(new['missing'])} "
        f"({share(new['missing'], new['total'])}) had no cost at first and {new['above']} were above CAD 100 million.",
        f"- Of those {new['above']}, {new['completed']} are now listed as completed, {new['cancelled']} as cancelled, "
        f"{new['under_construction']} as under construction and {new['proposed']} as proposed. "
        f"{new['unlinked']} could not be found in the current file.", "",
        "## National inventory and prices", "",
        f"- The 2025 inventory lists {stock['0']['records']} active projects worth CAD "
        f"{D(stock['0']['value_million']) / 1000:,.1f} billion. {stock['100']['records']} are above CAD 100 million "
        f"and {stock['5000']['records']} are above CAD 5 billion.", "",
        "| Industry | Projects | Value (CAD billions) |", "| --- | ---: | ---: |",
        *[f"| {r['level']} | {r['records']} | {D(r['value_million']) / 1000:,.1f} |" for r in industry], "",
        f"- Prices cover {years[0]} to {years[-1]}. Over that time consumer prices rose by a factor of "
        f"{D(prices[years[-1]]['cpi']) / D(prices[years[0]]['cpi']):.2f} and investment prices by a factor of "
        f"{D(prices[years[-1]]['gfcf']) / D(prices[years[0]]['gfcf']):.2f}.", "",
        "## Federal and British Columbia registries", "",
        f"- {money(sum(states.values()))} federal assessments started on or after "
        f"{min(r['earliest_start'] for r in federal)}. The latest registry update is dated "
        f"{max(r['last_update'] for r in federal)}. "
        + ", ".join(f"{money(n)} are {k.lower()}" for k, n in sorted(states.items())) + ".",
        f"- The British Columbia inventory has {money(total(bc, 'records'))} projects. {total(bc, 'missing')} have no "
        f"estimated cost and {total(bc, 'gt_100')} are above CAD 100 million.", "",
        "## Alberta Utilities Commission", "",
        f"- {len(titles)} wind and solar decision reports were screened, issued from "
        f"{min(r['issued'] for r in titles)} to {max(r['issued'] for r in titles)}. "
        f"{sum(r['scope'] == 'title_exclusion' for r in titles)} were set aside on their titles.",
        f"- {sum(r['scope'] in ('approval', 'partial', 'refusal') for r in titles)} were coded as first rulings: "
        + ", ".join(f"{sum(r['scope'] == k for r in titles)} {label}" for k, label in
                    [("approval", "approved"), ("partial", "partly approved"), ("refusal", "refused")]) + ".",
        f"- {len(matched)} of {len(data['auc/matches.csv'])} rulings were matched to one registry project.",
        f"- {len(orders)} cost clauses add up to CAD {money(total(orders, 'signed_cad'))} net of corrections, "
        "including later reviews.",
        f"- The notice date was found only in the index for {index_only['notices']} of "
        f"{len(data['auc/notices.csv'])} application notices and {index_only['hearing-index']} of "
        f"{len(data['auc/hearing-index.csv'])} hearing notices.", "",
        "## Mary River mine", "",
        f"- One US dollar cost between CAD {fx[0]['cad_per_usd']} ({fx[0]['year']}) and CAD {fx[-1]['cad_per_usd']} "
        f"({fx[-1]['year']}) on an annual average.",
        f"- In {len(gaps)} of {len(data['mine/reconciliation.csv'])} periods the printed total differs from the sum of "
        "its three parts by more than rounding can explain. The table keeps both figures as published.", "",
        "| Year | Printed total less the sum of its parts (CAD millions) |", "| --- | ---: |",
        *[f"| {p} | {g} |" for p, g in gaps], "",
        "## Draw order", "",
        "- Candidates in each pilot slot: " + ", ".join(
            f"slot {n} has {len(data[f'sampling/{n}.csv'])}" for n in (9, 10, 11, 12)) + ".", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if SUMMARY.md is out of date")
    args = parser.parse_args()
    data = tables()
    reconcile(data)
    text = describe(data)
    if args.check:
        require(SUMMARY.read_text(encoding="utf8") == text, "SUMMARY.md is out of date. Run analysis/input_guide.py")
    else:
        SUMMARY.write_text(text, encoding="utf8")
    print(f"{len(data)} input tables match their dictionary, guide and summary.")
