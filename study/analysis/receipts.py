"""Verify held snapshots or retrieve a new, hash-checked local collection.

Example: python -B analysis/receipts.py --retrieve --only N2024.html B199
A changed publisher response is reported and kept separate. Pinned bytes are never replaced.
"""
import argparse
from collections import Counter
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from common import ROOT, SOURCES, RECORDS, digest, index, load_json, read_csv, require, save

READER = SOURCES / "local"
MONITOR = "https://documentcentre.ey.com/api/ManageDoc/FetchDocumentFromBlob"
LIBRARY = SOURCES / "editions.csv"


def catalogue():
    regs = read_csv(SOURCES / "manifest.csv")
    for r in regs:
        require(re.fullmatch(r"[\w.-]+", r["filename"]), r["filename"])
        yield dict(identifier=r["filename"], publisher=r["collection"], jurisdiction=r["group"],
                   locator="Source file. See collection-specific tables and methods.", release="snapshot",
                   url=r["url"], retrieved=r["retrieved"], sha256=r["sha256"])
    for folder in sorted(RECORDS.iterdir()):
        if not (folder / "sources.csv").is_file():
            continue
        for r in read_csv(folder / "sources.csv"):
            key = r["source_id"]
            require(re.fullmatch(r"[A-Z]\d{3,4}", key) and key[0] == folder.name, key)
            yield dict(identifier=key, **{k: r[k] for k in
                       ("publisher","jurisdiction","locator","release","url","retrieved","sha256")})


def original_name(root, key):
    if not re.fullmatch(r"[A-Z]\d{3,4}", key):
        return root / "raw" / key
    if key.startswith("H"):
        key = "B199" if int(key[1:]) <= 20 or int(key[1:]) >= 46 else "B481"
    files = list((root / key[0] / "raw").glob(key + ".*"))
    require(len(files) == 1, (key, files))
    return files[0]


def link(src, dst):
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        try:
            dst.hardlink_to(src)
        except OSError:
            shutil.copyfile(src, dst)


@lru_cache(None)
def hash_once(device, inode, size, changed, path_placeholder=None):
    return digest(LOCATIONS[(device, inode, size, changed)])


LOCATIONS = {}


def fingerprint(path):
    info = path.stat()
    key = (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns)
    LOCATIONS[key] = path
    return hash_once(*key)


def snapshot_path(root, row, ext):
    k = row["identifier"]
    return (root / "cases" / (k + ext) if re.fullmatch(r"[A-Z]\d{3,4}", k)
            else root / "raw" / k)


def get(row, target, methods, root):
    """Download public bytes into a temporary folder. Protect existing originals."""
    requested = row["url"]
    remote = urlsplit(requested)
    require(remote.scheme == "https" and remote.hostname and not remote.username, row["identifier"])
    args = ["curl","--fail","--show-error","--silent","--location","--proto","=https",
            "--max-time","100","--retry","1","--max-filesize","536870912"]
    rule = methods.get(row["sha256"], {})
    if "request" in rule:
        require(remote.hostname == "documentcentre.ey.com" and
                rule["request"]["EngagementId"] == 2, requested)
        requested = MONITOR
        args += ["--header", "Content-Type: application/json",
                 "--data-binary", json.dumps(rule["request"])]
    if "referer" in rule:
        args += ["--referer", rule["referer"], "--cookie", ""]
    with TemporaryDirectory(dir=root) as td:
        tmp = Path(td) / "download"
        run = subprocess.run([*args, "--output", str(tmp), "--url", requested], capture_output=True)
        if run.returncode or not tmp.exists():
            return f"fetch error {run.returncode}"
        got = fingerprint(tmp)
        if got != row["sha256"]:
            link(tmp, root / "changed" / (row["identifier"] + "-" + got))
            return f"changed {got}"
        link(tmp, target)
        return ""


def register_row(r, target, home):
    return dict(id=r["identifier"],jurisdiction=r["jurisdiction"],publisher=r["publisher"],
                url=r["url"],release=r["release"] or "undated",retrieved=r["retrieved"],
                period=r["release"] or "undated",geography="See cited source",
                measure="Archival receipt",unit="file",scale="one",status="pinned",
                locator=r["locator"],snapshot=str(target.relative_to(home)),sha256=r["sha256"])


def run(args):
    rows = list(catalogue())
    by_id = index(rows,"identifier")
    folder = args.destination
    folder.mkdir(parents=True, exist_ok=True)
    if args.import_held:
        require(not args.only, "assemble the complete file list from the retained originals")
        editions = []
        for row in rows:
            k = row["identifier"]
            p = original_name(args.import_held, k)
            require(fingerprint(p) == row["sha256"], k)
            ext = p.suffix if re.fullmatch(r"[A-Z]\d{3,4}", k) else ""
            editions.append(dict(identifier=k, extension=ext, bytes=p.stat().st_size))
            link(p, snapshot_path(folder, row, ext))
        save(LIBRARY, editions)
    edition = index(read_csv(LIBRARY),"identifier")
    require(edition.keys() == by_id.keys(), "receipt list differs from source list")
    if args.only:
        require(set(args.only) <= by_id.keys(), set(args.only)-by_id.keys())
        rows = [by_id[k] for k in args.only]
    extras = load_json(SOURCES / "retrieval.json")
    complete, ab_ca, problems, cache = [], [], [], {}
    for row in rows:
        k = row["identifier"]
        ext = edition[k]["extension"]
        require(not ext or re.fullmatch(r"\.[a-zA-Z0-9]{1,8}", ext), ext)
        p = snapshot_path(folder, row, ext)
        sha = row["sha256"]
        if args.retrieve and not p.exists():
            if sha in cache:
                link(cache[sha], p)
            else:
                err = get(row, p, extras, folder)
                if err:
                    problems.append(dict(identifier=k, problem=err))
                    continue
        if not p.is_file() or p.stat().st_size != int(edition[k]["bytes"]) or fingerprint(p) != sha:
            problems.append(dict(identifier=k, problem="missing or wrong local version"))
            continue
        cache[sha] = p
        record = register_row(row, p, folder)
        complete.append(record)
        if row["jurisdiction"] in ("AB", "CA"):
            ab_ca.append(record)
    if complete:
        save(folder / "available.csv", complete)
    if ab_ca:
        saved = folder / "federal-alberta.csv"
        save(saved, ab_ca)
        subprocess.run([sys.executable, "-B", str(ROOT/"docs/tools/check_sources.py"), str(saved)],
                       check=True)
    save(folder/"problems.csv", problems, ["identifier", "problem"])
    print(f"{len(complete)}/{len(rows)} receipts verified, {len(cache)} distinct byte streams, "
          f"{len(ab_ca)} AB or CA register entries, {len(problems)} unresolved.")
    if problems:
        raise SystemExit(f"See {folder/'problems.csv'}. Do not accept replacement bytes silently.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, default=READER)
    parser.add_argument("--only", nargs="+", metavar="SOURCE")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--retrieve", action="store_true", help="Fetch missing public records using curl.")
    mode.add_argument("--import-held",type=Path,help="For curators with the internal acquisition tree.")
    run(parser.parse_args())
