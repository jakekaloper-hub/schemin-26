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
    def test_story_design_and_reference_isolation(self):
        for packet,row in zip(self.e["packets"][8:26],self.rows[8:26]):
            c=p.story_contract(packet,row,self.a)
            self.assertEqual(c["layout"]["sports_panel_logo_policy"],"TEXT_ONLY_NO_TEAM_LOGOS_OR_CRESTS")
            self.assertEqual(c["lettering"]["team_logos"],[])
            self.assertEqual(c["lettering"]["exact_reader_copy"],packet["exact_reader_copy"])
            self.assertEqual(c["lettering"]["sports_panel"],row["sports_panel"])
            self.assertEqual(set(x["subject"] for x in c["character_locks"]),set(row["subjects"]))
            self.assertTrue(all(set(x["subjects"])<=set(row["subjects"]) and not x["provider_received"] for x in c["attachments"]))
            self.assertFalse(c["provider_submission_allowed"])
        row=self.rows[11];c=p.story_contract(self.e["packets"][11],row,self.a)
        self.assertEqual(set(row["subjects"]),{"CHAR-PHILLIP-PITTS","CHAR-BOBBY-MITCHELL"})
        self.assertEqual([x["ppg"] for x in c["lettering"]["sports_panel"]["teams"]],["127.75","121.15"])
        self.assertEqual(c["lettering"]["sports_panel"]["previous_meeting"]["points"],["149.84","126.98"])
        self.assertIn("EXACTLY THREE",c["art_brief"])
        self.assertIn("case is closed",c["art_brief"])
    def test_story_files(self):
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/"handoff";r=p.stage(p.ROOT,out)
            self.assertEqual(sum("story_contract" in x for x in r["folios"]),18)
            for row in r["folios"][8:26]:
                d=out/row["page_id"];c=row["story_contract"]
                for filename,key in (("ART_BRIEF.txt","art_brief_sha256"),("LETTERING.json","lettering_sha256"),("STORY_CONTRACT.json","contract_sha256")):
                    self.assertEqual(p.sha(d/filename),c[key])
                for a in c["attachments"]:
                    self.assertEqual(p.sha(d/a["path"]),a["sha256"])
    def test_g03_original_authority_and_prop_continuity(self):
        expected={"CHAR-ZACH-WILSON":"file_00000000684c81f88ac9e7373dbf8479",
                  "CHAR-KEVIN-ZEEK":"file_0000000029fc820d8dd998b4b0d7d3d2"}
        for packet,row in zip(self.e["packets"][14:17],self.rows[14:17]):
            c=p.story_contract(packet,row,self.a)
            self.assertEqual({x["subject"]:x["registered_primary_handle"]["file_id"] for x in c["character_locks"]},expected)
            self.assertTrue(all(not x["registered_primary_handle"]["provider_received"] and not x["registered_primary_handle"]["current_raw_bytes_verified"] for x in c["character_locks"]))
            self.assertIn("anatomical RIGHT arm is a fused golf driver",c["art_brief"])
            self.assertIn("separate object",c["art_brief"])
            self.assertIn("hearth left, birthday table center, dark shuttered window right",c["art_brief"])
        for idx,phrase in [(14,"yellow gift tag face down"),(15,"next-recipient line blank"),(16,"turn yellow tag to reveal Kevin")]:
            self.assertIn(phrase,p.story_contract(self.e["packets"][idx],self.rows[idx],self.a)["art_brief"])
    def test_reference_drift(self):
        with self.assertRaises(ValueError):p.check(p.ROOT,{"path":str(p.H),"sha256":"0"*64})
    def test_path_escape(self):
        with self.assertRaises(ValueError):p.check(p.ROOT,{"path":"../not-a-source","sha256":"0"*64})
