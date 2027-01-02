import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
p = ROOT / "memo-os/collaboration/execution_adapter.py"
spec = importlib.util.spec_from_file_location("adapter", p)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)

def handoff(task_id="CHAR-PORT-002"):
    p = {key: "present" for key in adapter.contract.REQUIRED}
    p.update(assignment_id=task_id, status="VALIDATED", ack_state="VALIDATED",
             artifact_version=1, trace_id="TRACE-TEST", work_key="test/artifact/v1")
    return p

class IntegratedCollaborationTests(unittest.TestCase):
    def test_claimed_validation_without_trusted_receipt_is_blocked(self):
        verdict = adapter.evaluate_assignment("CHAR-PORT-002", handoff())
        self.assertEqual(verdict["status"], "BLOCKED")
        self.assertEqual(verdict["reason"], "MISSING_STEWARD_RECEIPT")
    def test_missing_provenance_blocked(self):
        h = handoff(); h.pop("source_snapshot")
        self.assertEqual(adapter.evaluate_assignment("CHAR-PORT-002", h)["reason"], "MISSING_PROVENANCE")
    def test_unacknowledged_blocked(self):
        h = handoff(); h.update(status="HANDOFF_READY", ack_state="HANDOFF_READY")
        self.assertEqual(adapter.evaluate_assignment("CHAR-PORT-002", h)["reason"], "ACK_MISSING")
    def test_inconsistent_ack_blocks_before_receipt_verification(self):
        h = handoff(); h["status"] = "ASSIGNED"
        self.assertEqual(adapter.evaluate_assignment("CHAR-PORT-002", h),
                         {"status": "BLOCKED", "reason": "INVALID_STATE"})
    def test_private_mercer_blocked(self):
        h = handoff(); h["mercer_derived"] = True
        self.assertEqual(adapter.evaluate_assignment("CHAR-PORT-002", h)["reason"], "MERCER_FIREWALL_VIOLATION")
    def test_malformed_handoff_blocked(self):
        for value in (None, [], ["bad"], "bad", 7, True, 1.5):
            with self.subTest(value=value):
                self.assertEqual(adapter.evaluate_assignment("CHAR-PORT-002", value),
                                 {"status": "BLOCKED", "reason": "CONTRACT_VIOLATION"})
    def test_wrong_assignment_blocked(self):
        self.assertEqual(adapter.evaluate_assignment("CHAR-PORT-002", handoff("OTHER"))["reason"], "CONTRACT_VIOLATION")
    def test_incomplete_dependencies_blocked(self):
        self.assertEqual(adapter.evaluate_assignment("CHAR-PORT-003", handoff("CHAR-PORT-003"))["reason"], "MISSING_DEPENDENCY")
    def test_superseded_dependency_requires_authoritative_rebinding(self):
        registry = adapter.ec.load_registry()
        index = {t["task_id"]: t for t in registry["tasks"]}
        original = index["CHAR-PORT-001"]
        original["status"] = "SUPERSEDED"
        # The legacy scheduler calls this terminal. The SCK gate must not
        # treat retirement, even with historical PASS evidence, as acceptance.
        self.assertTrue(adapter.ec.dependency_complete(index["CHAR-PORT-002"], index))
        self.assertEqual(adapter.evaluate_assignment(
            "CHAR-PORT-002", handoff(), registry)["reason"], "MISSING_DEPENDENCY")
        # A replacement with a claimed supersedes relation does not rebind
        # the original dependency. ECS must explicitly reconcile that edge.
        index["REPO-ARCH-V2-005"]["supersedes"].append("CHAR-PORT-001")
        self.assertEqual(adapter.evaluate_assignment(
            "CHAR-PORT-002", handoff(), registry)["reason"], "MISSING_DEPENDENCY")

    def test_complete_task_not_rescheduled(self):
        self.assertEqual(adapter.evaluate_assignment("CHAR-PORT-001", handoff("CHAR-PORT-001"))["reason"], "INVALID_STATE")
    def test_unknown_task_blocked(self):
        self.assertEqual(adapter.evaluate_assignment("UNKNOWN", handoff("UNKNOWN"))["reason"], "UNKNOWN_ASSIGNMENT")
    def test_benchmark_leakage_blocked(self):
        h = handoff(); h.update(benchmark_only=True, blank_canvas=True)
        self.assertEqual(adapter.evaluate_assignment("CHAR-PORT-002", h)["reason"], "BENCHMARK_LEAKAGE")

if __name__ == "__main__":
    unittest.main()
