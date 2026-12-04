import unittest
from memo_os_story_gate import validate_story_gate, validate_manuscript_receipt, validate_literary_intent_receipt, reader_copy_flags, validate_editorial_stage, requires_editorial_intent, prepare_candidate_review
import hashlib
import json
import copy

GOOD = {"publication_candidate": True, "story_first": {
"verified_week_event":"Slob placed completed $71 $51 $31 bids in Week 7",
"source_receipt":"FLAIM transaction ID and 2026-10-22 editorial cutoff",
"causal_action":"A clerk reveals Slob's enormous waiver ledger",
"visible_consequence":"The LLC changes strategy opposite him",
"atlas_dependency":"League Chamber records desk is the event's institutional location",
"character_relationship":"Slob and LLC are confirmed Week 7 rivals",
"camera_decisive_instant":"Receipt is revealed as LLC reacts",
"non_reusable_league_detail":"Slob's Week 7 three-bid $153 sequence",
"independent_editorial_review":"Umpire review receipt attached",
"visual_grammar":"news_event",
"most_principals_acting":True,
"atlas_necessary":True,
"independent_editorial_verdict":"PASS",
"source_fact_classification":"VERIFIED_FACT"
}}

class StoryGateTests(unittest.TestCase):
 def test_complete_candidate_passes(self):
  self.assertEqual(validate_story_gate(GOOD), [])
 def test_generic_group_photo_rejected(self):
  p={**GOOD,"story_first":{**GOOD["story_first"],"visual_grammar":"static_ensemble_portrait"}}
  self.assertIn("rejected generic visual grammar",validate_story_gate(p))
 def test_pretty_but_inactive_characters_rejected(self):
  p={**GOOD,"story_first":{**GOOD["story_first"],"most_principals_acting":False}}
  self.assertIn("principals lack consequential action",validate_story_gate(p))
 def test_replaceable_location_rejected(self):
  p={**GOOD,"story_first":{**GOOD["story_first"],"atlas_necessary":False}}
  self.assertIn("atlas is a replaceable backdrop",validate_story_gate(p))
 def test_missing_editorial_review_rejected(self):
  p={**GOOD,"story_first":{**GOOD["story_first"],"independent_editorial_verdict":"HOLD"}}
  self.assertIn("independent editorial acceptance missing",validate_story_gate(p))
 def test_missing_fact_anchor_rejected(self):
  p={**GOOD,"story_first":{**GOOD["story_first"],"source_fact_classification":"FICTIONALIZATION"}}
  self.assertIn("no supported current-week fact anchor",validate_story_gate(p))
 def test_legacy_unaffected(self):
  self.assertEqual(validate_story_gate({}), [])


class ManuscriptReceiptTests(unittest.TestCase):
 def setUp(self):
  self.ms=b"Original scene"; self.copy=b"Approved folio copy"; self.producer="writer"
  self.receipt={"manuscript_sha256":hashlib.sha256(self.ms).hexdigest(),"folio_copy_sha256":hashlib.sha256(self.copy).hexdigest(),"reviewer":"editor","verdict":"PASS","specificity":"League-specific event","voice":"Distinct character","pacing":"Earned turn","fact_preservation":"Score retained"}
 def check(self, receipt=None, ms=None, copy=None):
  return validate_manuscript_receipt(self.receipt if receipt is None else receipt,self.ms if ms is None else ms,self.copy if copy is None else copy,self.producer)
 def test_exact_bytes(self): self.assertEqual(self.check(),[])
 def test_stale_manuscript(self): self.assertIn("manuscript hash mismatch",self.check(ms=b"changed"))
 def test_stale_folio_copy(self): self.assertIn("folio_copy hash mismatch",self.check(copy=b"changed"))
 def test_empty_bytes(self): self.assertIn("missing folio_copy bytes",self.check(copy=b""))
 def test_self_review(self): self.assertIn("distinct reviewer identity required",self.check({**self.receipt,"reviewer":" WRITER "}))
 def test_hold(self): self.assertIn("manuscript editorial acceptance missing",self.check({**self.receipt,"verdict":"HOLD"}))
 def test_empty_rationale(self): self.assertIn("missing editorial rationale: voice",self.check({**self.receipt,"voice":" "}))
 def test_missing_receipt(self): self.assertEqual(self.check({}).count("manuscript editorial acceptance missing"),1)


