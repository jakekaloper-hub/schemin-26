"""V5.2-RC collaboration contract executable reference validator.

This module validates fixture semantics only. Production integration must independently
demonstrate that the live orchestration system uses equivalent enforcement.
"""
REASONS = {"MISSING_PROVENANCE", "STALE_INPUT", "INVALID_STATE", "MISSING_DEPENDENCY",
"CONTRACT_VIOLATION", "SOURCE_NOT_APPROVED", "BENCHMARK_LEAKAGE",
"CHARACTER_PACKET_MISMATCH", "UNSUPPORTED_CLAIM", "QA_NOT_PERFORMED",
"WRONG_ARTIFACT_VERSION", "MERCER_FIREWALL_VIOLATION"}
REQUIRED = {"run_id", "assignment_id", "from", "to", "artifact", "artifact_version",
"source_authority", "source_snapshot", "status", "verified_facts",
"interpretations", "assumptions", "unavailable", "unresolved", "confidence",
"qa_already_performed", "prohibited_inferences", "dependencies",
"next_required_action", "next_gate"}

ACK_STATES = frozenset({"ASSIGNED", "ACKNOWLEDGED", "RUNNING", "HANDOFF_READY",
                        "RECEIVED", "VALIDATED"})

def handoff(payload):
    if not isinstance(payload, dict):
        return "CONTRACT_VIOLATION"
    if payload.get("mercer_derived"):
        return "MERCER_FIREWALL_VIOLATION"
    if not REQUIRED.issubset(payload) or not payload.get("source_authority") or not payload.get("source_snapshot"):
        return "MISSING_PROVENANCE"
    if payload.get("stale"):
        return "STALE_INPUT"
    if payload.get("benchmark_only") and payload.get("blank_canvas"):
        return "BENCHMARK_LEAKAGE"
    if payload.get("missing_context"):
        return "CONTRACT_VIOLATION"
    # Envelope status is the ACK stage, not the separate workflow-node state.
    # This is shape/coherence validation only: no authenticated transition
    # history or receipt is inferred from caller-supplied fields.
    status, ack = payload.get("status"), payload.get("ack_state")
    if (not isinstance(status, str) or not isinstance(ack, str)
            or status not in ACK_STATES or ack not in ACK_STATES or status != ack):
        return "INVALID_STATE"
    for key in ("run_id", "assignment_id", "from", "to", "artifact",
                "trace_id", "work_key"):
        value = payload.get(key)
        if not isinstance(value, str) or not value.strip():
            return "CONTRACT_VIOLATION"
    version = payload.get("artifact_version")
    if type(version) is not int or version < 1:
        return "WRONG_ARTIFACT_VERSION"
    return "VALID"

def ready(dependencies):
    return all(state == "PASSED" for state in dependencies)

def work_key(*material_inputs):
    return tuple(material_inputs)

def correction(affected, locked):
    affected = set(affected)
    return {"reopen": affected, "preserve": set(locked) - affected}

def release_allowed(artifacts, expected_ids=None):
    """Reference gate: require an independently supplied authoritative inventory.

    The caller must bind expected_ids to the accepted edition manifest, never
    derive it from the submitted artifacts. Missing authority fails closed.
    """
    if not isinstance(expected_ids, (list, tuple, set, frozenset)) or not expected_ids:
        return False
    if any(not isinstance(x, str) or not x.strip() for x in expected_ids):
        return False
    expected = set(expected_ids)
    if len(expected) != len(expected_ids):
        return False
    if not isinstance(artifacts, (list, tuple)) or len(artifacts) != len(expected):
        return False
    seen = set()
    for item in artifacts:
        if not isinstance(item, dict):
            return False
        page_id = item.get("page_id")
        if not isinstance(page_id, str) or page_id not in expected or page_id in seen:
            return False
        if item.get("state") != "PASSED" or item.get("qa") != "PASS":
            return False
        seen.add(page_id)
    return seen == expected

def route(defect):
    return {"QA_FAILURE": "responsible_checkpoint", "CHARACTER_FAILURE": "Character / Art",
            "MOBILE_FAILURE": "Design / Layout", "MISSING_EVIDENCE": "Data / Research"}.get(defect, "Executive Control")

def escalation_needed(reason):
    return reason in {"OWNER_POLICY_EXCEPTION", "AMBIGUOUS_CANON", "MAJOR_CREATIVE_TRADEOFF"}

def acknowledged(handoff_state):
    return handoff_state in {"RECEIVED", "VALIDATED"}

def accept(payload):
    return handoff(payload) == "VALID" and acknowledged(payload.get("ack_state"))
