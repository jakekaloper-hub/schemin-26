"""V5.2 collaboration gate for the canonical execution-control task registry.

Fail closed on invalid handoffs and unresolved task dependencies. This adapter
uses the existing registry, not a second scheduler or release authority.
"""
from __future__ import annotations
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

ec = _load(ROOT / "governance/execution-control/validate_execution_control.py", "execution_control")
contract = _load(ROOT / "memo-os/collaboration/v52_contract.py", "v52_contract")
receipt = _load(ROOT / "memo-os/collaboration/steward_receipt.py", "steward_receipt")

def evaluate_assignment(task_id: str, handoff: dict, registry: dict | None = None) -> dict:
    data = registry if registry is not None else ec.load_registry()
    errors = ec.validate_registry(data)
    if errors:
        return {"status": "BLOCKED", "reason": "INVALID_REGISTRY", "details": errors}
    index = {task["task_id"]: task for task in data["tasks"]}
    task = index.get(task_id)
    if task is None:
        return {"status": "BLOCKED", "reason": "UNKNOWN_ASSIGNMENT"}
    if task["status"] in {"COMPLETE", "SUPERSEDED", "CANCELLED", "BLOCKED", "WAITING_EXTERNAL", "DEFERRED"}:
        return {"status": "BLOCKED", "reason": "INVALID_STATE"}
    # A retired dependency is not an accepted replacement. The canonical
    # registry must be explicitly rebound to an independently accepted successor
    # by ECS before this SCK gate may consume its evidence. The generic registry
    # helper treats SUPERSEDED as terminal, not as evidence of replacement.
    if any(index.get(dep, {}).get("status") == "SUPERSEDED"
           for dep in task.get("dependencies", [])):
        return {"status": "BLOCKED", "reason": "MISSING_DEPENDENCY"}
    if task.get("blocked_by") or not ec.dependency_complete(task, index):
        return {"status": "BLOCKED", "reason": "MISSING_DEPENDENCY"}
    if not isinstance(handoff, dict):
        return {"status": "BLOCKED", "reason": "CONTRACT_VIOLATION"}
    if handoff.get("assignment_id") != task_id:
        return {"status": "BLOCKED", "reason": "CONTRACT_VIOLATION"}
    result = contract.handoff(handoff)
    if result != "VALID":
        return {"status": "BLOCKED", "reason": result}
    signed_result = receipt.verify(handoff)
    if signed_result != "VALID":
        return {"status": "BLOCKED", "reason": signed_result}
    return {"status": "READY", "reason": "SIGNED_STEWARD_VALIDATED", "task_id": task_id}
