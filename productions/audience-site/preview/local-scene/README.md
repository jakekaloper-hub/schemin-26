# Private observer scene review

Load a locally authored environment, prop, and sound at an existing Atlas place. The optional build runs the pinned Spark renderer and Three GLTFLoader on the same WebGL2 scene and camera used by the observer. Rendered candidates last for the page session. The Atlas catalog and publication state stay read-only.

To open a downloaded GitHub Actions review artifact, extract it into a new folder, run `python -m http.server --bind 127.0.0.1 8000` there, and open `http://127.0.0.1:8000/observer.html`. The archive contains all runtime files and a samples folder with the three files used by the browser test. Select all three together to try the importer. The synthetic triangle, single Gaussian and short tone are diagnostic fixtures.

To build from source, use the normal observer catalog and pinned Three vendor preparation from the preview build. From the preview directory, install the review dependencies into a scratch directory and package the review:

```sh
npm install --prefix /tmp/commonwealth-review-deps --ignore-scripts --no-audit --no-fund three@0.187.0 @sparkjsdev/spark@2.4.0
python build_preview.py --catalog ../dist/observer-candidate.json --output ../dist/review/observer.html --no-editions --local-review-modules /tmp/commonwealth-review-deps/node_modules
python -m http.server --directory ../dist/review --bind 127.0.0.1 8000
```

Open `http://127.0.0.1:8000/observer.html`, browse to **Bridge at the Mountain Lake**, and open **Review local scene files** in the place inspector. Choose all three files together. The importer fits the combined bounds to the selected location and preserves the files’ relative coordinates. Use the existing camera to examine the result, play the audio with its control, and remove the candidate to return to the unmodified scene. Input bytes stay in the browser. The dependency pack includes both upstream licenses and is served locally alongside the HTML.

The pilot supports gzip SPZ v2/v3 with SH degree 0–3 and no extension records, self-contained GLB 2.0 meshes with embedded resources supported by the bundled loader, and browser-playable MP3. Compressed textures or meshes requiring extra decoders must first be exported in an uncompressed form. The review budget is 100,000 splats and 32 MiB total at viewport widths under 700 CSS pixels, or 500,000 splats and 96 MiB on wider viewports. Those are import limits, not performance guarantees. Real World Labs exports, full-scale scenes, physical phones and geographic accuracy require separate validation.

With Playwright for Python, Chromium, and ffmpeg installed, run the generated-fixture smoke:

```sh
python local-scene/smoke.py ../dist/review/observer.html
```

The smoke opens the actual bridge inspector at 390 × 844, loads a generated one-splat scene, triangle prop and audio cue, checks playback and removal, and challenges a failed replacement. Use `--chromium /path/to/chrome` for an existing browser or `--software-gpu` for a SwiftShader build.
