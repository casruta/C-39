"""Count assessment records and B.C. inventory entries, never combine them."""
import sys
from pathlib import Path

from common import CUTS, D, INPUTS, SOURCES, group, index, load_json, number, period, require, save

OUT = INPUTS / "registry"


def iaac(base):
    rows = []
    for i, (en, fr) in enumerate([("Completed", "Achevé"), ("In progress", "En cours"),
                                  ("Terminated", "Arrêté")]):
        def layer(code):
            raw = load_json(base / f"{code}{i}.json")
            require(not raw.get("exceededTransferLimit", False), "truncated query")
            return index([f["attributes"] for f in raw["features"]], "project_id")
        records, alt, french = layer("IA"), layer("IAlt"), layer("IFr")
        require(records == alt and records.keys() == french.keys(), "nonmatching layer")
        for key, r in records.items():
            require(r["project_state_en"] == en and french[key]["project_state_fr"] == fr, key)
            for col in ("province_codes", "start_date", "updated_at"):
                require(r[col] and r[col] == french[key][col], (key, col))
            require(r["start_date"] <= r["updated_at"] <= "2026-12-16", key)
            r.update(state=en, start_period=period(r["start_date"]), update_period=period(r["updated_at"]),
                     start_year=r["start_date"][:4], geography="Multi" if ";" in r["province_codes"]
                     else r["province_codes"])
            rows.append(r)
    ids = index(rows, "project_id")
    require(len(ids) == 6600, "unexpected source vintage")
    counts = []
    for keys in [("start_period", "start_year", "state"), ("start_period", "update_period", "state"),
                 ("start_period", "geography", "state"), ("start_period", "project_cat_en", "state")]:
        for (regime, value, state), part in sorted(group(rows, *keys).items()):
            counts.append(dict(start_period=regime, dimension=keys[1], level=value, state=state,
                               assessments=len(part), earliest_start=min(r["start_date"] for r in part),
                               last_update=max(r["updated_at"] for r in part)))
    save(OUT / "iaac.csv", counts)
    links = read_links()
    selected = []
    for key, v in sorted(links.items()):
        r = ids[key]
        selected.append(dict(project_id=v["project_id"], assessment=key, inventory_title=r["project_name_en"],
                             label=r["state"], start=r["start_date"], updated=r["updated_at"],
                             url=r["project_url_en"], context=v["context"]))
    save(OUT / "iaac-named.csv", selected)


def read_links():
    from common import read_csv
    return index(read_csv(SOURCES / "national" / "iaac-links.csv"), "assessment")


def bc(base):
    raw = load_json(base / "BCwfs.json")
    records = list(index([f["properties"] for f in raw["features"]], "PROJECT_ID").values())
    require(len(records) == raw["numberMatched"] == raw["numberReturned"] == 648, "incomplete WFS")
    require({r["LAST_UPDATE"] for r in records} == {"2024-12-01Z"}, "B.C. release")
    require({r["FIRST_NATION_IND"] for r in records} == {"TRUE", "FALSE"}, "unexpected indicator")
    rows = []
    for r in records:
        r.update(ind=r["FIRST_NATION_IND"], agreement=int(bool((r["FIRST_NATION_AGREEMENT"] or "").strip())),
                 cost=number(r["ESTIMATED_COST"]))
    for key, part in sorted(group(records, "PROJECT_STATUS", "ind", "agreement").items()):
        status, ind, agreement = key
        known = [r["cost"] for r in part if r["cost"] is not None]
        require(all(x > 0 for x in known), "non-positive B.C. estimate")
        rows.append(dict(status=status, involvement=ind, public_statement_field=agreement, records=len(part),
                         missing=len(part) - len(known),
                         **{f"gt_{c}": sum(x > c for x in known) for c in CUTS}))
    save(OUT / "bc.csv", rows)


if __name__ == "__main__":
    iaac(Path(sys.argv[1]))
    bc(Path(sys.argv[1]))
