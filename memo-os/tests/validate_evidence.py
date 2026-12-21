"""Release evidence gate for new Memo candidates.

Receipts are independent input records with precise artifact bindings; they do
not replace authenticated reviewer verification or actual visual judgment.
"""
import hashlib
import json
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def read_bound_receipt(base, record):
    """Read exact local evidence bytes once, within the release directory."""
    name = record.get("path")
    if not isinstance(name, str) or not name or Path(name).is_absolute():
        raise ValueError("missing or invalid evidence path")
    path = (base / name).resolve()
    if not path.is_relative_to(base):
        raise ValueError("evidence path escapes release directory")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != record.get("sha256"):
        raise ValueError("evidence digest mismatch")
    result = json.loads(raw)
    if not isinstance(result, dict):
        raise ValueError("expected evidence object")
    return result


def percentage_rows(rows):
    """Return exact name-to-percentage pairs, including teams at zero."""
    if not isinstance(rows, list) or len(rows) != 12:
        raise ValueError("expected 12 team rows")
    result = {}
    for row in rows:
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError("invalid team row")
        name, value = row
        if not isinstance(name, str) or not name.strip() or name in result:
            raise ValueError("empty or duplicate team")
        try:
            number = Decimal(str(value).removesuffix("%"))
        except InvalidOperation as exc:
            raise ValueError("invalid qualification percentage") from exc
        if not number.is_finite() or not 0 <= number <= 100:
            raise ValueError("invalid qualification percentage")
        result[name] = number
    return result


def check_table_proof(base, page, review):
    """Accept the selected master or its exact 390-pixel RGB/Lanczos proof."""
    from PIL import Image

    paths = []
    for relative, expected in ((page.get("asset_path"), page.get("asset_sha256")),
                               (review.get("evidence_path"), review.get("evidence_sha256"))):
        if not isinstance(relative, str) or not relative or Path(relative).is_absolute():
            raise ValueError("selected master or visual proof reference missing")
        path = (base / relative).resolve()
        if not path.is_relative_to(base) or digest(path) != expected:
            raise ValueError("selected master or visual proof digest mismatch")
        paths.append(path)
    with Image.open(paths[0]) as master, Image.open(paths[1]) as proof:
        master.load()
        proof.load()
        if page["asset_sha256"] == review["evidence_sha256"]:
            return
        size = (390, round(master.height * 390 / master.width))
        if proof.mode != "RGB" or proof.size != size:
            raise ValueError("visual proof must be an exact 390-pixel RGB rendering of the selected page")
        expected = master.convert("RGB").resize(size, Image.Resampling.LANCZOS)
        if expected.tobytes() != proof.convert("RGB").tobytes():
            raise ValueError("visual proof pixels differ from the selected page")


def validate_playoff_tables(manifest, base):
    """Check full-league data on selected page proofs before PDF assembly.

    The weekly page plan declares physical league_playoff_table_slots ([] for
    none). Each selected page's playoff_table pins a real FFHub capture by
    path, sha256, through_week and run. Its artifact-bound visual review
    transcribes visible_playoff_rows as [full team name, percentage] pairs.
    """
    base = Path(base).resolve()
    pages = manifest.get("pages", [])
    slots = manifest.get("league_playoff_table_slots")
    season, week = manifest.get("season", 2026), manifest.get("week")
    forward = type(season) is int and type(week) is int and (season, week) >= (2026, 13)
    if not isinstance(pages, list) or any(not isinstance(page, dict) for page in pages):
        return ["invalid playoff table page list"]
    table_pages = [page for page in pages if "playoff_table" in page]
    if slots is None and not (forward or table_pages):
        return []
    if (not isinstance(slots, list) or any(type(slot) is not int or slot < 1 for slot in slots)
            or any(type(page.get("slot")) is not int for page in table_pages)
            or len(slots) != len(set(slots)) or sorted(slots) != sorted(page["slot"] for page in table_pages)):
        return ["league playoff table slots must identify every full-league table in the issue"]
    errors = []
    for page in table_pages:
        try:
            spec = page["playoff_table"]
            if not isinstance(spec, dict):
                raise ValueError("missing table source")
            data = read_bound_receipt(base, spec)
            if (str(data.get("league_id")) != str(manifest.get("league_id"))
                    or data.get("season") != season or data.get("through_week") != spec.get("through_week")
                    or type(spec.get("through_week")) is not int or not 0 <= spec["through_week"] <= week):
                raise ValueError("source league, season or through-week mismatch")
            run_name = spec.get("run")
            runs = data.get("runs")
            if not isinstance(run_name, str) or not run_name.strip() or not isinstance(runs, list):
                raise ValueError("missing selected FFHub run")
            matches = [r for r in runs if isinstance(r, dict) and r.get("name") == run_name]
            if len(matches) != 1:
                raise ValueError("selected FFHub run must occur once")
            table = matches[0]["tables"][0]
            if not isinstance(table, list) or not table or table[0][0] != "Team Name" or table[0][-1] != "Total":
                raise ValueError("FFHub qualification header mismatch")
            width = len(table[0])
            if any(not isinstance(row, list) or len(row) != width for row in table[1:]):
                raise ValueError("incomplete FFHub source row")
            expected = percentage_rows([[r[0], r[-1]] for r in table[1:]])
            visual = [r for r in page.get("review_receipts", []) if isinstance(r, dict) and r.get("scope") == "visual"]
            if len(visual) != 1:
                raise ValueError("one visual transcription required")
            review = visual[0]
            if (not page.get("asset_sha256") or review.get("page_sha256") != page["asset_sha256"]
                    or review.get("decision") != "PASS" or not review.get("reviewer_id")
                    or not review.get("reviewed_at")):
                raise ValueError("visual transcription unbound to selected page")
            check_table_proof(base, page, review)
            actual = percentage_rows(review.get("visible_playoff_rows"))
            if expected != actual:
                raise ValueError("visible team names or qualification values differ from source")
        except (KeyError, IndexError, TypeError, OSError, ValueError) as exc:
            errors.append(f"page {page.get('slot')}: league playoff table: {exc}")
    return errors


