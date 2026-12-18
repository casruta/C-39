"""Rebuild aggregate inputs with the two MPI workbooks and two StatCan table archives."""
import csv
import io
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import openpyxl

from common import CUTS, D, INPUTS, fmt, group, index, number, require, save
from sampling import save_ranks

OUT = INPUTS / "national"
FRENCH = {
    None: None, "": "", "Annoncé et planifié": "Announced & Planning",
    "En construction": "Under Construction", "En révision": "In Review", "Approuvé": "Approved",
    "Retiré – Inéligible": "Removed – Ineligible", "Suspendu (officiel)": "Suspended (Formal)",
    "En attente (Informel)": "On Hold (Informal)", "En production": "In Production",
    "AUCUN CHANGEMENT": "NO CHANGE", "AJOUT NOUVEAU": "ADDITION NEW", "PROGRESSION": "PROGRESSION",
    "AJOUT ANCIEN": "ADDITION OLD", "AJOUT COÛT": "ADDITION COST", "RECUL": "REGRESSION",
    "Énergie": "Energy", "Minier": "Mining", "Forêt": "Forest", "Électricité": "Electricity",
    "Pétrole et gaz": "Oil and gas", "Autre": "Other"
}


def check_xml(path, sheet, data):
    """Use worksheet XML and shared strings to verify A, W and X independently."""
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    with zipfile.ZipFile(path) as zf:
        strings = ["".join(t.text or "" for t in si.iter(ns + "t"))
                   for si in ET.fromstring(zf.read("xl/sharedStrings.xml"))]
        root = ET.fromstring(zf.read(sheet))
        n = 0
        for row in root.iter(ns + "row"):
            rownum = int(row.get("r"))
            if rownum == 1:
                continue
            values = {c.get("r"): c.findtext(ns + "v") for c in row.iter(ns + "c")}
            if not values.get(f"A{rownum}"):
                continue
            key = strings[int(values[f"A{rownum}"])]
            require(data[key]["sheet_row"] == rownum, f"XML row {key}")
            for col, var in [("W", "value"), ("X", "previous")]:
                amount = number(values.get(f"{col}{rownum}"))
                # Excel stores binary floats. Allow less than a tenth of one Canadian cent.
                val = data[key][var]
                ok = (amount == val or (val is not None and amount is not None and
                      abs(val - amount) < D("0.000000001") and
                      all((val > t) == (amount > t) for t in CUTS)))
                require(ok, f"XML amount {key} {var}")
            n += 1
    require(n == len(data), "missing rows in XML check")


def book(path, lang):
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    ws = wb.worksheets[-1]
    require(ws.title == {"en": "MPI 2025 Data", "fr": "Données IGP 2025"}[lang], "sheet changed")
    rows = []
    for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
        require(isinstance(row[0], str), "retain printed identifier")
        def category(col):
            v = row[col]
            if lang == "fr":
                return FRENCH[v]
            return {"Under construction": "Under Construction", "In review": "In Review"}.get(v, v)
        rows.append(dict(sheet_row=i, key=row[0], region={"Qc": "QC", "YK": "YT"}.get(row[4], row[4]),
                         status=category(19), prior=category(20), movement=category(21),
                         value=number(row[22]), previous=number(row[23]),
                         industry=category(24), energy=category(28) or None))
    data = index(rows, "key")
    check_xml(path, {"en": "xl/worksheets/sheet4.xml", "fr": "xl/worksheets/sheet3.xml"}[lang], data)
    wb.close()
    return {k: {f: v for f, v in r.items() if f != "sheet_row"} for k, r in data.items()}


def mpi(base):
    en, fr = [book(base / f"MPI_2025_Active_Projects_{s}.xlsx", s) for s in ("en", "fr")]
    require(en.keys() == fr.keys(), "identifier mismatch")
    for k, r in en.items():
        require(r == fr[k], f"bilingual discrepancy {k} {r} {fr[k]}")
        require(r["value"] is not None and r["value"] > 0, "unknown current amount")
    rows = list(en.values())
    require(len(rows) == 474 and fmt(sum(r["value"] for r in rows)/1000, 1) == "636.6", "summary tie")
    save_ranks(10, [r["key"] for r in rows if r["region"] in ("ON", "SK", "MB")
                    and r["value"] > 100 and r["energy"] == "Electricity"])
    totals, previous = [], []
    for dim in ["region", "industry", "status", "movement", "all"]:
        subset = group(rows, dim) if dim != "all" else {"Canada": rows}
        for label, records in sorted(subset.items()):
            for cut in (0,) + CUTS:
                passed = [r["value"] for r in records if r["value"] > cut]
                totals.append(dict(dimension=dim, level=label, strict_gt_million=cut, records=len(passed),
                                   value_million=fmt(sum(passed), 9),
                                   at_boundary=sum(r["value"] == cut for r in records)))
    for (mv, prior), records in sorted(group(rows, "movement", "prior").items()):
        pairs = [r for r in records if r["previous"] is not None]
        previous.append(dict(movement=mv, prior=prior or "blank", records=len(records), paired=len(pairs),
                             paired_prior_m=fmt(sum(r["previous"] for r in pairs), 9),
                             paired_current_m=fmt(sum(r["value"] for r in pairs), 9),
                             higher=sum(r["value"] > r["previous"] for r in pairs),
                             lower=sum(r["value"] < r["previous"] for r in pairs),
                             crossed_up=sum(r["previous"] <= 100 < r["value"] for r in pairs),
                             crossed_down=sum(r["value"] <= 100 < r["previous"] for r in pairs)))
    save(OUT / "mpistock.csv", totals)
    save(OUT / "mpipairs.csv", previous)


def prices(base):
    data = {}
    for table, vector, name, uom in [("18100005", "v41693271", "cpi", "2002=100"),
                                      ("36100130", "v62471008", "gfcf", "2017=100")]:
        with zipfile.ZipFile(base / (table + ".zip")) as zf, zf.open(table + ".csv") as src:
            rows = csv.DictReader(io.TextIOWrapper(src, "utf-8-sig", newline=""))
            values = index([r for r in rows if r["VECTOR"] == vector], "REF_DATE")
        for year in range(1990, 2026):
            if str(year) not in values:
                continue
            r = values[str(year)]
            require(r["GEO"] == "Canada" and r["UOM"] == uom and D(r["VALUE"]) > 0, vector)
            data.setdefault(year, dict(year=year))[name] = r["VALUE"]
    save(OUT / "prices.csv", [data[y] for y in sorted(data) if len(data[y]) == 3])


if __name__ == "__main__":
    mpi(Path(sys.argv[1]))
    prices(Path(sys.argv[1]))
