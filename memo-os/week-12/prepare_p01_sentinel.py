"""Stage a self-contained Week 12 P01 sentinel for the existing native-chat workflow.

This is input transport, NOT a renderer, approval, or provider attestation.
The actual image attachments must be visible in an authorized host before submission.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile

from PIL import Image
from compile_visual_render_inputs import compile_visual, OUTPUT as EFFECTIVE_VISUAL_INPUTS

ROOT = Path(__file__).resolve().parents[2]
E = Path("memo-os/week-12/production-evidence/resume-2026-12-01/editorial-closure")
RECOVERY = E / "p01-recovery-five-requests-and-gate.json"
PACKETS = E / "png-preflight-packets.json"
PUBLIC_MANIFEST = E / "p01-sentinel/MANIFEST.json"
SUBJECT = "CHAR-AUSTIN-BYARS"
EXPECTED_ROLES = ("primary_identity", "approved_presentation", "Commissioner_correction")

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def require(condition, message):
    if not condition:
        raise ValueError(message)

def load_inputs(root):
    d = json.loads((root / RECOVERY).read_text())
    p = root / PACKETS
    require(d["current_packet_sha256"] == digest(p), "stale recovery input")
    current = json.loads(p.read_text())["packets"][0]
    require(current["page_id"] == "W12-P01", "wrong folio")
    requests = d["requests"]
    require([x["request_id"] for x in requests] == [f"W12-P01-RECOVERY-{c}" for c in "ABCDE"], "wrong queue")
    require(sum(bool(x.get("sentinel")) for x in requests) == 1 and requests[0]["sentinel"], "sentinel ordering")
    a = requests[0]
    require(d["canonical_subject"] == SUBJECT and not d["sentinel_submitted"] and not d["native_render_authorized"], "invalid incident state")
    for r in requests:
        require(r["exact_copy"] == current["exact_reader_copy"], "copy drift")
        require(r["reference_candidates"] == a["reference_candidates"], "reference drift")
        require(r["canvas"] == [1080, 1920] and not r["provider_submission_allowed"], "unauthorized request")
    refs = a["reference_candidates"]
    require(tuple(r["role"] for r in refs) == EXPECTED_ROLES, "wrong reference roles")
    for r in refs:
        source = (root / r["path"]).resolve()
        require(source.is_relative_to(root.resolve()), "reference escaped repository")
        require(digest(source) == r["sha256"], "reference hash mismatch")
        with Image.open(source) as im:
            im.verify()
    effective = compile_visual(root)
    require(json.loads((root / EFFECTIVE_VISUAL_INPUTS).read_text()) == effective, "effective visual input drift")
    a = dict(a, visual_commission=effective["packets"][0]["visual_commission"])
    return d, a

def environment_evidence(a):
    loc = a["visual_commission"]["location"]
    return [loc["location_card"], loc["structural_plate"], *loc["historical_visual_evidence"]]

def brief(a):
    c = a["exact_copy"]
    h = c["historical_score_panel"]
    f = c["score_panel"]
    def typographic(name):
        return name.replace("'","’")
    historical = " — ".join(f"{typographic(name)} {value}" for name, value in h.items() if name not in ("week","caption","caption_is_fictional"))
    final = f"{typographic(f['away'])} {f['away_points']} — {typographic(f['home'])} {f['home_points']}"
    return f"""P01 — GRAND CHRONICLE — ONE NON-PUBLICATION COVER AUDITION

Use only the three attached HMB reference images: 01 primary identity,
02 approved lineup presentation, 03 Commissioner correction. All depict
the SAME character. The correction controls the hood, two red eyes,
black segmented armor, gold chest medallion, gold championship Belt
and crimson-black cape. No face or hair visible. The subject is
His Majesty’s Blood, not a football player or a human in a suit.

Create ONE hyperreal photographic 9:16 portrait cover image, not a collage,
not a still life, not a generic sports poster. Center the Belt Keeper
personally raising a separate removable rectangular caption strip with one
hand, and holding the exposed Week 4 scorecard with the other. Both hands,
the scorecard, strip, hood, red eyes and Belt must remain visible.
Use the P23 later public reveal scene ONLY after its exact site and cinematic
reference are cleared. Current proposed League Chamber source anchors are
the records desk and map wall. These must match P23; do not invent a tribunal,
castle, audience gallery, banners, signage or architecture. Do not depict the
private archive, envelope, football, crown, trophy or unrelated lead character.
Historical context files 04–08 contain the location card, structural plate,
Week 10 published page, arcade material crop, and provenance. These are
reference evidence, not a newly approved cinematic plate. Do not reproduce
Week 10 lettering, figures or banner. If no exact accepted environment
reference is available, STOP before rendering.

Bound visual commission: {a["visual_commission"]["visual_direction"]}
Lettering: {a["visual_commission"]["lettering_direction"]}
Grand Chronicle: monumental photographic hero, restrained bronze and gold,
deep autumn neutrals, purposeful negative space for editorial typography.
Keep the upper masthead area and bottom reader-copy area clear. Do not
invent lettering or scores in the artwork. Leave both prop faces blank
and front-facing enough for deterministic text placement.

Exact eventual page lettering (NOT additional creative instructions):
SCHEMIN’ ’26 · WEEK 12
{c["headline"]}
{c["deck"]}
{c["body"]}
Fictional removable strip: {h["caption"]}
Genuine Week {h["week"]} scorecard: {historical}
Separate Week 12 final: {final}

