"""Verify an edition without refreshing inputs or regenerating editorial approvals."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote
from common import ROOT, RESULTS, SOURCES, REVIEW, RECORDS, read_csv, index, digest, require
from receipts import catalogue

def run(*args,cwd=ROOT):
    proc=[sys.executable,"-B",*map(str,args)]
    print("Checking"," ".join(proc[2:]),flush=True)
    subprocess.run(proc,check=True,cwd=cwd,env={**os.environ,"PYTHONOPTIMIZE":"",
         "MPLCONFIGDIR":str(ROOT/"build/matplotlib"),"XDG_CACHE_HOME":str(ROOT/"build/cache")})

def references():
    lookup=index(list(catalogue()),"identifier")
    editions=index(read_csv(SOURCES/"editions.csv"),"identifier")
    require(lookup.keys()==editions.keys() and len(lookup)==3505,"source files")
    for k,r in lookup.items():
        require(re.fullmatch(r"[a-f0-9]{64}",r["sha256"]) and r["url"].startswith("https://"),k)
        require(int(editions[k]["bytes"])>0,k)
    require(len({x["sha256"] for x in lookup.values()})==1406,"distinct streams")
    for name in ("sources","measures"):
        require(digest(RECORDS/("E/"+name+".csv"))==digest(ROOT/("analysis/economics/"+name+".csv")),name)
    for path in ["law-1/submission.sha256","law-2/SHA256SUMS","auc-independent/SHA256SUMS",
                 "reading/key.sha256","reading/release/answer.sha256"]:
        p=REVIEW/path
        for line in p.read_text().splitlines():
            h,name=line.split(maxsplit=1)
            require(digest(p.parent/name)==h,name)
    files=[p for p in ROOT.rglob("*.md") if not set(p.relative_to(ROOT).parts)&{"docs","local","build",".git",".venv","node_modules"}]
    n=0
    for p in files:
        text=p.read_text(encoding="utf8")
        for x in re.findall(r"\]\(([^ )]+)\)",text)+re.findall(r"^\[[^\]]+\]:\s+([^\s]+)",text,re.M):
            if x.startswith(("https:","http:","<https:","mailto:")):
                continue
            name,_,anchor=unquote(x).partition("#")
            dest=(p.parent/name).resolve() if name else p
            require(dest.is_relative_to(ROOT) and dest.is_file(),(p,x))
            if anchor and dest.parent.name=="evidence":
                require(anchor.upper() in lookup and "## "+anchor.upper()+"\n" in dest.read_text(),x)
            n+=1
    print(n,"local references in",len(files),"Markdown files.",len(lookup),"edition records")
    for folder in ["cases","exposure","minerals","review","decisions"]:
        for p in (RESULTS/folder).glob("*.csv"):
            for x in read_csv(p):
                for key in ("sources","cost_sources","source"):
                    refs=x.get(key)
                    if refs and re.fullmatch(r"[A-Z]\d{3,4}(\|[A-Z]\d{3,4})*",refs):
                        require(set(refs.split("|"))<=lookup.keys(),(p.name,refs))

def raw():
    held=SOURCES/"local"
    run("analysis/receipts.py")
    run("analysis/audit_registries.py","--raw",held/"raw")
    run("analysis/audit_awards.py","--raw",held/"raw")
    run("analysis/audit_mine.py","--pdf",held/"cases","--fx",held/"raw/FXA.json")
    run("analysis/audit_economics.py","--tables","analysis/economics","--raw",held/"cases")
    run("analysis/audit_generation.py")

def media():
    import fitz
    with fitz.open(ROOT/"build/brief.pdf") as f:
        require(len(f)==len(f.get_toc())==8,"document pages")
        n=0
        for p in f:
            require(len(p.get_text().split())>145,p.number)
            for block in p.get_text("blocks"):
                require(15<=block[0]<block[2]<598 and 10<block[1]<block[3]<782,block[:4])
            for link in p.get_links():
                require(link["uri"].startswith("https://"),link)
                n+=1
        require(n==32,n)
    s=(ROOT/"build/study.html").read_text()
    x=json.loads(s.split('id="payload" type="application/json">')[1].split('</script>')[0])
    require(x["tables"]["results/cases/sources.csv"]==read_csv(RESULTS/"cases/sources.csv"),"viewer sources")
    require(x["docs"]["README.md"].count("data:image/png;base64,")==4,"viewer images")
    require("class=\"repository\"" not in x["docs"]["README.md"],"missing viewer link")
    print("Digital edition",len(x["docs"]),"documents",len(x["tables"]),"tables. 8 PDF pages and",n,"links.")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--originals",action="store_true",help="Also check all locally held originals. No downloads.")
    p.add_argument("--media",action="store_true",help="Check PDF and HTML after building with --publish.")
    args=p.parse_args()
    if not __debug__:raise RuntimeError("Run without -O")
    if not (ROOT/"build/projects.sqlite").is_file():run("analysis/database.py")
    references()
    run("-m","unittest","discover","-s","tests")
    run("-m","unittest",cwd=ROOT/"analysis/economics")
    run("docs/tools/check_release.py")
    if args.originals:raw()
    if args.media:media()
    run("docs/tools/check_release.py",".")
    print("Release checks passed.")
