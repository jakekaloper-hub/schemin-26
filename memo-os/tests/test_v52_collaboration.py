import importlib.util
import pathlib
import unittest

path = pathlib.Path(__file__).resolve().parents[1] / "collaboration" / "v52_contract.py"
spec = importlib.util.spec_from_file_location("v52_contract", path)
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)

def valid():
    p = {k: "present" for k in v.REQUIRED}
    p.update(status="VALIDATED", ack_state="VALIDATED", artifact_version=1,
             trace_id="TRACE-TEST", work_key="test/artifact/v1")
    return p

class CollaborationAcceptance(unittest.TestCase):
    def test_COLLAB_001(self):
        p = valid(); p.pop("source_authority")
        self.assertEqual(v.handoff(p), "MISSING_PROVENANCE")
    def test_COLLAB_002(self):
        self.assertFalse(v.ready(["PASSED", "WAITING"]))
    def test_COLLAB_003(self):
        p = valid(); p.update(benchmark_only=True, blank_canvas=True)
        self.assertEqual(v.handoff(p), "BENCHMARK_LEAKAGE")
    def test_COLLAB_004(self):
        self.assertEqual(v.work_key("W03", "snapshot7"), v.work_key("W03", "snapshot7"))
        self.assertNotEqual(v.work_key("W03", "snapshot7"), v.work_key("W03", "snapshot8"))
    def test_COLLAB_005(self):
        x = v.correction(["page2"], ["page1", "page2", "page3"])
        self.assertEqual(x["reopen"], {"page2"})
        self.assertEqual(x["preserve"], {"page1", "page3"})
    def test_COLLAB_006(self):
        self.assertEqual(v.route("CHARACTER_FAILURE"), "Character / Art")
    def test_COLLAB_007(self):
        self.assertFalse(v.escalation_needed("ROUTINE_DEFECT"))
    def test_COLLAB_008(self):
        p = valid(); p.update(status="HANDOFF_READY", ack_state="HANDOFF_READY")
        self.assertFalse(v.accept(p))
    def test_COLLAB_009(self):
        self.assertFalse(v.release_allowed([{"page_id": "P01", "state": "SUPERSEDED", "qa": "PASS"}], ["P01"]))
    def test_COLLAB_010(self):
        p = valid(); p["mercer_derived"] = True
        self.assertEqual(v.handoff(p), "MERCER_FIREWALL_VIOLATION")
    def test_COLLAB_011(self):
        p = valid(); p["missing_context"] = True
        self.assertEqual(v.handoff(p), "CONTRACT_VIOLATION")
    def test_COLLAB_012(self):
        self.assertFalse(v.ready(["BLOCKED"]))
    def test_valid_handoff(self):
        self.assertTrue(v.accept(valid()))
    def test_typed_ack_envelope_shape(self):
        for state in v.ACK_STATES:
            p = valid(); p.update(status=state, ack_state=state)
            self.assertEqual(v.handoff(p), "VALID")
        for field, value, reason in (
            ("status", "ASSIGNED", "INVALID_STATE"),
            ("status", "UNKNOWN", "INVALID_STATE"),
            ("ack_state", [], "INVALID_STATE"),
            ("to", None, "CONTRACT_VIOLATION"),
            ("trace_id", "", "CONTRACT_VIOLATION"),
            ("work_key", None, "CONTRACT_VIOLATION"),
            ("artifact_version", True, "WRONG_ARTIFACT_VERSION"),
            ("artifact_version", 0, "WRONG_ARTIFACT_VERSION"),
        ):
            with self.subTest(field=field, value=value):
                p = valid(); p[field] = value
                self.assertEqual(v.handoff(p), reason)
                self.assertFalse(v.accept(p))
        for field in ("trace_id", "work_key"):
            p = valid(); p.pop(field)
            self.assertEqual(v.handoff(p), "CONTRACT_VIOLATION")
        for value in (None, [], "bad", 7, True):
            self.assertEqual(v.handoff(value), "CONTRACT_VIOLATION")

    def test_unverified_release(self):
        self.assertFalse(v.release_allowed([{"page_id": "P01", "state": "PASSED", "qa": "FAIL"}], ["P01"]))

    def test_release_requires_exact_week12_inventory(self):
        expected = [f"W12-P{i:02d}" for i in range(1, 35)]
        full = [{"page_id": p, "state": "PASSED", "qa": "PASS"} for p in expected]
        self.assertTrue(v.release_allowed(full, expected))
        cases = [
            ([], expected), (full[:1], expected),
            ([full[0]] * 34, expected),
            (full[:-1] + [{"page_id": "W12-P99", "state": "PASSED", "qa": "PASS"}], expected),
            (full, None), (full, []), (full, expected + [expected[0]]),
            (full, "W12-P01"), (full, expected[:-1] + [None]),
            (None, expected), (full[:-1] + [None], expected),
            (full[:-1] + [{"page_id": [], "state": "PASSED", "qa": "PASS"}], expected),
            (full[:-1] + [{"page_id": expected[-1], "state": "PASSED", "qa": "FAIL"}], expected),
        ]
        for artifacts, ids in cases:
            with self.subTest(artifacts=artifacts, ids=ids):
                self.assertFalse(v.release_allowed(artifacts, ids))

if __name__ == "__main__":
    unittest.main()
