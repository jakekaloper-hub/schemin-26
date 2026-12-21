import copy, importlib.util, json, pathlib, platform, struct, subprocess, sys, tempfile, unittest, zlib
from unittest.mock import patch
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import compile_memo_pdf as c

def png(path,w,h,rgb,uniform=False):
    def chunk(k,d):
        return struct.pack(">I",len(d))+k+d+struct.pack(">I",zlib.crc32(k+d)&0xffffffff)
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))+chunk(b"IDAT",zlib.compress((b"\x00"+bytes(rgb)*w)*h if uniform else (b"\x00"+bytes(rgb)*(w//2)+bytes((20,210,80))*(w-w//2))*h))+chunk(b"IEND",b""))

class CompilerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=pathlib.Path(self.tmp.name)
        self.input=self.root/"input";self.input.mkdir()
        self.manifest={"week":12,"selected":[],"missing":[]}
        for i,color in enumerate(((200,20,10),(10,20,200)),1):
            f=self.input/f"W12-P{i:02d}-Test.png";png(f,1080,1920,color)
            self.manifest["selected"].append(self.entry(f,i))
        self.m=self.root/"manifest.json";self.write()
    def entry(self,f,i,dim=(1080,1920),status="approved"):
        h=c.sha(f)
        evidence=self.input/"reviews";evidence.mkdir(exist_ok=True)
        lock=evidence/f"P{i:02d}.json"
        rel=f"reviews/P{i:02d}.json"
        lock.write_text(json.dumps({"week":12,"folio":f"P{i:02d}","page_state":"LOCKED","page_sha256":h,
             "review_receipts":[{"scope":scope,"decision":"PASS","page_sha256":h,"reviewer_id":"synthetic-test-reviewer",
               "reviewed_at":"2026-12-02T00:00:00Z","evidence_path":f.name,"evidence_sha256":h} for scope in ("visual","mobile")]}))
        return {"folio":f"P{i:02d}","filename":f.name,"sha256":h,"dimensions":list(dim),"bytes":f.stat().st_size,"status":status,
                "page_lock_receipt":{"path":rel,"sha256":c.sha(lock)}}
    def write(self):self.m.write_text(json.dumps(self.manifest))
    def load(self,replay=False):return c.load_inputs(self.input,self.manifest,12,2,replay)
    def blocked(self,reason,replay=False):
        with self.assertRaisesRegex(ValueError,reason):self.load(replay)
    def test_valid_numeric_order(self):self.assertEqual([p.name for p,_,_ in self.load()],["W12-P01-Test.png","W12-P02-Test.png"])
    def test_missing(self):
        (self.input/self.manifest["selected"][1]["filename"]).unlink();self.blocked("MISSING_OR_UNSAFE_SOURCE")
    def test_missing_manifest_entry(self):
        self.manifest["selected"].pop();self.blocked("WRONG_PAGE_COUNT")
    def test_swapped_order(self):
        self.manifest["selected"].reverse();self.blocked("FOLIO_ORDER_OR_DUPLICATE")
    def test_duplicate_id(self):
        self.manifest["selected"][1]["folio"]="P01";self.blocked("FOLIO_ORDER_OR_DUPLICATE")
    def test_duplicate_bytes(self):
        f=self.input/self.manifest["selected"][1]["filename"];f.write_bytes((self.input/self.manifest["selected"][0]["filename"]).read_bytes());self.manifest["selected"][1]=self.entry(f,2);self.blocked("DUPLICATE_SOURCE_HASH")
    def test_stale_hash(self):
        self.manifest["selected"][0]["sha256"]="0"*64;self.blocked("SOURCE_HASH_MISMATCH")
    def test_draft(self):
        self.manifest["selected"][0]["status"]="draft";self.blocked("UNAPPROVED_PAGE",True)
    def test_candidate_not_approved(self):
        self.manifest["selected"][0]["status"]="selected_candidate";self.blocked("UNAPPROVED_PAGE");self.assertEqual(len(self.load(True)),2)
    def test_extra(self):
        png(self.input/"W12-P01-Old.png",1080,1920,(0,0,0));self.blocked("UNREGISTERED_TOP_LEVEL_PNG")
    def test_drafts_subfolder(self):
        d=self.input/"drafts";d.mkdir();png(d/"old.png",90,160,(0,0,0));self.assertEqual(len(self.load()),2)
    def test_wrong_ratio(self):
        f=self.input/self.manifest["selected"][0]["filename"];png(f,100,100,(10,20,30));self.manifest["selected"][0]=self.entry(f,1,(100,100));self.blocked("WRONG_REPLAY_RATIO",True)
    def test_historical_ratio_tolerance(self):
        f=self.input/self.manifest["selected"][0]["filename"];png(f,942,1670,(10,20,30));self.manifest["selected"][0]=self.entry(f,1,(942,1670));self.blocked("WRONG_NATIVE_DIMENSIONS");self.assertEqual(len(self.load(True)),2)
    def test_corrupt_png(self):
        f=self.input/self.manifest["selected"][0]["filename"];raw=bytearray(f.read_bytes());raw[30]^=1;f.write_bytes(raw);self.manifest["selected"][0]=self.entry(f,1);self.blocked("PNG_CRC_MISMATCH",True)
    def test_dimension_receipt(self):
        self.manifest["selected"][0]["dimensions"]=[941,1672];self.blocked("DIMENSION_RECEIPT_MISMATCH")
    def test_wrong_week(self):
        self.manifest["week"]=11;self.blocked("WRONG_WEEK")
    def test_no_overwrite(self):
        p=self.root/"existing.pdf";p.write_bytes(b"preserve")
        with self.assertRaisesRegex(ValueError,"OUTPUT_EXISTS"):c.compile_issue(self.input,self.m,p,12,2)
        self.assertEqual(p.read_bytes(),b"preserve")
    def test_byte_limit_and_no_partial_output(self):
        p=self.root/"x.pdf"
        def fake_build(files,pdf,quality,scratch):pdf.write_bytes(b"123")
        with patch.object(c,"build",fake_build), self.assertRaisesRegex(ValueError,"DELIVERY_SIZE_LIMIT"):
            c.compile_issue(self.input,self.m,p,12,2,limit=1)
        self.assertFalse(p.exists());self.assertFalse(p.with_suffix(".receipt.json").exists())
    def test_verification_failure_no_output(self):
        p=self.root/"x.pdf"
        def fake_build(files,pdf,quality,scratch):pdf.write_bytes(b"123")
        with patch.object(c,"build",fake_build),patch.object(c,"verify",side_effect=ValueError("RASTER_MISMATCH")),self.assertRaisesRegex(ValueError,"RASTER_MISMATCH"):
            c.compile_issue(self.input,self.m,p,12,2)
        self.assertFalse(p.exists())
    def test_self_asserted_approval_rejected(self):
        self.manifest["selected"][0].pop("page_lock_receipt");self.blocked("PAGE_LOCK_RECEIPT_REQUIRED")
    def test_tampered_receipt_rejected(self):
        lock=self.input/"reviews/P01.json";lock.write_text("{}");self.blocked("PAGE_LOCK_RECEIPT_HASH_MISMATCH")
    def test_wrong_page_receipt_rejected(self):
        self.manifest["selected"][0]["page_lock_receipt"]=self.manifest["selected"][1]["page_lock_receipt"];self.blocked("PAGE_LOCK_RECEIPT_SCOPE_MISMATCH")
    def test_orphan_receipt_protects_output(self):
        p=self.root/"x.pdf";p.with_suffix(".receipt.json").write_text("{}")
        with self.assertRaisesRegex(ValueError,"RECEIPT_EXISTS"):c.compile_issue(self.input,self.m,p,12,2)
        self.assertFalse(p.exists())
    @unittest.skipUnless(platform.system()=="Darwin","native macOS export")
    def test_near_identical_swap_rejected(self):
        f=self.input/self.manifest["selected"][1]["filename"];png(f,1080,1920,(201,20,10));self.manifest["selected"][1]=self.entry(f,2)
        files=self.load();scratch=self.root/"similar";scratch.mkdir()
        c.build(list(reversed(files)),scratch/"bad.pdf",97,scratch)
        with self.assertRaises(subprocess.CalledProcessError) as e:c.verify(scratch/"bad.pdf",files,scratch)
        self.assertIn("EXACT_IMAGE_IDENTITY",e.exception.stderr)
    @unittest.skipUnless(platform.system()=="Darwin","native macOS export")
    def test_blank_selected_master_rejected(self):
        f=self.input/self.manifest["selected"][0]["filename"];png(f,1080,1920,(0,0,0),uniform=True);self.manifest["selected"][0]=self.entry(f,1);self.write()
        p=self.root/"blank.pdf"
        with self.assertRaises(subprocess.CalledProcessError) as e:c.compile_issue(self.input,self.m,p,12,2)
        self.assertIn("BLANK_SOURCE",e.exception.stderr);self.assertFalse(p.exists())
    @unittest.skipUnless(platform.system()=="Darwin","native macOS export")
    def test_actual_export_reproducible_and_swapped_raster_rejected(self):
        p=self.root/"one.pdf";q=self.root/"two.pdf"
        a=c.compile_issue(self.input,self.m,p,12,2);b=c.compile_issue(self.input,self.m,q,12,2)
        self.assertEqual(a["pdf_sha256"],b["pdf_sha256"])
        self.assertEqual(a["release_authority"],"HOLD_REQUIRES_EXISTING_RELEASE_GATE")
        files=self.load();scratch=self.root/"swap";scratch.mkdir()
        c.build(list(reversed(files)),scratch/"bad.pdf",97,scratch)
        with self.assertRaises(subprocess.CalledProcessError):c.verify(scratch/"bad.pdf",files,scratch)
        # A black replacement cannot masquerade as a correctly ordered approved source.
        blank=scratch/"blank.png";png(blank,1080,1920,(0,0,0),uniform=True)
        c.build([(blank,c.sha(blank),(1080,1920)),files[1]],scratch/"blank.pdf",97,scratch)
        with self.assertRaises(subprocess.CalledProcessError):c.verify(scratch/"blank.pdf",files,scratch)

if __name__=="__main__":unittest.main()