def check_league_delivery(manifest, base):
    delivery = manifest.get("league_delivery")
    if delivery is None:
        return []
    if not isinstance(delivery, dict):
        return ["invalid league delivery declaration"]
    status = delivery.get("status")
    if status in ("NOT_SENT", "UNVERIFIED"):
        return []
    if status != "SENT" or manifest.get("publication_state") not in ("PUBLISHED", "RELEASED"):
        return ["league delivery requires an explicit sent claim on a released issue"]
    try:
        receipt = read_bound_receipt(base, delivery)
        for key in ("league_id", "season", "week", "issue_id"):
            if manifest.get(key) is None or receipt.get(key) != manifest[key]:
                raise ValueError("issue binding mismatch: " + key)
        pdf_sha = manifest.get("published_artifact_sha256")
        if not pdf_sha or receipt.get("pdf_sha256") != pdf_sha or receipt.get("status") != "SENT":
            raise ValueError("sent status or PDF digest mismatch")
        if not all(isinstance(receipt.get(k), str) and receipt[k].strip() for k in ("destination", "confirmation_id", "sent_at")):
            raise ValueError("destination, send confirmation and timestamp required")
        if datetime.fromisoformat(receipt["sent_at"].replace("Z", "+00:00")).utcoffset() is None:
            raise ValueError("send timestamp requires a timezone")
    except (OSError, ValueError, TypeError) as exc:
        return [f"league delivery evidence: {exc}"]
    return []


