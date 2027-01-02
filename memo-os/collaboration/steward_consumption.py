"""Draft durable receipt-consumption primitive for P0 #268.

Not a receiver, signer, ECS binding authority, or gate runner. The caller must
provide the *independently activated* ECS binding and protected local SQLite
database path; neither may originate from a producer handoff. A recorded
receipt is not a workflow transition. External dispatch and transactional
outbox/recovery remain separate integration requirements.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sqlite3
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "adapter", Path(__file__).with_name("execution_adapter.py")
)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)

SCOPE = ("assignment_id", "run_id", "trace_id", "work_key", "artifact",
         "artifact_version", "artifact_sha256", "source_snapshot")


def record_receipt(db_path, task_id, handoff, active_binding, registry=None):
    """Record a verified receipt once; identical retries never record twice.

    Only a trusted ECS process may supply active_binding and db_path. This
    primitive does not establish that trust or authorize downstream work.
    SQLite is a single-host candidate, not a distributed runtime.
    """
    if not isinstance(active_binding, dict) or not isinstance(handoff, dict):
        return {"recorded": False, "reason": "CONTRACT_VIOLATION"}
    if set(active_binding) != set(SCOPE):
        return {"recorded": False, "reason": "MISSING_PROVENANCE"}
    if any(type(active_binding[k]) is not type(handoff.get(k))
           or active_binding[k] != handoff.get(k) for k in SCOPE):
        return {"recorded": False, "reason": "STEWARDSHIP_SCOPE_MISMATCH"}
    outcome = adapter.evaluate_assignment(task_id, handoff, registry)
    if outcome.get("status") != "READY":
        return {"recorded": False, "reason": outcome.get("reason", "INVALID_STATE")}
    # Store a digest, not private evidence or a signing key. The signed
    # original must be preserved by the independent receipt archive.
    digest = hashlib.sha256(json.dumps(
        handoff["steward_receipt"], sort_keys=True, separators=(",", ":"),
        ensure_ascii=False
    ).encode("utf-8")).hexdigest()
    con = None
    try:
        path = Path(db_path)
        if not path.is_absolute():
            return {"recorded": False, "reason": "CONTRACT_VIOLATION"}
        con = sqlite3.connect(str(path), timeout=5, isolation_level=None)
        con.execute("PRAGMA synchronous=FULL")
        con.execute("BEGIN IMMEDIATE")
        con.execute("""CREATE TABLE IF NOT EXISTS steward_consumption (
            assignment_id TEXT NOT NULL, artifact_version INTEGER NOT NULL,
            work_key TEXT NOT NULL UNIQUE, receipt_digest TEXT NOT NULL UNIQUE,
            PRIMARY KEY (assignment_id, artifact_version)
        )""")
        rows = con.execute(
            "SELECT assignment_id, artifact_version, work_key, receipt_digest "
            "FROM steward_consumption WHERE (assignment_id=? AND artifact_version=?) "
            "OR work_key=? OR receipt_digest=?",
            (task_id, handoff["artifact_version"], handoff["work_key"], digest)
        ).fetchall()
        row = (task_id, handoff["artifact_version"], handoff["work_key"], digest)
        if rows:
            con.rollback()
            return {"recorded": False, "reason": "ALREADY_RECORDED" if rows == [row]
                    else "CONTRACT_VIOLATION"}
        con.execute("INSERT INTO steward_consumption VALUES (?, ?, ?, ?)", row)
        con.commit()
        return {"recorded": True, "reason": "RECORDED", "receipt_digest": digest}
    except (sqlite3.Error, OSError, TypeError, ValueError):
        if con is not None:
            try:
                con.rollback()
            except sqlite3.Error:
                pass
        return {"recorded": False, "reason": "RECEIPT_STORE_UNAVAILABLE"}
    finally:
        if con is not None:
            con.close()
