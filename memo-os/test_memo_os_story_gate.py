import unittest
from memo_os_story_gate import validate_story_gate, validate_manuscript_receipt
import hashlib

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

if __name__=="__main__":unittest.main()

