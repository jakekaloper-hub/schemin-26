import json,tempfile,unittest
from pathlib import Path
from current_issue_authority import resolve_issue_authority,blob,REQUIRED_CHECKS

class CurrentIssueTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.addCleanup(self.tmp.cleanup)
  self.prefix='memo-os/week-13/publication-readiness/WEEK_13';self.story=self.prefix+'_STORY_AUTHORITY_REGISTER.json';self.char=self.prefix+'_12_CHARACTER_AUTHORITY_MATRIX.json';self.fact=self.prefix+'_FACT_LOCK.md';self.reg='governance/release-evidence/registry.json';self.packet={'production_week':13,'page_id':'W13-P01'}
 def write(self,p,data):
  f=self.root/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(data if isinstance(data,bytes) else json.dumps(data).encode());return blob(f.read_bytes())
 def fixture(self):
  c=self.write(self.char,{'publication_id':'memo.2026.week-13','characters':[{'character_id':f'C{i}','expected_sha256':'a'*64} for i in range(12)]});f=self.write(self.fact,b'fixture only');s=self.write(self.story,{'publication_id':'memo.2026.week-13','generation_state':'PASS_TO_PRODUCTION','authority_artifacts':{self.char:c,self.fact:f},'story_units':[{'story_unit_id':'fixture','status':'CURRENT','story_authority_hash':'b'*64,'page_role':'scoreboard','visual_job':'type','prose_job':'none','data_job':'scores','transition_job':'feature'}]});sys='memo-week-13-render-authority'; self.doc={'systems':[{'system_id':sys,'authority_state':'ACTIVE','anchor_path':self.story,'current_receipt_id':'fixture'}],'receipts':[{'system_id':sys,'receipt_id':'fixture','result':'PASS','unresolved_blockers':[],'required_checks':[{'name':x,'conclusion':'success'} for x in REQUIRED_CHECKS],'anchor_path':self.story,'anchor_blob_sha':s}]};self.write(self.reg,self.doc)
 def test_absent_holds(self):self.assertFalse(resolve_issue_authority(self.root,self.packet)['ready'])
 def test_positive_synthetic_only(self):self.fixture();self.assertTrue(resolve_issue_authority(self.root,self.packet)['ready'])
 def test_cross_week_holds(self):self.fixture();self.assertFalse(resolve_issue_authority(self.root,{**self.packet,'page_id':'W14-P01'})['ready'])
 def test_stale_story_holds(self):self.fixture();self.write(self.story,b'changed');self.assertFalse(resolve_issue_authority(self.root,self.packet)['ready'])
 def test_stale_fact_holds(self):self.fixture();self.write(self.fact,b'changed');self.assertFalse(resolve_issue_authority(self.root,self.packet)['ready'])
 def test_missing_required_check_holds(self):self.fixture();self.doc['receipts'][0]['required_checks'].pop();self.write(self.reg,self.doc);self.assertFalse(resolve_issue_authority(self.root,self.packet)['ready'])
 def test_blocked_receipt_holds(self):self.fixture();self.doc['receipts'][0]['result']='BLOCKED';self.write(self.reg,self.doc);self.assertFalse(resolve_issue_authority(self.root,self.packet)['ready'])
 def test_packet_fake_receipt_ignored(self):self.fixture();self.doc['systems']=[];self.write(self.reg,self.doc);self.assertFalse(resolve_issue_authority(self.root,{**self.packet,'story_authority_receipt':self.story,'status':'PAGE_RENDER_ELIGIBLE'})['ready'])
if __name__=='__main__':unittest.main()