class LiteraryIntentTests(unittest.TestCase):
 def setUp(self):
  self.beats={"choice":"Winner spares defeated rival","payoff":"A seventh defeat did not need an audience"}
  self.copy=b"Reviewed commission"; self.png=b"\x89PNG\r\n\x1a\nfixture"; self.producer="writer"
  digest=lambda x:hashlib.sha256(x).hexdigest()
  self.receipt={"intent_sha256":digest(json.dumps(self.beats,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()),"commissioned_copy_sha256":digest(self.copy),"selected_png_sha256":digest(self.png),"reviewer":"editor","verdict":"PASS","beats":{k:{"disposition":"PRESERVED","source_evidence":"commission paragraph","raster_evidence":"panel 2"} for k in self.beats}}
 def check(self):return validate_literary_intent_receipt(self.receipt,self.beats,self.copy,self.png,self.producer)
 def test_preserved(self):self.assertEqual(self.check(),[])
 def test_visual_equivalent(self):
  self.receipt["beats"]["payoff"]["disposition"]="VISUAL_EQUIVALENT";self.assertEqual(self.check(),[])
 def test_w12_unresolved_character_change(self):
  self.receipt["beats"]["choice"]["disposition"]="UNRESOLVED";self.assertIn("unresolved narrative beat: choice",self.check())
 def test_authorized_adaptation(self):
  row=self.receipt["beats"]["choice"];row["disposition"]="AUTHORIZED_ADAPTATION"
  self.assertIn("missing adaptation decision: choice",self.check());row["decision_ref"]="reviewed owner revision receipt";self.assertEqual(self.check(),[])
 def test_missing_beat(self):
  del self.receipt["beats"]["payoff"];self.assertIn("literary beat coverage mismatch",self.check())
 def test_stale_raster(self):
  self.png+=b"new";self.assertIn("selected_png hash mismatch",self.check())
 def test_stale_copy(self):
  self.copy+=b"new";self.assertIn("commissioned_copy hash mismatch",self.check())
 def test_changed_intent(self):
  self.beats["choice"]="New choice";self.assertIn("intent hash mismatch",self.check())
 def test_missing_raster_evidence(self):
  self.receipt["beats"]["choice"]["raster_evidence"]="";self.assertIn("missing raster_evidence: choice",self.check())
 def test_self_review(self):
  self.receipt["reviewer"]="writer";self.assertIn("distinct reviewer identity required",self.check())
 def test_hold(self):
  self.receipt["verdict"]="HOLD";self.assertIn("literary intent acceptance missing",self.check())
 def test_w6_meta_instruction(self):
  self.assertTrue(reader_copy_flags("No mistaken two-legged mascot pose, just momentum."))
  self.assertTrue(reader_copy_flags("no mistaken mascot pose"))
 def test_w4_short_literary_copy(self):
  self.assertEqual(reader_copy_flags("DK still had the size. ObiWan had the position. That was enough."),[])


class EditorialStageTests(unittest.TestCase):
 def setUp(self):
  self.beats={"choice":"Winner checks rival is alive","payoff":"Jester cap"}
  self.manuscript="Long reviewed scene"; self.copy="Approved reader wording"
  h=lambda b:hashlib.sha256(b).hexdigest()
  self.intent=h(json.dumps(self.beats,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode())
  self.png=b"\x89PNG\r\n\x1a\nfixture"
  self.packet={"production_week":13,"status":"PAGE_RENDER_ELIGIBLE","editorial_intent":{
   "manuscript":self.manuscript,"commissioned_copy":self.copy,"producer":"writer","expected_beats":self.beats,
   "manuscript_review":{"manuscript_sha256":h(self.manuscript.encode()),"folio_copy_sha256":h(self.copy.encode()),"intent_sha256":self.intent,"reviewer":"editor","verdict":"PASS","specificity":"source-specific","voice":"distinct","pacing":"earned","fact_preservation":"retained"}}}
 def check(self,png=None):return validate_editorial_stage(self.packet,png)
 def test_w13_missing_editorial_blocks(self):
  self.assertIn("missing editorial_intent evidence",validate_editorial_stage({"production_week":13,"editorial_intent_required":False}))
 def test_legacy_unchanged(self):self.assertEqual(validate_editorial_stage({"production_week":12}),[])
 def test_pre_render_no_png_needed(self):self.assertEqual(self.check(),[])
 def test_pre_render_mutated_beats(self):
  self.beats["choice"]="winner humiliates rival";self.assertIn("pre-render narrative intent hash mismatch",self.check())
 def test_pre_render_bad_copy(self):
  self.packet["editorial_intent"]["commissioned_copy"]="no mistaken mascot pose";self.assertIn("reader copy contains W6 artist-direction leakage",self.check())
 def test_post_render_missing_receipt(self):
  self.packet["status"]="RENDERED";self.assertIn("missing literary intent receipt",self.check())
 def test_png_argument_cannot_skip_post_review(self):
  self.assertIn("missing literary intent receipt",self.check(self.png))
 def test_post_render_complete(self):
  self.packet["status"]="PAGE_LOCKED"; h=lambda b:hashlib.sha256(b).hexdigest()
  self.packet["editorial_intent"]["raster_review"]={"intent_sha256":self.intent,"commissioned_copy_sha256":h(self.copy.encode()),"selected_png_sha256":h(self.png),"reviewer":"editor","verdict":"PASS","beats":{k:{"disposition":"VISUAL_EQUIVALENT","source_evidence":"source","raster_evidence":"panel"} for k in self.beats}}
  self.assertEqual(self.check(self.png),[])
  self.assertIn("missing selected_png bytes",self.check())

class NativeCandidateDetectionTests(unittest.TestCase):
 def test_candidate_id_without_week(self):
  self.assertTrue(requires_editorial_intent({"candidate_id":"W13-G-01","editorial_intent_required":False}))
  self.assertIn("missing editorial_intent evidence",validate_editorial_stage({"candidate_id":"W13-G-01"}))
 def test_final_folio_id_without_week(self):
  self.assertTrue(requires_editorial_intent({"page_id":"W14-P01"}))
 def test_legacy_identifiers(self):
  self.assertFalse(requires_editorial_intent({"candidate_id":"W12-G-01","page_id":"W12-P01"}))


class CandidateReviewInputTests(unittest.TestCase):
 def setUp(self):
  self.body="A seventh defeat did not need an audience."
  self.source=("#### W13-G-01 — Scene\n"+self.body+"\n\n## End\n").encode()
  self.row={"candidate_id":"W13-G-01","copy_budget":{"max_words":20,"proposed_excerpt":self.body},"reader_copy_candidate":{"source_section":"W13-G-01","source_blob":hashlib.sha1(b"blob "+str(len(self.source)).encode()+b"\0"+self.source).hexdigest(),"word_count":len(self.body.split()),"expected_beats":{"choice":"restraint"},"manuscript_review":None,"raster_review":None}}
 def check(self):return prepare_candidate_review(self.row,self.source)
 def test_review_input_not_authorization(self):
  x=self.check();self.assertEqual(x["state"],"READY_FOR_EDITORIAL_REVIEW");self.assertFalse(x["can_render"]);self.assertIsNone(x["manuscript_review"])
 def test_mutated_source(self):
  self.source+=b"changed";self.assertIn("candidate source blob mismatch",self.check()["errors"])
 def test_mutated_body(self):
  self.row["copy_budget"]["proposed_excerpt"]="Other wording";self.assertIn("candidate body differs from source section",self.check()["errors"])
 def test_wrong_section(self):
  self.row["reader_copy_candidate"]["source_section"]="W13-G-02";self.assertIn("candidate source section mismatch",self.check()["errors"])
 def test_missing_beat(self):
  self.row["reader_copy_candidate"]["expected_beats"]={};self.assertIn("missing proposed narrative beats",self.check()["errors"])
 def test_fake_approval(self):
  self.row["reader_copy_candidate"]["manuscript_review"]={"verdict":"PASS"};self.assertEqual(self.check()["state"],"HOLD")
 def test_scoreboard_body_can_be_empty(self):
  s="#### SUP-SCOREBOARD — Scoreboard\nNo narrative body; use only the actual verified six-result matrix and existing headline.\n".encode()
  r={"id":"SUP-SCOREBOARD","copy_budget":0,"reader_copy_candidate":{"source_section":"SUP-SCOREBOARD","source_blob":hashlib.sha1(b"blob "+str(len(s)).encode()+b"\0"+s).hexdigest(),"word_count":0,"body":"","expected_beats":{"job":"verified rows"}}}
  self.assertEqual(prepare_candidate_review(r,s)["state"],"READY_FOR_EDITORIAL_REVIEW")

if __name__=="__main__":unittest.main()





