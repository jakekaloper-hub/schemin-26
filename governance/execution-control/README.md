# Schemin '26 Execution Control V1

This directory is the project adapter for Bullpen's Unified Execution Control Plane.

## Canonical execution state

`TASK_REGISTRY_V1.json` is the normalized machine-readable state for active/materially useful work. It does **not** replace domain authority. Every task points to a controlling `source_authority` and, where available, evidence receipts/tests.

## Current migrated scope

Live/materially useful work is seeded; see [Week 15 issue index](../../memo-os/week-15/_INDEX.md) for the current Memo OS cycle and exact stage checkpoints. Week 15.1 recovery and unresolved custody/draw gates, Week 15.2 Phase 01–06 bounded completions and authorization/render dependencies are registered. Existing older projects remain distinct; no historical checklist imported solely because it exists. For Week 15.2, use exact task ID `MEMO-W15-207` or the Week 15 aliases, not fuzzy prior-week matches. A retrospective registration event records today's evidence reconciliation, not an invented historical execution event.

## Query path

`request → Task Orientation → registry resolution → dependency/blocker check → domain authority → action → evidence → transition → roll-up → next`

## Completion law

A task marked COMPLETE must contain acceptance criteria and PASS evidence. Documentation alone does not satisfy execution unless the task's acceptance contract is itself a documentation deliverable.

## State vocabulary

`NOT_STARTED / READY / IN_PROGRESS / BLOCKED / WAITING_EXTERNAL / DEFERRED / VERIFYING / COMPLETE / SUPERSEDED / CANCELLED / REOPENED`