Output target: single portrait 1080 × 1920 PNG after deterministic finishing.
This is only an isolated concept audition. It cannot confer Character Lock,
Fact Lock, final page approval, shell selection or publication clearance.
Before generating, confirm the three actual image attachments are present.
If unavailable, do not substitute memory, filenames, or prompt-only guesses.
One image only. Stop after the first return for visual inspection.
"""

def verify_public(root):
    """Verify the ready-to-use public handoff, independently of any cache."""
    d, a = load_inputs(root)
    m = json.loads((root / PUBLIC_MANIFEST).read_text())
    require(m["recovery_path"] == str(RECOVERY) and m["recovery_sha256"] == digest(root / RECOVERY), "public recovery drift")
    require(m["source_packet_path"] == str(PACKETS) and m["source_packet_sha256"] == d["current_packet_sha256"], "public packet drift")
    require(m["request_id"] == a["request_id"] and m["subject"] == SUBJECT, "public subject drift")
    require(m["references"] == a["reference_candidates"], "public reference drift")
    require(m["environment_evidence"] == environment_evidence(a), "public environment evidence drift")
    require(m["effective_visual_path"] == str(EFFECTIVE_VISUAL_INPUTS) and m["effective_visual_sha256"] == digest(root / EFFECTIVE_VISUAL_INPUTS), "public visual commission drift")
    p = root / m["prompt_path"]
    require(p.resolve() == (root / PUBLIC_MANIFEST.parent / "P01-SENTINEL-PROMPT.txt").resolve(), "unexpected public prompt path")
    require(digest(p) == m["prompt_sha256"] and p.read_text() == brief(a), "public prompt drift")
    require(not any(m[k] for k in ("provider_attachment_verified","provider_submission_allowed","official_render_authorized")), "false public authority")
    return m

def stage(root, out):
    d, a = load_inputs(root)
    verify_public(root)
    require(not out.exists(), "output directory exists; verify rather than overwrite")
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=".p01-stage-", dir=out.parent))
    try:
        assets = []
        for i, r in enumerate(a["reference_candidates"], 1):
            p = root / r["path"]
            target = tmp / f"{i:02d}-{r['role']}{p.suffix}"
            shutil.copyfile(p, target)
            require(digest(target) == r["sha256"], "copy corruption")
            assets.append({"file": target.name, "role": r["role"], "sha256": r["sha256"]})
        environment = []
        for i, r in enumerate(environment_evidence(a), 4):
            p = root / r["path"]
            target = tmp / f"{i:02d}-{p.name}"
            shutil.copyfile(p, target)
            require(digest(target) == r["sha256"], "environment evidence copy corruption")
            environment.append({"file":target.name,"source_path":r["path"],"sha256":r["sha256"]})
        text = tmp / "P01-SENTINEL-PROMPT.txt"
        text.write_text(brief(a), encoding="utf-8")
        manifest = {
            "state": "LOCAL_INPUTS_STAGED__HOST_ATTACHMENT_REQUIRED",
            "scope": "ONE NON-PUBLICATION AUDITION ONLY",
            "subject": SUBJECT, "request_id": a["request_id"],
            "recovery_sha256": digest(root / RECOVERY),
            "source_packet_sha256": d["current_packet_sha256"],
            "effective_visual_sha256": digest(root / EFFECTIVE_VISUAL_INPUTS),
            "assets": assets, "environment_evidence": environment, "prompt_file": text.name, "prompt_sha256": digest(text),
            "queue": ["A (sentinel)", "B–E held until actual A inspection"],
            "provider_attachment_verified": False, "provider_submission_allowed": False,
            "official_render_authorized": False
        }
        (tmp / "MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+"\n")
        verify(root, tmp)
        tmp.rename(out)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)
    return verify(root, out)

def verify(root, out):
    d, a = load_inputs(root)
    verify_public(root)
    m = json.loads((out / "MANIFEST.json").read_text())
    require(m["recovery_sha256"] == digest(root / RECOVERY) and
            m["source_packet_sha256"] == d["current_packet_sha256"], "stale staged input")
    require(m["request_id"] == a["request_id"] and m["subject"] == SUBJECT, "wrong subject or request")
    require(m["effective_visual_sha256"] == digest(root / EFFECTIVE_VISUAL_INPUTS), "stale visual handoff")
    require(len(m["assets"]) == 3, "incomplete reference set")
    for item, r in zip(m["assets"], a["reference_candidates"]):
        f = out / item["file"]
        require(f.resolve().is_relative_to(out.resolve()), "unsafe staged reference")
        require(item["role"] == r["role"] and item["sha256"] == r["sha256"] and digest(f) == r["sha256"], "staged asset drift")
    evidence = environment_evidence(a)
    require(len(m["environment_evidence"]) == len(evidence), "incomplete environment evidence")
    for item, r in zip(m["environment_evidence"], evidence):
        f = out / item["file"]
        require(f.resolve().is_relative_to(out.resolve()), "unsafe staged environment evidence")
        require(item["source_path"] == r["path"] and item["sha256"] == r["sha256"] and digest(f) == r["sha256"], "staged environment drift")
    p = out / m["prompt_file"]
    require(p.resolve().is_relative_to(out.resolve()) and digest(p) == m["prompt_sha256"] and p.read_text() == brief(a), "staged prompt drift")
    require(not any(m[k] for k in ("provider_attachment_verified","provider_submission_allowed","official_render_authorized")), "false authority")
    return m

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    try:
        m = verify(ROOT, args.out) if args.verify else stage(ROOT, args.out)
        print(json.dumps({"state": m["state"], "assets": len(m["assets"]), "request_id": m["request_id"], "directory": str(args.out), "provider_submission_allowed": False}, indent=2))
    except (OSError, KeyError, ValueError) as exc:
        ap.exit(2, f"HOLD: {exc}\n")
