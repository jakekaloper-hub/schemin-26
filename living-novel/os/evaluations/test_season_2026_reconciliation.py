"""Candidate intake invariants: evidence coverage, fact arithmetic, and oracle firewall."""
import copy
import hashlib
import json
import pathlib
import re
import unittest
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[2]
LEDGER = ROOT / "weekly-ledger" / "2026_W01_W15_2_RECONCILIATION_V1.json"

def validate(data):
    errors = []
    rows = data["score_rows"]
    if data["fact_cutoff"] != "END_OF_WEEK_14" or data["manuscript_canon_cutoff"] != "END_OF_WEEK_3":
        errors.append("cutoff")
    if len(rows) != 84 or len({x["id"] for x in rows}) != 84 or Counter(x["week"] for x in rows) != Counter({i: 6 for i in range(1,15)}):
        errors.append("fixture completeness")
    by_week = defaultdict(list)
    records = defaultdict(lambda: [0,0,0,0])
    for row in rows:
        a,h = row["away"],row["home"]
        ap,hp = row["away_score_cents"],row["home_score_cents"]
        by_week[row["week"]].extend((a,h))
        if type(ap) is not int or type(hp) is not int:
            errors.append("score type")
        winner = "AWAY" if ap>hp else "HOME" if hp>ap else "TIE"
        if row["winner"] != winner or row["league_fact_status"] != "PROVIDER_DECIDED":
            errors.append("result")
        if row["initial_novel_route"] not in {"SCENE_NOW","BANK","BACKGROUND","MEMO_ONLY"} or row["route_status"] != "EDITORIAL_CANDIDATE":
            errors.append("route")
        for team,points in [(a,ap),(h,hp)]:
            records[team][3] += points
        if winner=="TIE":
            records[a][2]+=1; records[h][2]+=1
        else:
            win,lose=(a,h) if winner=="AWAY" else (h,a)
            records[win][0]+=1; records[lose][1]+=1
    if any(len(teams)!=12 or len(set(teams))!=12 or set(teams)!=set(records) for teams in by_week.values()):
        errors.append("team coverage")
    expected = {x["team"]:[x["wins"],x["losses"],x["ties"],x["points_for_cents"]] for x in data["derived_regular_season_records"]}
    if records!=expected or len(records)!=12:
        errors.append("standings arithmetic")
    if any(round(x["points_for"]*100)!=x["points_for_cents"] for x in data["derived_regular_season_records"]):
        errors.append("points units")
    cycles = data["memo_cycles"]
    if [x["cycle"] for x in cycles] != [str(i) for i in range(1,15)] + ["15.1","15.2"]:
        errors.append("cycle coverage")
    for c in cycles:
        if not all(re.fullmatch(r"[0-9a-f]{40}",c[x]) for x in ("source_commit","source_blob")) or not c["source_path"] or c["source_read_status"]!="RETRIEVED":
            errors.append("source binding")
    if cycles[-1]["source_class"]!="CONDITIONAL_PREPRODUCTION_ONLY" or cycles[-1]["result_authority"]!="SCHEDULE_ONLY_NO_RESULT" or cycles[-1]["novel_authority"]!="CANDIDATE_NO_PROMOTION":
        errors.append("conditional authority")
    q = data["quarterfinals"]
    if q["classification"] != "SCHEDULE_ONLY_ORACLE_RESULTS" or q["bye"] != "His Majesty's Blood" or q["week"]!=15:
        errors.append("quarterfinal boundary")
    if set(q)!={"week","classification","matchups","bye","reason"}:
        errors.append("unexpected quarterfinal fields")
    pairs={(x["away"],x["home"]) for x in q["matchups"]}
    if pairs!={("Seven Deadly Chins","Dr. Duckhook"),("D0nkey K0ng","Three Dreaded Snake"),("Red Leopards","Slob on my Dobb")} or len(q["matchups"])!=3:
        errors.append("quarterfinal schedule")
    for m in q["matchups"]:
        if set(m)!={"away","home","outcome"} or m["outcome"]!="UNDECIDED":
            errors.append("premature outcome or live score")
    return errors

class ReconciliationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads(LEDGER.read_text(encoding="utf-8"))

    def test_valid_candidate(self):
        self.assertEqual(validate(self.data),[])

    def test_missing_fixture_fails(self):
        d=copy.deepcopy(self.data); d["score_rows"].pop()
        self.assertIn("fixture completeness",validate(d))

    def test_duplicate_fails(self):
        d=copy.deepcopy(self.data); d["score_rows"][1]=d["score_rows"][0]
        self.assertIn("fixture completeness",validate(d))

    def test_wrong_winner_fails(self):
        d=copy.deepcopy(self.data); r=d["score_rows"][0]; r["winner"]="AWAY" if r["winner"]=="HOME" else "HOME"
        self.assertIn("result",validate(d))

    def test_missing_source_fails(self):
        d=copy.deepcopy(self.data); d["memo_cycles"][0]["source_blob"]=""
        self.assertIn("source binding",validate(d))

    def test_oracle_result_fails(self):
        d=copy.deepcopy(self.data); d["quarterfinals"]["matchups"][0]["outcome"]="HOME"
        self.assertIn("premature outcome or live score",validate(d))

    def test_live_score_fails(self):
        d=copy.deepcopy(self.data); d["quarterfinals"]["matchups"][0]["score"]=0
        self.assertIn("premature outcome or live score",validate(d))

    def test_hard_manuscript_anchors_unchanged(self):
        files={
            "PROLOGUE_DRAFT_V1.md":"5ef240b31a67cf1a3b6c6d8ee723bf39fc7dfaf0",
            "CHAPTER_01_THE_FIRST_ANSWER.md":"26a17f05eb0565e7648c29add03ee9580ec933c3",
            "CHAPTER_02_WHAT_COMES_BACK.md":"30fcf23a3eb8872fa0fb4dff029fe30044141121",
            "CHAPTER_03_THE_HILL_IS_NOT_THE_KINGDOM.md":"49e1fd1c20c61e4cf77a22489b7ec3eb3f6656cc",
        }
        for path,sha in files.items():
            raw=(ROOT/"manuscript"/path).read_bytes()
            actual=hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
            self.assertEqual(actual,sha,path)

if __name__ == "__main__":
    unittest.main(verbosity=2)
