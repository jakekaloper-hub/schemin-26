"""W13 source-bound commission and fail-closed entrypoint regression tests."""
import copy, hashlib, pathlib, struct, sys, unittest, zlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"memo-os"),str(ROOT/"governance/publication")]
from week13_folio_commission import compile_issue,verify_binding,verify_final_asset,digest
from week4_render_eligibility import render_eligibility
from memo_os_story_gate import validate_editorial_stage

def png(w=1080,h=1920):
    def ch(k,v):return struct.pack(">I",len(v))+k+v+struct.pack(">I",zlib.crc32(k+v)&0xffffffff)
    return b"\x89PNG\r\n\x1a\n"+ch(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))+ch(b"IDAT",zlib.compress((b"\0"+b"\x11\x22\x33"*w)*h))+ch(b"IEND",b"")

class Week13CommissionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc=compile_issue(ROOT);cls.by={p["page_id"]:p for p in cls.doc["packets"]}
    def page(self,n):return copy.deepcopy(self.by[f"W13-P{n:02d}"])
    def test_cover_recap_after_result(self):
        p=self.page(1); text=p["deterministic_data_fields"]["cover_text"]
        self.assertEqual(text["recap"],"WEEK 13 RECAP")
        self.assertEqual(text["final"],"RED LEOPARDS 144.72  |  CHILI CHEESERS 125.70")
        self.assertIn("CHARBONNET 29.80",text["turn"])
        self.assertEqual(text["title"],p["copy_fields"]["body"])
        self.assertIn("aftermath",p["visual_job"].lower())
        a=p["folio_assembly"]["support_asset_and_data_slots"]["assets"][0]
        self.assertEqual([x["folio_id"] for x in a["source_dependencies"]],["W13-P08","W13-P09","W13-P10"])
        self.assertEqual(a["character_ids"],["CHAR-KEVIN-ZEEK","CHAR-BRANDON-PRYOR"])
        self.assertFalse(p["render_eligible"])
    def test_exact_issue_counts(self):
        self.assertEqual(self.doc["totals"],{"folios":37,"matchup_folios":26,"support_folios":11,"selected_panels":68,"shot_assets":90,"render_authorized":0})
        self.assertEqual(list(self.by),[f"W13-P{i:02d}" for i in range(1,38)])
    def test_every_source_bound_packet_roundtrips(self):
        for p in self.by.values():
            with self.subTest(page=p["page_id"]):self.assertEqual(verify_binding(ROOT,p),[])
    def test_actual_entrypoint_fails_closed_for_every_page(self):
        for p in self.by.values():
            with self.subTest(page=p["page_id"]):self.assertEqual(render_eligibility(p)["state"],"PAGE_RENDER_BLOCKED")
    def test_changed_copy_rejected(self):
        p=self.page(4);p["copy_fields"]["body"]+=" altered";self.assertTrue(verify_binding(ROOT,p))
    def test_changed_selected_panel_rejected(self):
        p=self.page(4);p["folio_assembly"]["panels"][0]["panel_rect_xywh"][0]+=1;self.assertTrue(verify_binding(ROOT,p))
    def test_removed_component_rejected(self):
        p=self.page(4);p["visual_objects"].pop();self.assertTrue(verify_binding(ROOT,p))
    def test_tampered_reference_hash_rejected(self):
        p=self.page(4);p["exact_reference_assets"][0]["expected_sha256"]="0"*64;self.assertTrue(verify_binding(ROOT,p))
    def test_scene_axis_change_rejected(self):
        p=self.page(4);p["scene_direction"]["blocking"]["action_axis"]="changed";self.assertTrue(verify_binding(ROOT,p))
    def test_scoreboard_is_data_only_not_free_pass(self):
        p=self.page(3);self.assertEqual(p["copy_fields"]["body"],"");self.assertEqual(len(p["deterministic_data_fields"]["module_data"]),6)
        errors=validate_editorial_stage(p);self.assertTrue(errors);self.assertNotIn("missing commissioned reader copy",errors)
        p["deterministic_data_fields"]["module_data"].pop();self.assertTrue(verify_binding(ROOT,p));self.assertEqual(render_eligibility(p)["reason"],"FOLIO_COMMISSION_NOT_CURRENT")
    def test_empty_narrative_remains_blocked(self):
        p=self.page(4);p["editorial_intent"]["commissioned_copy"]="";self.assertIn("missing commissioned reader copy",validate_editorial_stage(p))
    def test_support_rows_and_portraits(self):
        for n in (31,32):
            q=self.page(n)["folio_assembly"]["support_asset_and_data_slots"];self.assertEqual(len(q["assets"]),6);self.assertEqual(len(q["data_cells"]),6)
        p=self.page(35);self.assertEqual([r["seed"] for r in p["deterministic_data_fields"]["official_espn_seeds"]],list(range(1,13)))
        self.assertEqual(len(self.page(36)["folio_assembly"]["support_asset_and_data_slots"]["data_cells"]),6)
    def test_seed_change_rejected(self):
        p=self.page(35);p["deterministic_data_fields"]["official_espn_seeds"][0]["seed"]=9;self.assertTrue(verify_binding(ROOT,p))
    def test_approval_fields_not_fabricated(self):
        for p in self.by.values():
            self.assertFalse(p["render_eligible"]);self.assertFalse(p["page_lock"]);self.assertIsNone(p["editorial_intent"]["manuscript_review"]);self.assertIsNone(p["editorial_intent"]["raster_review"]);self.assertEqual(p["scene_direction"]["reference_receipts"],[])
    def test_editorial_corrections_bound(self):
        p=self.page(5); self.assertIn("After twelve games",p["copy_fields"]["body"]);self.assertNotIn("Twelve games later",p["copy_fields"]["body"])
        self.assertEqual(len(self.page(11)["deterministic_data_fields"]["deterministic_panel_text"]["rows"]),1)
        self.assertEqual(len(self.page(15)["deterministic_data_fields"]["deterministic_panel_text"]["rows"]),2)
        p=self.page(29);self.assertEqual(p["deterministic_data_fields"]["result_caption"],"Mud Dogs took the rematch as well as the helm. The Jedi demanded another run.")
        self.assertIn("result_caption",p["folio_assembly"]["data"]["subregions"])
        self.assertEqual(verify_binding(ROOT,p),[])
    def test_final_asset_wrong_size(self):
        self.assertTrue(any("DIMENSIONS" in e for e in verify_final_asset(self.page(4),png(640,960))))
    def test_final_asset_manifest_required(self):
        self.assertTrue(verify_final_asset(self.page(4),png()))
    def test_synthetic_exact_manifest_lineage(self):
        p=self.page(4);b=png();slots=[x["panel_id"] for x in p["folio_assembly"]["panels"]]
        p["asset_manifest"]={"page_id":p["page_id"],"issue_id":"memo.2026.week-13","content_hash":digest(b),"dimensions":[1080,1920],"mime_type":"image/png","commission_binding_sha256":p["commission_binding_sha256"],"asset_id":"fixture","generation_intent_id":"fixture","storage_location":"fixture","created_at":"fixture","generator":"fixture","world_packet":"fixture","inspection_status":"PASS","release_eligible":True,"reference_assets":[{"character_id":r["character_id"],"expected_sha256":r["expected_sha256"]} for r in p["exact_reference_assets"]],"character_packets":[{"character_id":c} for c in p["character_ids"]],"component_assets":[{"slot_id":s,"content_hash":"a"*64,"storage_location":"fixture","inspection_status":"PASS"} for s in slots]}
        self.assertEqual(verify_final_asset(p,b),[])
        q=copy.deepcopy(p);q["asset_manifest"]["reference_assets"]=[];self.assertTrue(verify_final_asset(q,b))
        p["asset_manifest"]["component_assets"].reverse();self.assertTrue(verify_final_asset(p,b))
        p["asset_manifest"]["component_assets"].reverse();p["asset_manifest"]["content_hash"]="0"*64;self.assertTrue(verify_final_asset(p,b))
if __name__=="__main__":unittest.main()

