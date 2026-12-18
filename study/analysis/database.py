"""Build a portable SQLite edition with exact source text and explicit join keys."""
from common import ROOT, RESULTS, INPUTS, REVIEW, SOURCES, read_csv, require, digest
from pathlib import Path
from hashlib import sha256
import csv
import re
import sqlite3
import argparse

KEYS={"projects":"project_id","actions":"record_id","events":"record_id","measures":"record_id",
      "searches":"record_id","evidence":"source_id","review_actions":"item","auc_rulings":"initial_file",
      "decisions_decisions":"event_id","decisions_participants":"item","review_judicial_events":"record_id"}
CORE={"cases":"projects","sources":"evidence","events":"events","actions":"actions",
      "measures":"measures","searches":"searches"}
CASE_TABLES=("actions","events","measures","searches")

def quote(name):
    return '"'+name.replace('"','""')+'"'

def table_name(path):
    if path.parent==RESULTS/"cases" and path.stem in CORE:
        return CORE[path.stem]
    return re.sub(r"[^a-z0-9_]", "_", (path.parent.name+"_"+path.stem).lower())

def import_table(db,path,name):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows=csv.reader(f)
        header=next(rows)
        definitions=[]
        for col in header:
            typ="TEXT"
            if KEYS.get(name)==col:
                typ+=" PRIMARY KEY NOT NULL"
            if col=="project_id" and name in CASE_TABLES:
                typ+=" NOT NULL REFERENCES projects(project_id)"
            definitions.append(quote(col)+" "+typ)
        db.execute("CREATE TABLE "+quote(name)+" ("+", ".join(definitions)+")")
        db.executemany("INSERT INTO "+quote(name)+" VALUES ("+",".join("?" for _ in header)+")",rows)
    n=db.execute("SELECT COUNT(*) FROM "+quote(name)).fetchone()[0]
    db.execute("INSERT INTO catalogue VALUES (?,?,?,?)",(name,str(path.relative_to(ROOT)),n,digest(path)))
    if name in CASE_TABLES:
        db.execute(f"CREATE INDEX {name}_files ON {name}(project_id)")

def person_key(label,kind):
    return "P-"+sha256((kind+"\x1f"+label).encode("utf8")).hexdigest()[:16]

def build(output):
    output.parent.mkdir(exist_ok=True,parents=True)
    db=sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("CREATE TABLE catalogue(table_name TEXT PRIMARY KEY,path TEXT UNIQUE,records INTEGER,sha256 TEXT)")
    paths=sorted(RESULTS.glob("*/*.csv"),key=lambda p:(table_name(p)!="projects",str(p)))
    for path in paths:
        import_table(db,path,table_name(path))
    for p in [INPUTS/"auc/orders.csv",INPUTS/"national/prices.csv",REVIEW/"consultation/rulings.csv",
              REVIEW/"consultation/supplementary-rulings.csv",SOURCES/"manifest.csv",SOURCES/"editions.csv",
              *(ROOT/"analysis/economics"/(k+".csv") for k in ("cash_flows","results","prices","market","monthly_inputs","timing"))]:
        import_table(db,p,table_name(p))
    db.executescript("""
        CREATE TABLE actor_labels(actor_id TEXT PRIMARY KEY, actor TEXT NOT NULL,
                      actor_class TEXT, UNIQUE(actor,actor_class));
        CREATE TABLE action_actor(record_id TEXT PRIMARY KEY REFERENCES actions,
                      actor_id TEXT NOT NULL REFERENCES actor_labels);
        CREATE TABLE project_regions(project_id TEXT REFERENCES projects, area TEXT NOT NULL, PRIMARY KEY(project_id,area));
        CREATE TABLE records(record_id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects, kind TEXT NOT NULL);
        CREATE TABLE citations(record_id TEXT REFERENCES records, source_id TEXT REFERENCES evidence, PRIMARY KEY(record_id,source_id));
        CREATE INDEX sources_to_records ON citations(source_id);
        CREATE INDEX records_by_file ON records(project_id);
        CREATE INDEX actions_by_period ON actions(administration,actor_class,stance);
        CREATE INDEX events_by_date ON events(project_id,date);
        CREATE INDEX evidence_by_hash ON evidence(sha256);
    """)
    for r in read_csv(RESULTS/"cases/cases.csv"):
        db.executemany("INSERT INTO project_regions VALUES (?,?)",((r["project_id"],p) for p in r["province"].split("|")))
    for tab in ("projects",*CASE_TABLES):
        for r in read_csv(RESULTS/"cases"/(("cases" if tab=="projects" else tab)+".csv")):
            project=r["project_id"]
            key=r.get("record_id",project)
            db.execute("INSERT INTO records VALUES (?,?,?)",(key,project,tab))
            if tab=="actions":
                actor=person_key(r["actor"],r["actor_class"])
                db.execute("INSERT OR IGNORE INTO actor_labels VALUES (?,?,?)",(actor,r["actor"],r["actor_class"]))
                db.execute("INSERT INTO action_actor VALUES (?,?)",(key,actor))
            if "sources" in r:
                db.executemany("INSERT INTO citations VALUES (?,?)",((key,src) for src in r["sources"].split("|")))
    db.executescript("""
        CREATE VIEW interventions AS SELECT a.*, b.actor_id, c.item, c.reviewed_grade, c.resolution,
            c.reason AS review_reason,c.sources AS reviewed_sources,
            d.event_id AS linked_decision,d.decision_date,d.decision
            FROM actions a JOIN action_actor b USING(record_id)
            LEFT JOIN review_actions c ON c.record_id=a.record_id
            LEFT JOIN decisions_participants d ON d.item=c.item;
        CREATE VIEW cited_sources AS SELECT r.project_id,r.kind,c.record_id,e.*
            FROM records r JOIN citations c USING(record_id) JOIN evidence e USING(source_id);
        CREATE VIEW regional_files AS SELECT r.area,p.project_id,p.short_name,p.sector,p.cohort,p.screen,p.case_status
            FROM projects p JOIN project_regions r USING(project_id);
        CREATE VIEW dated_measures AS SELECT project_id,as_of,measure,CAST(value AS REAL) AS numeric_value,
            unit,currency,basis,scope,sources FROM measures;
        CREATE VIEW regulatory_costs AS SELECT a.plant,a.organized,a.outcome,a.year,a.initial_file,
            b.total_cad,b.documents FROM auc_rulings a LEFT JOIN auc_awards_by_file b USING(initial_file);
    """)
    require(db.execute("PRAGMA integrity_check").fetchone()==("ok",),"Database consistency")
    require(not db.execute("PRAGMA foreign_key_check").fetchall(),"Database foreign keys")
    for table,key in [("interventions","actions"),("regulatory_costs","auc_rulings")]:
        require(db.execute("SELECT COUNT(*) FROM "+table).fetchone()==db.execute("SELECT COUNT(*) FROM "+key).fetchone(),table)
    require(db.execute("SELECT count(DISTINCT linked_decision) FROM interventions").fetchone()[0]==20,"decision link")
    db.commit()
    tmp=output.with_suffix(".working")
    if tmp.exists():
        raise FileExistsError(tmp)
    target=sqlite3.connect(tmp)
    db.backup(target)
    target.close()
    tmp.replace(output)
    print("SQLite imported",db.execute("SELECT count(*),sum(records) FROM catalogue").fetchone(),
          "tables and rows.", db.execute("SELECT count(*) FROM citations").fetchone()[0],"source links.")
    db.close()

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,default=ROOT/"build/projects.sqlite")
    build(p.parse_args().output)
