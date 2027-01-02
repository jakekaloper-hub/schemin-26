"""P0 candidate tests only; signatures are local fixtures, never live ACKs."""
import importlib.util
import os
import pathlib
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from test_v52_steward_receipt import ENV, handoff, signed

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "consumption", ROOT / "memo-os/collaboration/steward_consumption.py"
)
ledger = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ledger)


class StewardConsumptionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = pathlib.Path(temp.name)
        self.path = self.root / "artifact.json"
        self.path.write_text('{"test":"facts"}')
        self.db = self.root / "receipts.sqlite"
        p = patch.object(ledger.adapter.receipt, "ROOT", self.root)
        p.start()
        self.addCleanup(p.stop)
        p = patch.dict(os.environ, ENV)
        p.start()
        self.addCleanup(p.stop)

    def fixture(self, **changes):
        h = handoff()
        h.update(changes)
        h["steward_receipt"] = signed(h, self.path)
        return h

    def record(self, h, binding=None):
        if binding is None:
            binding = {k: h[k] for k in ledger.SCOPE}
        return ledger.record_receipt(self.db, h["assignment_id"], h, binding)

    def count(self):
        with sqlite3.connect(self.db) as con:
            return con.execute("SELECT COUNT(*) FROM steward_consumption").fetchone()[0]

    def test_persistent_identical_retry(self):
        h = self.fixture()
        self.assertTrue(self.record(h)["recorded"])
        self.assertEqual(self.record(h)["reason"], "ALREADY_RECORDED")
        self.assertEqual(self.count(), 1)

    def test_concurrent_identical_retry(self):
        h = self.fixture()
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(lambda _: self.record(h), range(8)))
        self.assertEqual(sum(r["recorded"] for r in results), 1)
        self.assertEqual(sum(r["reason"] == "ALREADY_RECORDED" for r in results), 7)
        self.assertEqual(self.count(), 1)

    def test_conflicting_receipt_same_version(self):
        self.assertTrue(self.record(self.fixture())["recorded"])
        h = self.fixture(trace_id="TRACE-OTHER")
        self.assertEqual(self.record(h)["reason"], "CONTRACT_VIOLATION")
        self.assertEqual(self.count(), 1)

    def test_work_key_reuse_across_versions(self):
        self.assertTrue(self.record(self.fixture())["recorded"])
        h = self.fixture(artifact_version=2)
        self.assertEqual(self.record(h)["reason"], "CONTRACT_VIOLATION")
        self.assertEqual(self.count(), 1)

    def test_new_version_new_work_key(self):
        self.assertTrue(self.record(self.fixture())["recorded"])
        self.assertTrue(self.record(self.fixture(
            artifact_version=2, work_key="test/artifact/v2"))["recorded"])
        self.assertEqual(self.count(), 2)

    def test_unbound_or_wrong_binding(self):
        h = self.fixture()
        self.assertEqual(self.record(h, {})["reason"], "MISSING_PROVENANCE")
        binding = {k: h[k] for k in ledger.SCOPE}
        binding["artifact_version"] = 2
        self.assertEqual(self.record(h, binding)["reason"], "STEWARDSHIP_SCOPE_MISMATCH")
        self.assertFalse(self.db.exists())

    def test_unverified_receipt_not_persisted(self):
        h = self.fixture()
        h["steward_receipt"]["signature"] = "0" * 64
        self.assertEqual(self.record(h)["reason"], "STEWARDSHIP_SIGNATURE_INVALID")
        self.assertFalse(self.db.exists())

    def test_unavailable_storage_fails_closed(self):
        self.db = self.root / "missing" / "receipts.sqlite"
        self.assertEqual(self.record(self.fixture())["reason"], "RECEIPT_STORE_UNAVAILABLE")
        self.assertFalse(self.db.exists())


if __name__ == "__main__":
    unittest.main()
