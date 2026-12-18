"""Falsification, consistency and arithmetic checks for the December edition."""
from collections import Counter
from datetime import date
from decimal import Decimal as D
import hashlib
from pathlib import Path
import sqlite3
import statistics
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"analysis"))
from common import ROOT, RESULTS, REVIEW, INPUTS, index, read_csv, number, percent, period
from casebook import check_day, unique_positions
from database import person_key
from paired import statistics as agreement
from impacts import scaled

def read(name):
    return read_csv(RESULTS/(name+".csv"))

class Boundaries(unittest.TestCase):
    def test_time(self):
        for s,p in [("2015-11-03","pre-period"),("2015-11-04","Trudeau"),("2015-11","boundary"),
                    ("2025","boundary"),("2025-03","boundary"),("2025-03-13","Trudeau"),
                    ("2025-03-14","Carney"),("2026-12-16","Carney"),("","unknown")]:
            self.assertEqual(period(s),p)
    def test_invalid_date_and_future(self):
        for x in ("2026-12-17","2020-02-31","2015-13","2015-3",""):
            with self.assertRaises(ValueError):check_day(x)
    def test_numeric(self):
        self.assertIsNone(number(""))
        for x in ("NaN","Infinity","-Infinity"):
            with self.assertRaises(ValueError):number(x)
        self.assertEqual(percent(0,0),"")
        self.assertEqual(percent(1,8,0),"13")
        with self.assertRaises(ValueError):scaled(3,0,10)
    def test_bad_input(self):
        for text in ("a,b\n1\n","a,a\n1,2\n","a,b\n1,2,3\n"):
            with tempfile.TemporaryDirectory() as d:
                f=Path(d)/"bad.csv"; f.write_text(text)
                with self.assertRaises(ValueError):read_csv(f)
        with self.assertRaises(ValueError):index([{"a":"k"},{"a":"k"}],"a")
    def test_no_imputed_identity(self):
        self.assertNotEqual(person_key("A","labour"),person_key("A","other"))
        self.assertNotEqual(person_key("A","labour"),person_key("A and B","labour"))
    def test_kappa(self):
        x,_,_=agreement("fixture",[("a","a"),("b","a"),("a","b"),("b","b")],["a","b"])
        self.assertEqual(x["kappa"],"0.000")
        self.assertEqual(agreement("fixture",[("a","a")],["a"])[0]["kappa"],"")
    def test_overlapping_positions(self):
        def vote(s):return {"actor_class":"labour","stance":s,"project_id":"A"}
        r=unique_positions([vote("support"),vote("support"),vote("objection")])
        self.assertEqual(r["both"],{"A"})
        self.assertFalse(r["opposition"])

