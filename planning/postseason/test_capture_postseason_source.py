import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from capture_postseason_source import project

def source(period=13,latest=13):
    teams=[{"id":i,"playoffSeed":i} for i in range(1,13)]
    rows=[{"id":w*10+i,"matchupPeriodId":w,"home":{"teamId":i*2-1,"totalPoints":120},"away":{"teamId":i*2,"totalPoints":90},"winner":"HOME"} for w in range(1,15) for i in range(1,7)]
    return {"id":1417621,"seasonId":2026,"status":{"currentMatchupPeriod":period,"latestScoringPeriod":latest,"finalScoringPeriod":17},"settings":{"scheduleSettings":{"matchupPeriodCount":14,"playoffTeamCount":7,"playoffReseed":False,"playoffMatchupPeriodLength":1}},"teams":teams,"schedule":rows}
def m(id,w,a,b,win="UNDECIDED"):
    return {"id":id,"matchupPeriodId":w,"home":{"teamId":a,"totalPoints":120},"away":({"teamId":b,"totalPoints":90} if b else None),"winner":win}
def qf(d,win="UNDECIDED"):
    d["schedule"] += [m(185,15,1,None),m(186,15,2,7,win),m(187,15,3,6,win),m(188,15,4,5,win),m(189,15,8,9,win)]
    return d
class CaptureTest(unittest.TestCase):
    def test_prelock_even_with_seeds(self):
        p=project(source());self.assertIsNone(p["qualification"]);self.assertEqual(p["rounds"],[])
    def test_no_pairing_no_qualification(self):
        self.assertIsNone(project(source(15,15))["qualification"])
    def test_actual_pairing_and_bye(self):
        p=project(qf(source(15,15)));self.assertEqual(len(p["qualification"]["entrants"]),7);self.assertEqual(len(p["rounds"][0]["pairings"]),3);self.assertEqual(p["rounds"][0]["result_candidates"],[])
    def test_no_result_during_active_week(self):
        self.assertEqual(project(qf(source(15,15),"HOME"))["rounds"][0]["result_candidates"],[])
    def test_completed_round_and_exclude_consolation(self):
        d=qf(source(16,16),"HOME");d["schedule"] += [m(190,16,1,4),m(191,16,2,3),m(192,16,5,7)]
        p=project(d);self.assertEqual(len(p["rounds"][0]["result_candidates"]),3);self.assertEqual(len(p["rounds"][1]["pairings"]),2)
    def test_missing_bye_holds(self):
        d=qf(source(15,15));d["schedule"]=[x for x in d["schedule"] if x["id"]!=185];self.assertIsNone(project(d)["qualification"])
    def test_format_drift_rejected(self):
        d=source();d["settings"]["scheduleSettings"]["playoffReseed"]=True
        with self.assertRaises(ValueError):project(d)
    def test_unfinished_regular_season_rejected(self):
        d=qf(source(15,15));d["schedule"][0]["winner"]="UNDECIDED"
        with self.assertRaises(ValueError):project(d)
    def test_tie_held(self):
        d=qf(source(16,16),"HOME");d["schedule"][85]["away"]["totalPoints"]=120
        self.assertFalse(project(d)["rounds"][0]["result_closed_candidate"])
if __name__=="__main__":unittest.main(verbosity=2)
