"""Re-create the AUC title screen, notice dates and order ledger from downloaded files.

The archived decisions are legal records. Do not publish unredacted personal
information with the extract. Historical AUC indexes can change between runs.
"""
from __future__ import annotations

import re
import subprocess
from datetime import date
from functools import cache
from pathlib import Path

from common import D, INPUTS, REVIEW, SOURCES, index, load_json, norm, read_csv, require, save

TERMS = re.compile(r"\b(wind|solar|photovoltaic)\b", re.I)
FILTER = re.compile(
    r"extension|amend|alterations?|transfers?|costs? award|costs? ruling|connection|cancel|"
    r"variance|sharing|review of|letter of enquir|compliance|final project update|transmission line|iso rule", re.I)
OUTPUT = INPUTS / "auc"
LINKS = SOURCES / "auc"
URL = "https://prd-api-efiling20.auc.ab.ca/Anonymous/DownloadPublicDocumentAsync/"
RECOVER = {"29985", "27589", "27582", "29945", "29101"}
INITIAL = {"approval", "partial", "refusal"}


@cache
def pdf(raw, key):
    text = subprocess.check_output(["pdftotext", "-layout", str(raw / f"auc{key}.pdf"), "-"])
    return norm(text.decode("utf8"))


def matches(rows):
    for v in rows:
        if v["Document type"] != "Decision report" or v["Year issued"] not in ("2023", "2024", "2025"):
            continue
        if TERMS.search(v["Application description"]):
            yield v


def screen(all_rows, coded):
    lines = []
    for v in matches(all_rows):
        key = v["Document link"]
        title = norm(v["Application description"])
        m = FILTER.search(v["Application description"])
        recovered = v["Proceeding ID"] in RECOVER
        inspected = not m or recovered
        require(inspected == (key in coded), f"title drift at {key}")
        lines.append(dict(decision=key, issued=v["Date Issued"], description=title,
                          exclusion_hit=m[0] if m else "", rechecked=int(recovered),
                          scope=coded[key]["outcome"] if inspected else "title_exclusion",
                          report=URL + v["eFiling document ID"]))
    require(len(lines) == len(index(lines, "decision")), "duplicate report")
    return lines


def order_rows(raw, by_key):
    """Read only the operative clauses, never expert estimates or claim totals."""
    out = []
    for mapping in read_csv(LINKS / "award-links.csv"):
        k, role, initial = [mapping[s] for s in ("cost_file", "role", "initial_file")]
        full = pdf(raw, k)
        start = full.lower().rfind("orders as follows")
        require(start > 0 and initial in full.replace("-", "") if role not in {"variance", "cost_review", "correction"}
                else start > 0, f"order context lost at {k}")
        after = full[start:]
        amounts = re.findall(r"(?:in the total amount of |reimburse PACE Bang Energy LP the amount of )"
                             r"\$([0-9,]+\.\d{2})", after)
        payees = mapping["payee_codes"].split("|")
        require(len(amounts) == len(payees), f"clause count mismatch at {k}")
        for n, (amt, code) in enumerate(zip(amounts, payees), 1):
            signed = D(amt.replace(",", "")) * (-1 if role == "correction" else 1)
            out.append(dict(initial_file=initial, order=k, date=by_key[k]["Date Issued"], role=role,
                            locator=f'¶{mapping["order_paragraph"]}({n})', beneficiary=code,
                            signed_cad=signed, source=URL + by_key[k]["eFiling document ID"]))
    # The Caroline interim award was made by letter. The final reasons
    # restate the amount and the date at paragraphs 2 and 28.
    k = "29724-D01-2025"
    s = pdf(raw, k)
    a = re.search(r"interim costs amount of \$([0-9,]+[.]\d\d) awarded", s)
    require(a and "November 1, 2024" in s and "$323,616.76" in s, "Caroline interim ruling")
    out.append(dict(initial_file="28295", order=k, date="2024-11-01", role="interim",
                    locator="¶¶2, 28 (prior ruling)", beneficiary="local_group",
                    signed_cad=D(a[1].replace(",", "")), source=URL + by_key[k]["eFiling document ID"]))
    return sorted(out, key=lambda t: (t["date"], t["order"], t["locator"]))


