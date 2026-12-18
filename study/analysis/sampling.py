"""A reproducible draw, with hashed ranks instead of a copy of a commercial inventory."""
import hashlib

from common import INPUTS, require, save


def rank(slot, identifier):
    material = f"ca-2015-study-v1|{slot}|{identifier}".encode("utf-8")
    return hashlib.sha256(material).hexdigest()


def save_ranks(slot, identifiers):
    ids = list(identifiers)
    require(len(ids) == len(set(ids)) and len(ids), "no candidates or duplicated candidate")
    hashes = sorted(rank(slot, key) for key in ids)
    save(INPUTS / "sampling" / f"{slot}.csv",
         (dict(slot=slot, position=i, sha256=h) for i, h in enumerate(hashes, 1)))


def report():
    from common import SOURCES, RESULTS, index, read_csv, group
    decisions = group(read_csv(SOURCES / "decisions.csv"), "slot")
    out = []
    for slot in ("9", "10", "11", "12"):
        rows = read_csv(INPUTS / "sampling" / f"{slot}.csv")
        chosen = index(decisions[slot], "position")
        require(sorted(map(int, chosen)) == list(range(1,len(chosen)+1)), "skipped a rank")
        require([r["sha256"] for r in rows] == sorted({r["sha256"] for r in rows}), "rank order")
        for j, r in enumerate(rows, 1):
            require((r["slot"], r["position"]) == (slot, str(j)), "rank continuity")
            d = chosen.get(str(j))
            if d:
                require(rank(slot,d["source_id"]) == r["sha256"], "draw mismatch")
                out.append(dict(**d, pool_size=len(rows), sha256=r["sha256"]))
        out.append(dict(slot=slot, position=f"{len(chosen)+1}–{len(rows)}", source_id="",
                        disposition="not reviewed", study_id="",
                        reason="Review ended after recorded candidates. No inference about later ranks",
                        pool_size=len(rows), sha256=""))
    save(RESULTS / "registry" / "pilot-draw.csv", out)


if __name__ == "__main__":
    report()
