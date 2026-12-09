import copy,json,tempfile,unittest
from pathlib import Path
from validate_evidence import digest,validate_evidence,validate_playoff_tables
from PIL import Image

class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup);self.root=Path(self.t.name)
        games=[{"matchup_key":str(i),"home":"H"+str(i),"away":"A"+str(i),"final_scores":{"winner":"H"+str(i),"home":120+i,"away":110+i}} for i in range(6)]
        src=self.root/"source.json";src.write_text(json.dumps({"league_id":"1417621","week":5,"source":"FLAIM_ESPN","status":"FINAL","matchups":games}))
        for scope in ("character","atlas","visual","mobile"): Image.new("RGB",(390,700),(22,33,44)).save(self.root/(scope+".png"))
        sha="a"*64; pdf="b"*64
        receipts=[dict(scope=scope,reviewer_id="review-"+scope,reviewed_at="2026-10-14",decision="PASS",page_sha256=sha,pdf_sha256=pdf,
                       evidence_path=scope+".png",evidence_sha256=digest(self.root/(scope+".png")),reference_sha256="c"*64,
                       canonical_character_ids=["CHAR-A"],venue_id="LOC-A") for scope in ("character","atlas","visual","mobile")]
        self.d={"publication_state":"PUBLISHED","league_id":"1417621","week":5,"provider_receipt_path":"source.json","provider_receipt_sha256":digest(src),
                "results":{g["matchup_key"]:g["final_scores"] for g in games},
                "published_artifact_sha256":pdf,
                "pages":[{"slot":1,"asset_sha256":sha,"characters":["CHAR-A"],"review_receipts":receipts}],
                "umpire_receipt":{"reviewer_id":"independent-umpire","reviewed_at":"2026-10-14","decision":"PASS","pdf_sha256":pdf}}
    def test_valid(self): self.assertEqual(validate_evidence(self.d,self.root),[])
    def test_future_release_requires_founder_transaction(self):
        x=copy.deepcopy(self.d)
        x["season"]=2026
        x["week"]=6
        errors=validate_evidence(x,self.root)
        self.assertIn("Founder release transaction missing",errors)

    def test_future_release_rejects_missing_transaction_file(self):
        x=copy.deepcopy(self.d)
        x["season"]=2026
        x["week"]=6
        x["founder_release_state_path"]="not-found.json"
        errors=validate_evidence(x,self.root)
        self.assertIn("Founder release transaction inaccessible",errors)

    def test_future_release_rejects_tampered_transaction(self):
        x=copy.deepcopy(self.d)
        x["season"]=2026
        x["week"]=6
        x["founder_release_state_path"]="tampered.json"
        (self.root/"tampered.json").write_text(json.dumps({"payload":{"state":"RELEASED"},"signature":"forged"}))
        errors=validate_evidence(x,self.root)
        self.assertTrue(any("Founder transaction integrity" in e for e in errors))

    def test_wrong_provider_result(self):
        x=copy.deepcopy(self.d);x["results"]["0"]["home"]=999;self.assertTrue(validate_evidence(x,self.root))
    def test_missing_provider(self):
        x=copy.deepcopy(self.d);x.pop("provider_receipt_path");self.assertTrue(validate_evidence(x,self.root))
    def test_wrong_page_hash(self):
        x=copy.deepcopy(self.d);x["pages"][0]["asset_sha256"]="f"*64;self.assertTrue(validate_evidence(x,self.root))
    def test_missing_visual_receipt(self):
        x=copy.deepcopy(self.d);x["pages"][0]["review_receipts"]=[r for r in x["pages"][0]["review_receipts"] if r["scope"]!="visual"];self.assertTrue(validate_evidence(x,self.root))
    def test_tampered_evidence(self):
        (self.root/"atlas.png").write_text("tampered");self.assertTrue(validate_evidence(self.d,self.root))
    def test_umpire_not_independent(self):
        x=copy.deepcopy(self.d);x["umpire_receipt"]["reviewer_id"]="review-visual";self.assertTrue(validate_evidence(x,self.root))
    def test_invalid_atlas_venue(self):
        x=copy.deepcopy(self.d);x["pages"][0]["review_receipts"][1].pop("venue_id");self.assertTrue(validate_evidence(x,self.root))

    def set_playoff_table(self):
        self.d.update(season=2026, league_playoff_table_slots=[1])
        rows = [[name, str(i)] for i, name in enumerate(
            ["Mud Dogs", "Red Leopards", "El Niño"] + ["Team " + str(n) for n in range(9)])]
        table = [["Team Name", "7th", "Total"]] + [[name, "0", prob] for name, prob in rows]
        source = self.root / "ffhub.json"
        source.write_text(json.dumps({"league_id":1417621, "season":2026,"through_week":5,
                                    "runs":[{"name":"baseline", "tables":[table]}]}))
        page = self.d["pages"][0]
        master = self.root / "selected.png"
        Image.new("RGB",(1080,1920),(22,33,44)).save(master)
        page.update(asset_path=master.name,asset_sha256=digest(master))
        for review in page["review_receipts"]:
            review["page_sha256"] = page["asset_sha256"]
            if review["scope"] == "visual":
                with Image.open(master) as im:
                    im.resize((390, 693),Image.Resampling.LANCZOS).save(self.root/"visual.png")
                review["evidence_sha256"] = digest(self.root/"visual.png")
        page["playoff_table"] = {"path":source.name, "sha256":digest(source),"run":"baseline","through_week":5}
        visual = next(r for r in page["review_receipts"] if r["scope"] == "visual")
        visual["visible_playoff_rows"] = [[n, f"{int(v):.2f}%"] for n,v in reversed(rows)]
        return visual["visible_playoff_rows"]

    def test_full_league_table_preserves_zero_and_allows_reordering(self):
        self.set_playoff_table()
        self.assertEqual(validate_evidence(self.d,self.root), [])
        del self.d["published_artifact_sha256"]
        self.assertEqual(validate_playoff_tables(self.d,self.root), [])

    def test_full_league_table_missing_zero_or_duplicate_team(self):
        rows = self.set_playoff_table()
        removed = rows.pop()
        self.assertEqual(removed, ["Mud Dogs", "0.00%"])
        self.assertTrue(any("expected 12" in e for e in validate_evidence(self.d,self.root)))
        rows.append(rows[0])
        self.assertTrue(any("duplicate team" in e for e in validate_evidence(self.d,self.root)))

    def test_wrong_percentage_or_wrong_team(self):
        rows = self.set_playoff_table()
        rows[-1][1] = "0.01"
        self.assertTrue(any("differ from source" in e for e in validate_evidence(self.d,self.root)))
        rows[-1] = ["Mudd Dogs","0.00"]
        self.assertTrue(any("differ from source" in e for e in validate_evidence(self.d,self.root)))

    def test_playoff_source_scope_and_checksum(self):
        self.set_playoff_table()
        spec = self.d["pages"][0]["playoff_table"]
        for key,value,message in [("run","restored","occur once"),("through_week",4,"mismatch"),
                                  ("sha256","0"*64,"digest mismatch"),("path","../outside","escapes")]:
            with self.subTest(key=key):
                old = spec[key]
                spec[key] = value
                self.assertTrue(any(message in e for e in validate_evidence(self.d,self.root)))
                spec[key] = old

    def test_future_week_requires_table_scope_and_listed_pages(self):
        self.d.update(week=13)
        self.assertTrue(validate_playoff_tables(self.d,self.root))
        self.d["league_playoff_table_slots"] = []
        self.assertEqual(validate_playoff_tables(self.d,self.root), [])
        self.d["league_playoff_table_slots"] = [1]
        self.assertTrue(validate_playoff_tables(self.d,self.root))

    def test_unlisted_table_and_visual_proof_mismatch(self):
        self.set_playoff_table()
        self.d["league_playoff_table_slots"] = []
        self.assertTrue(validate_playoff_tables(self.d,self.root))
        self.d["league_playoff_table_slots"] = [1]
        (self.root/"visual.png").write_bytes(b"replaced")
        self.assertTrue(any("visual proof digest" in e for e in validate_playoff_tables(self.d,self.root)))

    def test_rejects_different_page_with_valid_proof_digest(self):
        self.set_playoff_table()
        page = self.d["pages"][0]
        review = next(r for r in page["review_receipts"] if r["scope"] == "visual")
        Image.new("RGB",(390,693),(44,33,22)).save(self.root/"visual.png")
        review["evidence_sha256"] = digest(self.root/"visual.png")
        self.assertTrue(any("pixels differ" in e for e in validate_playoff_tables(self.d,self.root)))
        review.update(evidence_path=page["asset_path"],evidence_sha256=page["asset_sha256"])
        self.assertEqual(validate_playoff_tables(self.d,self.root), [])

    def set_delivery_receipt(self):
        self.d.update(season=2026,issue_id="fixture-5")
        data = {key:self.d[key] for key in ("league_id","season","week","issue_id")}
        data.update(status="SENT",destination="Fixture league",confirmation_id="fixture-message-3",
                    sent_at="2026-10-14T14:14:00Z",pdf_sha256=self.d["published_artifact_sha256"])
        path = self.root / "delivery.json"
        path.write_text(json.dumps(data))
        self.d["league_delivery"] = {"status":"SENT","path":path.name,"sha256":digest(path)}
        return path,data

    def test_sent_evidence_separate_from_release(self):
        self.set_delivery_receipt()
        self.assertEqual(validate_evidence(self.d,self.root), [])
        self.d["publication_state"] = "REVIEW"
        self.assertTrue(any("released issue" in e for e in validate_evidence(self.d,self.root)))

    def test_missing_stale_and_unconfirmed_delivery(self):
        path,data = self.set_delivery_receipt()
        for key,value in [("status","READY"),("week",4),("issue_id","other"),("pdf_sha256","c"*64),
                          ("destination",""),("confirmation_id",""),("sent_at","2026-10-14")]:
            with self.subTest(key=key):
                path.write_text(json.dumps(dict(data, **{key:value})))
                self.d["league_delivery"]["sha256"] = digest(path)
                self.assertTrue(any("delivery evidence" in e for e in validate_evidence(self.d,self.root)))
        path.write_text(json.dumps(data))
        self.assertTrue(any("digest mismatch" in e for e in validate_evidence(self.d,self.root)))
        path.unlink()
        self.assertTrue(any("delivery evidence" in e for e in validate_evidence(self.d,self.root)))
if __name__=="__main__":unittest.main()
