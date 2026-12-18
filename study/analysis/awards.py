"""Measure nominal procedural cost awards. They are transfers, not loss."""
from statistics import median

from common import D, INPUTS, RESULTS, fmt, group, index, read_csv, require, save

AUC = INPUTS / "auc"
ADDITIONAL = {"cost_review", "variance"}


def add(rows):
    return sum((D(r["signed_cad"]) for r in rows), D(0))


def calculate(plant_names):
    rows = read_csv(AUC / "orders.csv")
    documents = index(read_csv(AUC / "documents.csv"), "source_id")
    seen = set()
    for r in rows:
        key = (r["order"], r["locator"])
        require(key not in seen, f"duplicated clause {key}")
        seen.add(key)
        require(r["role"] in ADDITIONAL | {"initial", "initial_balance", "interim", "correction"},
                f"unknown cost role {key}")
        require((D(r["signed_cad"]) < 0) == (r["role"] == "correction"), f"order sign {key}")
        require(r["source"] == documents[r["order"]]["url"], f"order source {key}")
        require(r["date"] == documents[r["order"]]["date"] or
                (r["order"], r["role"]) == ("29724-D01-2025", "interim"), f"order date {key}")
    by_file = group(rows, "initial_file")
    require(all(k in plant_names for k in by_file), "unmapped cost award")
    breakdown = []
    for k, entries in sorted(by_file.items()):
        role = group(entries, "role")
        require(bool(role["interim"]) == bool(role["initial_balance"]), f"interim and balance {k}")
        initial = add([r for r in entries if r["role"] not in ADDITIONAL])
        additional = add([r for r in entries if r["role"] in ADDITIONAL])
        require(initial + additional == add(entries), f"principal identity {k}")
        breakdown.append(dict(initial_file=k, plant=plant_names[k],
                              original_orders_cad=fmt(add(role["initial"])),
                              interim_cad=fmt(add(role["interim"])),
                              balances_cad=fmt(add(role["initial_balance"])),
                              correction_cad=fmt(add(role["correction"])),
                              initial_net_cad=fmt(initial), later_review_cad=fmt(additional),
                              total_cad=fmt(initial + additional),
                              documents="|".join(sorted({e["order"] for e in entries}))))
    save(RESULTS / "auc/awards-by-file.csv", breakdown)
    out = []
    for scope, items in (
        ("initial including corrections", [x for x in rows if x["role"] not in ADDITIONAL]),
        ("additional review proceedings", [x for x in rows if x["role"] in ADDITIONAL]),
        ("all linked orders", rows)
    ):
        values = [add(subset) for subset in group(items, "initial_file").values()]
        out.append(dict(scope=scope, original_files=len(values), distinct_documents=len({r["order"] for r in items}),
                        items=len(items), net_cad=fmt(sum(values)), median_per_file_cad=fmt(median(values)),
                        smallest_file_cad=fmt(min(values)), largest_file_cad=fmt(max(values))))
    save(RESULTS / "auc/awards-summary.csv", out)
    categories = []
    for key, entries in sorted(group(rows, "beneficiary").items()):
        categories.append(dict(payee=key, distinct_files=len(group(entries, "initial_file")),
                               items=len(entries), net_cad=fmt(add(entries))))
    save(RESULTS / "auc/awards-by-beneficiary.csv", categories)
    require(sum(D(i["net_cad"]) for i in categories) == add(rows), "payee aggregation")


if __name__ == "__main__":
    from common import REVIEW
    calculate({r["decision"][:5]: r["plant"] for r in read_csv(REVIEW / "auc-first.csv")
               if r["outcome"] in ("approval", "partial", "refusal")})