def validate_evidence(manifest, base):
    base = Path(base).resolve()
    errors = check_league_delivery(manifest, base)
    if manifest.get("publication_state") not in ("RELEASED", "PUBLISHED"):
        return errors
    errors.extend(validate_playoff_tables(manifest, base))
    # Prospective issues must present the signed Founder release transaction.
    # Historical published weeks are not retroactively rewritten.
    if manifest.get("season") == 2026 and isinstance(manifest.get("week"), int) and manifest["week"] >= 6:
        state_path = manifest.get("founder_release_state_path")
        if not isinstance(state_path, str) or not state_path:
            errors.append("Founder release transaction missing")
        else:
            state_file = (Path(base).resolve() / state_path).resolve()
            if not state_file.is_relative_to(Path(base).resolve()) or not state_file.is_file():
                errors.append("Founder release transaction inaccessible")
            else:
                try:
                    import sys
                    root = Path(__file__).resolve().parents[2]
                    if str(root) not in sys.path:
                        sys.path.insert(0, str(root))
                    from governance.publication.founder_approval_runtime import inspect, verify_receipt
                    issue = inspect(state_file)
                    if issue.get("state") != "RELEASED":
                        errors.append("Founder transaction not released")
                    if str(issue.get("issue_id")) != str(manifest.get("issue_id")):
                        errors.append("Founder transaction issue mismatch")
                    if issue.get("final_pdf_sha256") != manifest.get("published_artifact_sha256"):
                        errors.append("Founder transaction PDF mismatch")
                    # The signed persisted state proves integrity, not actual upstream
                    # identity-provider authentication or reviewer independence.
                    approvals = issue.get("approvals", {})
                    for slot, gate, expected_hash in (
                        ("creative", "CREATIVE_DIRECTION", issue.get("approved_plan_sha256")),
                        ("publication", "FINAL_PUBLICATION", issue.get("final_pdf_sha256")),
                    ):
                        approval = approvals.get(slot, {})
                        if approval.get("gate") != gate or approval.get("artifact_sha256") != expected_hash or approval.get("decision") != "APPROVED":
                            errors.append("Founder approval absent or stale: " + slot)
                except Exception as exc:
                    errors.append("Founder transaction integrity or verification failure: " + type(exc).__name__)
    receipt_path = manifest.get("provider_receipt_path")
    if not receipt_path:
        errors.append("provider receipt required")
    else:
        source = (base / receipt_path).resolve()
        if not source.is_relative_to(base) or not source.is_file():
            errors.append("provider receipt inaccessible")
        elif digest(source) != manifest.get("provider_receipt_sha256"):
            errors.append("provider receipt hash mismatch")
        else:
            try:
                receipt = json.loads(source.read_text())
                if receipt.get("league_id") != manifest.get("league_id") or receipt.get("week") != manifest.get("week"):
                    errors.append("provider league/week mismatch")
                games = receipt.get("matchups", [])
                if len(games) != 6 or len({t for g in games for t in (g.get("home"), g.get("away"))}) != 12:
                    errors.append("provider receipt must contain six games and twelve unique teams")
                frozen = {g.get("matchup_key"): g.get("final_scores") for g in games}
                if frozen != manifest.get("results"):
                    errors.append("independent provider result mismatch")
                if receipt.get("source") != "FLAIM_ESPN" or receipt.get("status") != "FINAL":
                    errors.append("provider provenance/finality unresolved")
            except (ValueError, TypeError, KeyError):
                errors.append("provider receipt malformed")
    pdf_sha = manifest.get("published_artifact_sha256")
    for page in manifest.get("pages", []):
        n = page.get("slot")
        required = {"character", "atlas", "visual", "mobile"}
        if not page.get("characters"):
            required.remove("character")
        receipts = page.get("review_receipts")
        if not isinstance(receipts, list):
            errors.append(f"page {n}: reviewer receipts missing")
            continue
        seen = set()
        for rec in receipts:
            if not isinstance(rec, dict):
                errors.append(f"page {n}: invalid review receipt")
                continue
            scope = rec.get("scope")
            if scope in seen:
                errors.append(f"page {n}: duplicated {scope} review")
            seen.add(scope)
            if rec.get("decision") != "PASS" or not rec.get("reviewer_id") or not rec.get("reviewed_at") or not rec.get("evidence_path"):
                errors.append(f"page {n}: incomplete {scope} approval evidence")
            if rec.get("page_sha256") != page.get("asset_sha256") or rec.get("pdf_sha256") != pdf_sha:
                errors.append(f"page {n}: {scope} approval not artifact-bound")
            path = rec.get("evidence_path")
            if isinstance(path, str):
                evidence = (base / path).resolve()
                if not evidence.is_relative_to(base) or not evidence.is_file() or digest(evidence) != rec.get("evidence_sha256"):
                    errors.append(f"page {n}: {scope} evidence bytes missing/mismatched")
            if scope in {"character", "atlas", "visual", "mobile"} and isinstance(path, str):
                try:
                    from PIL import Image
                    with Image.open(evidence) as img:
                        img.verify()
                except (OSError, ValueError, NameError):
                    errors.append(f"page {n}: {scope} evidence is not a readable image")
            if scope == "character" and not rec.get("canonical_character_ids"):
                errors.append(f"page {n}: character source identifiers absent")
            if scope == "character" and not rec.get("reference_sha256"):
                errors.append(f"page {n}: canonical character source hash absent")
            if scope == "atlas" and not rec.get("venue_id"):
                errors.append(f"page {n}: Atlas venue absent")
        if not required.issubset(seen):
            errors.append(f"page {n}: missing independent review scopes {sorted(required-seen)}")
    ump = manifest.get("umpire_receipt")
    if not isinstance(ump, dict) or ump.get("decision") != "PASS" or not ump.get("reviewer_id") or not ump.get("reviewed_at") or ump.get("pdf_sha256") != pdf_sha:
        errors.append("independent Umpire evidence not bound to released PDF")
    else:
        identity = ump["reviewer_id"]
        if any(identity == r.get("reviewer_id") for p in manifest.get("pages", []) for r in p.get("review_receipts", []) if isinstance(r, dict)):
            errors.append("Umpire is not independent of page approvals")
    return errors
