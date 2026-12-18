"""Rebuild all checked analytical products from the committed inputs, fully offline."""
from common import ROOT
import argparse
import os
import subprocess
import sys

TASKS=("national","registries","sampling","alberta","rulings","hearings","contrasts","awards","mine","minerals",
       "economics/calculate","gateway/check_numbers","casebook","paired","decisions","courts","impacts",
       "guide","links","figures","database")

def run(tasks):
    for name in tasks:
        print("Building "+name,flush=True)
        subprocess.run([sys.executable,"-B","analysis/"+name+".py"],check=True,cwd=ROOT,
                       env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","PYTHONHASHSEED":"0","PYTHONOPTIMIZE":""})

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish",action="store_true",help="Also prepare the local HTML and PDF. No upload.")
    args=parser.parse_args()
    run(TASKS)
    if args.publish:
        run(["reader","brief"])
