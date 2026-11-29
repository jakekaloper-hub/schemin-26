# Week 10 narrated motion memo

Run `python audio-src/build_audio.py` from the motion-memo directory. The script reads the 25 dry sentence takes in `voice-clips`, the line manifest and three cleared sound stems in `audio-src/materials`. It writes `audio.wav`, `cues.json` and `chapter-times.json`. It uses Python 3, NumPy, SciPy and FFmpeg. All edit and caption times are on the 24 fps grid. Chapter end frames are exclusive.

The exported copy came from the three W10-P19, W10-P20 and W10-P21 render-input requests at Schemin revision `944530583902fb8cb0ff93f5ad0fdd3f2baf1cf9`. The repeated matchup heading is spoken once. The three headlines and 15 original sentences remain intact. The final and record captions format the corresponding structured result fields. All four football statistics remain in source order. There is one narrator and no added character dialogue.

To regenerate dry narration, provide the local Kokoro-82M v1.0 ONNX model and styles archive containing af_heart to `python audio-src/narration.py --repo PATH_TO_SCHEMIN --model MODEL.onnx --styles STYLES.npz` with the kokoro_onnx runtime installed. This command reuses takes already in voice-clips. An empty voice-clips directory requests a fresh full narration. Pronunciation substitutions apply only to the voice input. Credits and asset licenses appear in SOUND-CREDITS.txt.