def get_extracts(raw, output=OUTPUT):
    raw = Path(raw)
    table = load_json(raw / "AUCdata") + load_json(raw / "AUCpart1")
    notices = load_json(raw / "AUCn")
    current = load_json(raw / "AUCc")
    require(len(table) == 5000 and len(notices) == 2400, "index vintage changed")
    by_key = {x["Document link"]: x for x in table}
    coded = index(read_csv(REVIEW / "auc-first.csv"), "decision")
    applications = index(read_csv(LINKS / "process.csv"), "initial_file")
    selected = set(coded)
    screened = screen(table, coded)
    save(output / "titles.csv", screened)
    clocks, hearing_index = [], []
    for d, row in coded.items():
        s = pdf(raw, d)
        if row["outcome"] not in INITIAL:
            continue
        key = d[:5]
        when = by_key[d]["Date Issued"]
        reasons = "29312-D02-2025" if key == "29312" else d
        require(row["request_passage"] in pdf(raw, reasons), f"missing quotation at {d}")
        if key in applications:
            stamp = date.fromisoformat(applications[key]["date"])
            require(f"{stamp:%B} {stamp.day}, {stamp.year}" in s, f"check filing at {d}")
        hits = [r for r in notices if r["Proceeding ID"] == key and
                r["Document type"] == "Notice of application" and
                r["Date Issued"] <= when and "cost" not in r["Application description"].lower()]
        hearings = sorted([r for r in notices if r["Proceeding ID"] == key and
                           r["Document type"] == "Notice of hearing" and r["Date Issued"] <= when],
                          key=lambda h: h["Date Issued"])
        for rank, entry in enumerate(hearings, 1):
            k = entry["Document link"]
            dt = date.fromisoformat(entry["Date Issued"])
            body = pdf(raw, k)
            require((key in body and "hearing" in body.lower()) or k == "27240-F0055", k)
            check = f"{dt:%B} {dt.day}, {dt.year}" in body
            hearing_index.append(dict(initial_file=key, document=k, sequence=rank, date=dt,
                                     date_basis="index and PDF" if check else "index only",
                                     description=norm(entry["Application description"]),
                                     url=URL + entry["eFiling document ID"]))
            selected.add(k)
        if not hits:
            continue
        item = min(hits, key=lambda r: r["Date Issued"])
        notice_id = item["Document link"]
        z = pdf(raw, notice_id)
        dt = date.fromisoformat(item["Date Issued"])
        check = f"{dt:%B} {dt.day}, {dt.year}" in z and key in z
        clocks.append(dict(initial_file=key, notice=notice_id, date=dt,
                           date_basis="index and PDF" if check else "index only",
                           url=URL + item["eFiling document ID"]))
        selected.add(notice_id)
    save(output / "notices.csv", sorted(clocks, key=lambda t: t["notice"]))
    save(output / "hearing-index.csv", sorted(hearing_index, key=lambda t: (t["initial_file"],t["sequence"])))
    awards = order_rows(raw, by_key)
    save(output / "orders.csv", awards)
    selected |= {x["order"] for x in awards}
    selected |= {x["source_id"] for x in read_csv(LINKS / "later.csv")} - {"AUCc"}
    registration = [x for x in current if x["Application"] == "30067-A001"]
    require(len(registration) == 1 and registration[0]["Registration date"] == "2025-05-27" and
            "Eastervale" in registration[0]["Description"], "Eastervale current application changed")
    records = []
    for row in table + notices:
        k = row["Document link"]
        # 30380 has two closure letters under the same key. The reasoned one
        # records private settlement. The short notice 846355 adds no amount.
        if k == "30380-D01-2025" and row["eFiling document ID"] == "846355":
            continue
        if k not in selected:
            continue
        records.append(dict(source_id=k, date=row["Date Issued"], document_type=row["Document type"],
                            proceeding=row["Proceeding ID"], url=URL + row["eFiling document ID"]))
    require(len(records) == len(selected) == len(index(records, "source_id")), "missing AUC file")
    save(output / "documents.csv", sorted(records, key=lambda t: t["source_id"]))


if __name__ == "__main__":
    import sys
    get_extracts(Path(sys.argv[1]))
