# Week 12 PDF assembly recovery — Bullpen #180

Scope: engineering proof and historical publication observation, not a new OS or release authorization. Commissioner reports Week 12 distributed December 2. Existing registry and candidate gates remain unchanged; exact transmitted bytes have not been independently retrieved.

## Evidence and diagnosis
Recovered original successful compiler and verifier from Mac temporary storage. Original was hardcoded to 34 pages, Week 12, output path and source directory, with verification as a separate manually invoked script. The asset inventory contained 34 selected candidates and four archived drafts; its release_approved flag remained false. No earlier failed-assembly traceback recovered from temporary storage or available production conversations; cannot establish historical failure mechanisms or assert queue/concurrency as cause. Actual Week 12 PNGs are all non-native, 941–942 px wide and 1670–1672 px high; replay mode allows 0.3% relative aspect deviation, forward mode retains 1080x1920 exactly. Original compilation used contain-fit, not cropping. The published file remains untouched.

## Local proof
- Actual existing local PDF: Schemin26-W12-The-Reckoning.pdf; 32,547,876 bytes; SHA-256 7135f5d7543e36e4250838ff05228a9df011208d2cbaa7c95bb51ec6d05027d4.
- Replay: same SHA-256 and size; 34 ordered pages, 540x960 pt, first quality setting 97; process exit 0, observed run time 4.76s on this Mac.
- Asset inventory hash a9f48e7aa81a9e6125106558918350f50ccbfb7f46fc82a659e774e0b3b985a9; all source hashes verified before and after.
- Maximum normalized RGB MAE across all pages: full resolution 0.011942453653272008; mobile downsample 0.007281496039665975. Full-resolution reference and PDF render are downsampled with the same kernel for mobile comparison. MAE is a technical diagnostic, not a readability or editorial score.
- 20 new unit tests passed on macOS, including real repeated export, swapped-page and blank-page rejection.
- First historical replay was blocked by too-narrow tolerance; production standard remains unchanged. Initial direct mobile render comparison used inconsistent resampling and failed; corrected comparison uses common downsampling. No historical source or PDF changed.
- Local original and replay PDF not added to Git; receipt and replay retained locally. Independent Umpire and existing publication gate remain HOLD. Registry currently does not represent Week 12 as a released issue; reconcile distribution separately using exact sent artifact/owner receipt and documented exceptions rather than fabricating PASS.

## Bullpen direction
Actual local consultation in mission #180 routed Setup Man primary with Complexity Warrant; Closer recommended actual evidence before engineering. Reuse existing compiler method, no queue expansion, no separate release registry. Prior local consultation is modeled, not independent authenticated acceptance.


## Lifecycle audit and correction (same mission)
The local Bullpen lifecycle audit found three reproduced failures: near-identical
swapped pages passed aggregate MAE, uniform blank selected masters passed, and
self-asserted approval passed without evidence. Actual local Director consultations
(Architect, Umpire, Closer; qwen2.5-coder:7b) recommended exact JPEG resource
hash verification, blank rejection, evidence-bound Page Lock and macOS CI.
All three failure fixtures now reject; also tested tampered and wrong-page
receipts and orphan receipt handling. 26 compiler tests + 7 existing targeted
tests passed on the actual Mac. Replayed all 34 original pages again; byte-for-byte
identical SHA-256 and size as above (7.38 s). Each actual PDF page image stream
is checked against a separately encoded expected JPEG in manifest order.
Forward Page Lock receipt references and underlying visual/mobile evidence
must match source SHA-256; these checks are structural, not identity authentication.
The receipt-first commit reduces the interruption window to a safely blocked
orphan receipt. Dedicated native macOS CI added; exact-head remote results
and independent acceptance remain outstanding. Original PDF and sources unchanged.
