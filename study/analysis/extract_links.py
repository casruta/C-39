"""Apply explicit identity decisions to the Alberta snapshot history. Do not infer money from power."""
import sys
from pathlib import Path

from common import CUTS, INPUTS, SOURCES, index, read_csv, require, save
from extract_alberta import load


def main(base):
    ids = index(load(base), "id")
    result = []
    for check in read_csv(SOURCES / "auc" / "match-review.csv"):
        keys = check["registry_ids"].split("|") if check["registry_ids"] else []
        outcome = check["link"]
        require(outcome in ("aligned","family","component","ambiguous","rejected","unresolved"), "match")
        for key in keys:
            require(int(key) in ids and (base / f"ab{key}.html").is_file(), key)
        summary = dict(first_seen="", registry_status="", first_gt_100="", first_gt_250="",
                       first_gt_500="", first_gt_1000="", first_gt_5000="", last_gt_100="")
        if outcome in ("aligned", "family"):
            require(len(keys) == 1, "joint identity")
            first = ids[int(keys[0])]
            def flag(value, cut):
                return "unknown" if value is None else "yes" if value > cut else "no"
            summary.update(first_seen=first["date"][:7], registry_status=first["final"],
                           last_gt_100=flag(first["last_cost"], 100),
                           **{f"first_gt_{cut}": flag(first["baseline"], cut) for cut in CUTS})
        result.append(dict(initial_file=check["initial_file"], **summary))
    save(INPUTS / "auc" / "matches.csv", result)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
