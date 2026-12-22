# Weekly Memo OS — Page Production Contract V1

**Status:** V5.6 RC dependency

## Purpose
A compact pre-render contract that turns a page concept into a verifiable production unit.

## Required contract

```yaml
issue_id:
page_id:
page_role:
page_state: PLANNED

narrative_job:
chapter_beat:
reader_takeaway:

fact_dependencies:
fact_lock_receipts:
deterministic_data_fields:

owners_present:
characters_present:
temporal_canon_receipts:
reference_assets:
forbidden_mutations:

encounter:
  venue_id:
  venue_type:
  division_context:
  route_required:
  world_state_in:
  persistent_landmarks:
  provisional_location: false

continuity_in:
continuity_out:

image_tells:
prose_tells:
art_text_ratio:
camera_and_composition:
foreground:
midground:
background:
copy_budget:

adjacent_pages:
rhythm_function:
mobile_risk:
output_format: PNG
output_width_px: 1080
output_height_px: 1920
output_aspect_ratio: '9:16'

failure_conditions:
required_qa:
manual_approval_required:
```

## Forward native raster authority (effective 2026-10-28)

All newly commissioned weekly memo pages, including Week 7 pages not yet approved and all subsequent issues, must be authored as **complete native 1080 × 1920 PNGs (9:16)**. This is the page master, not merely an export target. Preserve integrated editorial copy, score modules, character identity and scene framing. Reject 1024 × 1536 pages as new master candidates. Do not resize/stretch or crop historical 2:3 outputs and declare them compliant: regenerate/recompose into 9:16 or explicitly mark legacy-only. Preexisting published issues and immutable accepted source assets retain their historical geometry. The Commissioner remains responsible for any eventual PDF assembly. A page is not locked until actual PNG IHDR dimensions, mobile readability and human visual QA pass. See `memo-os/native_png_contract.py` for machine validation.

## State rules

PLANNED → CONTRACTED → READY_FOR_RENDER → GENERATED → QA_PENDING → LOCKED

Any material FACT, canon, or world dependency change reopens only affected pages.

## Hard blocks

A page cannot enter READY_FOR_RENDER when:
- required Fact Lock is missing;
- a required character packet is unresolved;
- encounter geography is unresolved;
- factual text is delegated to uncontrolled image generation;
- mobile copy budget is undefined for a text-heavy page.

## Complementarity test

Every contract must answer:
- What does the image communicate that prose should not repeat?
- What does prose communicate that the image cannot show?

If both answers are materially identical, return to composition/copy.

## Proactive specialty advisory dependency (candidate extension)
Before moving to an authorized native pilot, attach the issue's valid [Production Advisory Contract V1](PRODUCTION_ADVISORY_CONTRACT_V1.md) ledger and treatment-specific predecessor/successor and independent review receipts. Unresolved reference, visual, fact, or authority findings remain blocking; a valid advisory ledger is never render authorization.

## Postseason reader-facing naming (Commissioner, 2026-12-22)
For the 2026 opening and quarterfinal lineage, use **ROUND 1 PLAYOFFS** as the reader-facing edition label whenever an edition label appears on a newly produced PNG. Internal identifiers Week 15.1, Week 15.2, W15.1, W15.2 and bare 15.1/15.2 must not appear in visible PNG copy. Retain them in repository metadata and production sheets only; do not regenerate historical accepted assets merely to rename them. The Round 1 cover must use the exact edition label. Validate explicit approved visible-copy strings before generation and inspect the actual PNG/OCR and human-readable lettering after separately authorized native production. An internal text check is not proof of rendered text. No rendering permission is implied.
