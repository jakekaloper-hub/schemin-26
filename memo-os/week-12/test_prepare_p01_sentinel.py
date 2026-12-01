"""Regression tests for the isolated P01 input-transfer boundary."""
import json
import copy
from pathlib import Path
import tempfile
import unittest

import prepare_p01_sentinel as s

class SentinelStagingTests(unittest.TestCase):
    def test_exact_staging_and_verify(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"stage"
            m=s.stage(s.ROOT,out)
            self.assertEqual(m,s.verify(s.ROOT,out))
            self.assertEqual(len(m["assets"]),3)
            self.assertFalse(m["provider_submission_allowed"])

    def test_changed_prompt_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"stage"
            m=s.stage(s.ROOT,out)
            p=out/m["prompt_file"]
            p.write_text("generic football poster")
            with self.assertRaisesRegex(ValueError,"staged prompt drift"):
                s.verify(s.ROOT,out)

    def test_changed_reference_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"stage"
            m=s.stage(s.ROOT,out)
            (out/m["assets"][0]["file"]).write_bytes(b"wrong asset")
            with self.assertRaisesRegex(ValueError,"staged asset drift"):
                s.verify(s.ROOT,out)

    def test_missing_reference_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"stage"
            m=s.stage(s.ROOT,out)
            (out/m["assets"][1]["file"]).unlink()
            with self.assertRaises(OSError):
                s.verify(s.ROOT,out)

    def test_false_authority_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"stage"
            s.stage(s.ROOT,out)
            f=out/"MANIFEST.json"
            m=json.loads(f.read_text())
            m["provider_submission_allowed"]=True
            f.write_text(json.dumps(m))
            with self.assertRaisesRegex(ValueError,"false authority"):
                s.verify(s.ROOT,out)

    def test_no_silent_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"stage"
            s.stage(s.ROOT,out)
            with self.assertRaisesRegex(ValueError,"output directory exists"):
                s.stage(s.ROOT,out)

    def test_scorecard_uses_exact_packet_fields(self):
        _, a=s.load_inputs(s.ROOT)
        q=copy.deepcopy(a)
        q["exact_copy"]["score_panel"]["away_points"]="999.99"
        self.assertIn("His Majesty’s Blood 999.99",s.brief(q))
        self.assertNotIn("223.14",s.brief(q))

    def test_public_handoff_matches_current_packet(self):
        m=s.verify_public(s.ROOT)
        self.assertEqual(len(m["references"]),3)
        self.assertFalse(m["provider_submission_allowed"])

    def test_missing_environment_evidence_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"stage"
            m=s.stage(s.ROOT,out)
            self.assertEqual(len(m["environment_evidence"]),5)
            (out/m["environment_evidence"][3]["file"]).unlink()
            with self.assertRaises(OSError):
                s.verify(s.ROOT,out)
