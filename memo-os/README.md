# Weekly Memo OS

Canonical home of the Schemin '26 Weekly Memo production system.

## Benchmark authority

**Current Memo benchmark is resolved dynamically, never hard-coded from historical prominence.**

Use `governance/publication-manifest/memo_reference_resolver.py` + `PUBLICATION_MANIFEST_V1.json`.

Current state:
- Week 2 `Week 2 memo.pdf` — canonical for Week 2; **HISTORICAL_GOLD_STANDARD**.
- Week 3 `Pro_Schemin_Week_3_Memo_Final.pdf` — **CURRENT_BENCHMARK**.
- Week 4 — unreleased/blocked and ineligible to satisfy latest/current until its release gate passes and benchmark promotion is transacted.

A historical gold standard remains useful for regression and craft comparison. It is not the default current reference. Search similarity, filename friendliness, prior prompt frequency, or an old “gold standard” label cannot override release authority.

## Fail-closed rule

Explicit week → exact released week only.  
latest/current/benchmark → highest released CURRENT_BENCHMARK.  
unreleased/unknown week → no substitution.

## Production lifecycle
1. Intake
2. Data verification/freeze
3. Rename + canon reconciliation
4. Pre-production
5. Page architecture
6. Copy
7. Art direction
8. Page production
9. Page-by-page QA
10. Final assembly
11. Mobile-readability audit
12. Publication package
13. Postmortem / OS patch

Historical outputs are regression evidence, not current-state defaults or templates to copy verbatim.

## Weekly analytics intake — Week 10 onward

During data verification/freeze, run the existing Data Gateway playoff-context
runner against the current complete provider capture and record the candidate
or precise hold. `--memo-output` invokes `playoff_context_adapter.py`; optional
`--previs` attaches data to existing pages. Source scope/date/hashes and freshness
travel with it. League/season/page identity and release fields are preserved.

Week 10 uses P27 standings, P28 divisions, P29 scoring form, P30 playoff picture,
P31 next-week preview and P35 GOTW stakes. Later weeks require their actual page
bindings. Forecasts currently fail model acceptance, so Memo receives descriptive
data without probabilities or leverage. Read `week-10/playoff-context/README.md`
and the analytics acceptance report. Optional analytics cannot block unrelated
verified content or select GOTW automatically.

The Week 10 packet was generated and checked locally. Authenticated source and
Memo records are not included in this code-only branch; publication of those
records requires explicit approval. The runner accepts local input/output paths.

The earlier production audit found unreconciled pre-MNF copy at PR #315
`96bf06f`. Later finalization at `14b1ad0` resolved the native issue's source and
copy work; that historical audit does not reopen current accepted production.
The adapter retains a full source/copy boundary review, while
`playoff_context_preflight.py` checks explicitly selected additional analytics.
Use actual previs and render inputs; a candidate attachment does not certify
consumption, Fact Lock or final artwork. Existing native proof and production
acceptance remain under Memo authority.


## Final assembly — deterministic PNG-to-PDF (Week 12 recovery)

On macOS, use the existing approved folio inventory as the export input. The
inventory is an asset handoff, **not a second release registry**. It contains
`week`, `selected` in numeric folio order, `missing`, and each selected
entry's `folio`, `filename`, `sha256`, `dimensions`, `bytes`, and
`status`. Only mark a folio `approved` after actual existing Page Lock and
independent page-review evidence. Each forward entry must also reference a
`page_lock_receipt` object with `path` and `sha256`, relative to the approved
PNG root. The referenced JSON must contain `week`, `folio`, `page_state: LOCKED`,
`page_sha256`, and exactly two `review_receipts` (visual and mobile); each
review must bind `decision: PASS`, `page_sha256`, reviewer ID, review time,
evidence path and evidence SHA-256. This is pre-assembly artifact binding,
not authentication of reviewers and not the existing final-PDF review.
Never manufacture these receipts; missing evidence blocks forward assembly.
The expected week and page count must come from the locked flatplan.