class Findings(unittest.TestCase):
    def test_records(self):
        for t,n in [("cases",27),("actions",436),("events",799),("measures",615),("sources",3040),("searches",131)]:
            self.assertEqual(len(read("cases/"+t)),n)
        self.assertEqual(Counter(x["screen"] for x in read("cases/cases")),{"eligible":2,"indeterminate":21,"context":4})
    def test_inventory(self):
        rows=read_csv(ROOT/"data/charts/01-inventory.csv")
        self.assertEqual([int(r["above"]) for r in rows],[359,262,185,106,25])
        for x in read("national/balance"):
            self.assertEqual(int(x["prior_n"])+int(x["added"]),sum(int(x[k]) for k in ("completed","interrupted","other_removals","active")))
        for what in ("region","industry"):
            subset=[r for r in read("national/thresholds") if r["dimension"]==what and r["strict_gt_million"]=="100"]
            self.assertEqual(sum(int(x["above"]) for x in subset),359)
    def test_boundaries(self):
        table=read("alberta/bounds")
        for r in table:
            self.assertEqual(int(r["denominator"]),sum(int(r[k]) for k in ("cancelled","completed","no_terminal_label","unresolved")))
        row,=[r for r in table if (r["method"],r["stratum"],r["from_month"],r["through_month"])==("agreed","all","12","48")]
        self.assertEqual((row["denominator"],row["lower_pct"],row["upper_pct"]),("122","9.0","11.5"))
    def test_position_counts(self):
        ids={r["project_id"] for r in read("cases/cases") if r["selection"]=="lead"}
        actions=[r for r in read("cases/actions") if r["project_id"] in ids and r["administration"] in ("Trudeau","Carney")]
        for label,want in [("Indigenous",(15,8,8)),("environmental",(15,0,0)),("labour",(4,7,2))]:
            def count(stances):return {r["project_id"] for r in actions if r["actor_class"]==label and r["stance"] in stances}
            a=count({"opposition","objection"}); b=count({"support","conditional_support"})
            self.assertEqual((len(a),len(b),len(a&b)),want)
        inst=[r for r in read("review/support-scope") if r["clear_institutional"]=="1"]
        self.assertEqual(len(inst),22)
        self.assertEqual(len(set(r["project_id"] for r in inst)),8)
    def test_review(self):
        a=read("review/actions")
        self.assertEqual((len(a),sum(r["first"]==r["second"] for r in a)),(68,55))
        r=read("decisions/participants")
        self.assertEqual(Counter(x["grade"] for x in r),{"direct":18,"substantial":9})
        for expected in [(27,20,13),(24,17,12),(19,15,11)]:
            self.assertEqual((len(r),len({x["event_id"] for x in r}),len({x["project_id"] for x in r})),expected)
            if len(r)==27:r=[x for x in r if x["position"] in ("opposition","objection")]
            else:r=[x for x in r if x["action_date"]>="2015-11-04"]
    def test_annual_refusals(self):
        r=read("auc/rulings")
        self.assertEqual(Counter(x["year"] for x in r),{"2023":12,"2024":23,"2025":16})
        self.assertEqual([sum(x["outcome"]=="refusal" and x["organized"]==k for x in r) for k in ("yes","no","unclear")],[4,3,0])
        self.assertEqual(sum(D(x["signed_cad"]) for x in read_csv(INPUTS/"auc/orders.csv")), D("4922079.32"))
    def test_clocks(self):
        rows=read("auc/notice-sequence")
        for hearing,want in [(False,[(21,322),(23,134)]),(True,[(20,322.5),(5,312)])]:
            for flag,(n,med) in zip(("yes","no"),want):
                durations=[(date.fromisoformat(x["issuance"])-date.fromisoformat(x["application_notice"])).days for x in rows
                    if x["request"]==flag and x["application_notice"] and (not hearing or x["first_hearing_notice"])]
                self.assertEqual((len(durations),statistics.median(durations)),(n,med))
    def test_valuation(self):
        for row,v,pv in zip(read("minerals/grassy-fiscal"),[19,77,160],[108,503,1137],strict=True):
            self.assertEqual(sum(int(row[k]) for k in ("alberta_tax_m","federal_tax_m","alberta_royalty_m")),v)
            self.assertEqual(int(row["npv8_2019_cad_m"]),pv)
        self.assertEqual(D(read("exposure/receipts")[0]["average_annual_million"]),round(D(24932)/30,3))
        self.assertEqual(sum(D(x["value"]) for x in read_csv(ROOT/"analysis/economics/results.csv") if x["key"]=="apmc_selected_net"),D("-1320016"))
    def test_sql(self):
        with sqlite3.connect((ROOT/"build/projects.sqlite").as_uri()+"?mode=ro",uri=True) as conn:
            self.assertEqual(conn.execute("pragma integrity_check").fetchone(),("ok",))
            self.assertEqual(conn.execute("pragma foreign_key_check").fetchall(),[])
            self.assertEqual(conn.execute("SELECT count(*), count(DISTINCT linked_decision),count(reviewed_grade) FROM interventions").fetchone(),(436,20,68))
            self.assertEqual(conn.execute("SELECT count(*) FROM cited_sources").fetchone(),(5690,))
            for p,h in conn.execute("SELECT path,sha256 FROM catalogue"):
                self.assertEqual(hashlib.sha256((ROOT/p).read_bytes()).hexdigest(),h,p)

if __name__=="__main__":unittest.main()
