import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import prepare_folio_execution as p
class FolioExecutionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.e,cls.a,cls.rows=p.build(p.ROOT)
    def test_coverage_and_hold(self):
        self.assertEqual(len(self.a),12);self.assertEqual(len(self.rows),34)
        self.assertTrue(all(not x["provider_attachment_verified"] and not x["render_authorized"] and not x["provider_submission_allowed"] for x in self.rows))
        self.assertEqual(sum(x["sports_panel"] is not None for x in self.rows),18)
    def test_p09(self):
        x=self.rows[8];self.assertEqual(set(x["subjects"]),{"CHAR-WILSON-LOOK","CHAR-JAKE-KALOPER"})
        self.assertEqual(x["sports_panel"]["phase"],"BEFORE_WEEK_12")
        self.assertEqual([z["ppg"] for z in x["sports_panel"]["teams"]],["133.48","140.14"])
        self.assertEqual(x["sports_panel"]["previous_meeting"]["points"],["157.33","139.67"])
        self.assertTrue(self.a["CHAR-WILSON-LOOK"]["primary_conflict"])
    def test_public_and_private(self):
        refs=[r["path"] for r in self.rows[22]["references"]]
        self.assertTrue(any("LOC-LLC-BOARDROOM" in x for x in refs))
        self.assertTrue(any("LOC-LEAGUE-CHAMBER" in x for x in refs))
    def test_actual_stage(self):
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/"handoff";r=p.stage(p.ROOT,out)
            for x in r["folios"]:
                d=out/x["page_id"];self.assertEqual(p.sha(d/"REQUEST.json"),x["request_sha256"])
                for a in x["references"]:self.assertEqual(p.sha(d/"sources"/a["path"]),a["sha256"])
            with self.assertRaises(ValueError):p.stage(p.ROOT,out)
    def test_reference_drift(self):
        with self.assertRaises(ValueError):p.check(p.ROOT,{"path":str(p.H),"sha256":"0"*64})
    def test_path_escape(self):
        with self.assertRaises(ValueError):p.check(p.ROOT,{"path":"../not-a-source","sha256":"0"*64})