```bash
python3 memo-os/compile_memo_pdf.py --root /path/to/approved-pngs \
  --manifest /path/to/asset-inventory.json --week 13 \
  --expected-pages <locked-count> --output /path/to/new-candidate.pdf
```

Requires macOS `sips`, `swiftc`, and Python 3.10+. No model, network service
or third-party dependency is needed. The output and adjacent receipt are
exclusive new files; the receipt is linked first, so a process interruption
may leave a receipt without a PDF, never a PDF without a receipt from this
compiler. Treat an orphan receipt as HOLD and retry with a fresh output name; approved masters are never modified. The compiler
verifies all selected bytes, exact forward-native geometry, coverage/order,
draft exclusion, delivery size, exact DCT JPEG identity through actual PDF page resource references,
uniform blank-source rejection, and rendered source fidelity at full and
390px widths. It uses the recovered Week 12 compression settings (97, 94,
90, 85; strict 95,000,000-byte cap). The receipt is technical evidence only,
not a semantic or visual readability sign-off.

For historical testing ONLY, `--historical-replay` permits recorded selected
candidates and near-9:16 historical dimensions (0.3% relative tolerance,
contain-fit without cropping or stretching). The receipt remains HOLD and
must never replace or promote a publication. See the Week 12 incident
receipt under `memo-os/incidents/`.

Attach the candidate PDF and receipt to the **existing** release candidate,
then run the existing independent artifact and editorial release gates
below. A successful compile cannot change publication status, bypass
Umpire, or substitute a replay for the actual published bytes.

Run `python3 -m unittest discover -s memo-os/tests -p test_compile_memo_pdf.py -v`.
The existing Ubuntu guardrail job runs structural regressions; the actual
native export and rendered-swap/blank tests also have a dedicated macOS CI job.

## Release-candidate artifact gate (Week 5 learning patch)

**Historical Week 5:** User-confirmed distributed 19-page issue is archived as shipped; do not rewrite or backfill with invented pages. Its visible numbering and provenance issues become future-production regression fixtures.

**New candidate checks:** `memo-os/tests/validate_issue.py` checks the structured release manifest (fact parity, pagination, identity/mobility QA status and dual acceptance). `memo-os/tests/validate_artifacts.py` independently opens the proposed PDF and page-master image files, recomputes SHA-256 values from disk, verifies PDF page count, decodes images and renders all PDF pages at 390px width.

Use the *existing* Memo OS release candidate and manifest; do not start a second registry. A candidate manifest uses `pdf_path`, `published_artifact_sha256`, `expected_pages`, and for each page `slot`, `asset_path`, `asset_sha256`, alongside the existing validator fields. Paths resolve relative to the manifest and cannot escape its directory. Examples may be preflighted in review state, but **actual release requires independent, evidence-backed character, mobile, editorial, Scout and Umpire sign-offs**.

Run on a real staged candidate before approving it:

```bash
python3 -m pip install pymupdf pillow
python3 memo-os/tests/validate_artifacts.py path/to/actual/issue-manifest.json
```

The new CI executes synthetic positive/negative artifact regression fixtures. **CI success by itself does not prove the current weekly PDF passed the candidate gate.** Ensure the actual candidate command has run with archived outputs and reviewer receipts before release. The validator detects render failures but does **not** certify human-readability, character likeness, printed numbers embedded inside raster images, FLAIM source authenticity, or canonical geography. Those remain existing independent desks' responsibilities; a literal `PASS` field alone is not proof.



## Native page geometry — forward-only amendment (2026-10-28)

Newly produced weekly memo page PNGs (including unapproved Week 7 commissions and Week 8 onward) use **1080 × 1920 pixels, exact 9:16** as their native composition master. The authoritative fields and lock conditions are in [`PAGE_PRODUCTION_CONTRACT_V1.md`](PAGE_PRODUCTION_CONTRACT_V1.md). Validate actual bytes with `python memo-os/native_png_contract.py <page.png>`; the `test_native_png_contract.py` regression checks run in the Memo Issue Guardrail workflow. Legacy historical page packets and published images are evidence, not forward raster defaults. Changing the documented target is not proof that every generator/assembler has switched; runtime integration and visual acceptance remain independent gates.
