# P01 — Grand Chronicle sentinel

**Repository is the source of truth.** This folder contains the ready-to-use prompt and manifest. The three authoritative image files already live in the public repository; links below point to those exact files. No private Mac vault or prior chat is needed to reconstruct these inputs.

[Exact image prompt](P01-SENTINEL-PROMPT.txt) · [Source manifest](MANIFEST.json) · [Five audition requests](../p01-recovery-five-requests-and-gate.json) · [Current 34-folio packets](../png-preflight-packets.json)

## Canonical reference files

- [primary_identity](../../../../../../canon/characters/assets/CHAR-AUSTIN-BYARS/primary/IMG_2179.jpeg) — SHA-256 `eedfaaf0b2e2dd78a7a32e11aef333cab41278c206b65ec78c4aa4f1fd2c4f76`.
- [approved_presentation](../../../../../../canon/characters/assets/lineups/2026-10-18-crops/CHAR-AUSTIN-BYARS.png) — SHA-256 `e5600122b9a4c85684f968b17b27edafa0b75e9e161ad02ead8329e97794bce3`.
- [Commissioner_correction](../../../../../../canon/characters/assets/CHAR-AUSTIN-BYARS/supplementary/COMMISSIONER_HMB_CORRECTION_2026_10_18.png) — SHA-256 `ed65db3f1271e19db54be94d7a09b7910b333cde79dcaa107020cc54015d5ade`.

## Historical environment references

[Published Week 10 League Chamber page](../../../../environment-references/LOC-LEAGUE-CHAMBER/W10-P26-PUBLISHED-REFERENCE.jpg) · [Arcade material crop](../../../../environment-references/LOC-LEAGUE-CHAMBER/W10-P26-ARCADE-CROP.png). The manifest and export now include these, the registered location card, structural plate and original published-page provenance. They are historical visual evidence, not acceptance of a new camera or exact site.

## Reconstruct from any repository checkout

Run from the repository root, using Python 3 and Pillow (see [pinned QA dependency](../../../../requirements-png-qa.txt)):

```sh
python -m pip install -r memo-os/week-12/requirements-png-qa.txt
python memo-os/week-12/prepare_p01_sentinel.py --out ./p01-sentinel-inputs
python memo-os/week-12/prepare_p01_sentinel.py --out ./p01-sentinel-inputs --verify
```

The exported directory is a disposable working copy, not another authority. Submit only after the three actual references, exact prompt, and approved P01/P23 shared public-site cinematic reference are present in an eligible host. The records desk and map wall are the registered anchors; no invented tribunal or signage. [Current visual render inputs](../effective-visual-render-inputs.json). Stop after A for visual inspection; B–E remain held. No publication or final rendering approval is granted by this package.

No private consultations, local vault contents, account credentials or unpublished personal source files are included.
