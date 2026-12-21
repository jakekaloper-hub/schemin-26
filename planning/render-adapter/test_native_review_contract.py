import copy
import hashlib
import unittest
from native_review_contract import check_native_review

class NativeReviewTests(unittest.TestCase):
    def setUp(self):
        # Synthetic bytes test hash binding only; no real image/attachment claim.
        self.refs = {"CHAR-A": b"\x89PNG\r\n\x1a\nfixture-A", "CHAR-B": b"\x89PNG\r\n\x1a\nfixture-B"}
        self.slot = {"asset_id":"SHOT-TEST", "subjects":[{"character_id":k,"subject_slot":f"SUBJECT-{i+1:02d}","approved_presentation_sha256":hashlib.sha256(v).hexdigest()} for i,(k,v) in enumerate(self.refs.items())]}
        self.obs={"origin":"OPERATOR_OBSERVED_NATIVE_CONTEXT","asset_id":"SHOT-TEST","observation_id":"fixture-not-live","subjects":[{"character_id":s["character_id"],"subject_slot":s["subject_slot"],"sha256":s["approved_presentation_sha256"]} for s in self.slot["subjects"]]}
    def check(self,slot=None,refs=None,obs=None):
        r=check_native_review(self.slot if slot is None else slot,self.refs if refs is None else refs,self.obs if obs is None else obs)
        for k in ("generation_eligible","publication_eligible","primary_source_promotion","page_lock"):self.assertFalse(r[k])
        self.assertEqual(r['provider_mount_state'],'UNPROVEN')
        return r
    def test_positive_is_review_only(self):self.assertEqual(self.check()["state"],"REVIEW_EVIDENCE_COMPLETE_ONLY")
    def test_missing_reference(self):self.assertEqual(self.check(refs={})["state"],"REVIEW_EVIDENCE_HOLD")
    def test_swapped_bytes(self):self.assertEqual(self.check(refs=dict(zip(self.refs,reversed(list(self.refs.values())))))["state"],"REVIEW_EVIDENCE_HOLD")
    def test_corrupted_bytes(self):
        r=dict(self.refs);r['CHAR-A']+=b'x';self.assertEqual(self.check(refs=r)["state"],"REVIEW_EVIDENCE_HOLD")
    def test_missing_observation(self):self.assertEqual(self.check(obs={})["state"],"REVIEW_EVIDENCE_HOLD")
    def test_wrong_asset(self):self.assertEqual(self.check(obs={**self.obs,'asset_id':'OTHER'})["state"],"REVIEW_EVIDENCE_HOLD")
    def test_subject_slot_swap(self):
        o=copy.deepcopy(self.obs);o['subjects'].reverse();self.assertEqual(self.check(obs=o)["state"],"REVIEW_EVIDENCE_HOLD")
    def test_duplicate_slot(self):
        s=copy.deepcopy(self.slot);s['subjects'][1]['subject_slot']=s['subjects'][0]['subject_slot'];self.assertEqual(self.check(slot=s)["state"],"REVIEW_EVIDENCE_HOLD")
    def test_untrusted_provider_label_cannot_pass(self):self.assertEqual(self.check(obs={**self.obs,'origin':'PROVIDER_OBSERVED'})["state"],"REVIEW_EVIDENCE_HOLD")
    def test_stale_reference_not_matching_presentation(self):
        s=copy.deepcopy(self.slot);s['subjects'][0]['character_id']='CHAR-WILSON-LOOK';r={'CHAR-WILSON-LOOK':b'\x89PNG\r\n\x1a\nstale fixture','CHAR-B':self.refs['CHAR-B']};self.assertEqual(self.check(slot=s,refs=r)["state"],"REVIEW_EVIDENCE_HOLD")
if __name__=='__main__':unittest.main()
