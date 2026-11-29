# The 200 Burger • narrated Week 10 memo

[Play the screening copy](./Screening-Copy.mp4) · [Read the original publication copy](./copy.json) · [Follow the timed manuscript](./memo.srt)

This 1:57 edition brings three consecutive illustrated folios into a widescreen reader. All 209 words across the 15 body sentences are displayed and voiced. The repeated matchup heading is read once. Page 21 adds the actual final score, both records, the margin and all four player or defense figures. One synthetic narrator reads the manuscript with room tone, prop sounds and the reaction of the dining room underneath.

| Start | Folio | Chapter |
|---|---|---|
| 0:00.000 | 19 | A Very Generous Guest |
| 0:35.458 | 20 | The 200 Burger |
| 1:02.458 | 21 | Many Unhappy Returns |

## How to build another matchup in this style

1. Start with each folio’s `publication_copy` from its final render-input request. Freeze the headline, deck, body and any result or stat fields together. Split the body on sentence boundaries and check that joining the sentences gives the exact original paragraph.
2. Record one clean narration take per cue. Use speech-friendly pronunciations for names, abbreviations and numbers while keeping the original spelling and punctuation in the visible manuscript. Build the timeline from the actual takes. Put chapter breaks and caption times on the same frame grid.
3. Assign a visual to the action in each sentence. Here the original five-second lid opening accompanies the gift sentence, one separate cake press accompanies the prank, and the true Week 9 cookout panel accompanies the callback. Short holds between sentences give the audience time to read.
4. Carry over the issue’s design. This edition uses the printed masthead, italic matchup line, gold rules, diagonal panel cut, left manuscript column and centered folio number. The spoken sentence takes visual emphasis. The score and stat rows use the final page’s editorial hierarchy, and all three original pages appear at the close.
5. Mix room tone, ribbon, lid, cake and laughter as separate elements. Place transients on picture and leave space under the narration. Verify the encoded audio against the cue recordings and read the numbers directly from the exported video.

The three folios use the publication copy at Schemin commit `944530583902fb8cb0ff93f5ad0fdd3f2baf1cf9`. The hand-timed film dialogue belongs to the separate [director’s cut](../directors-cut/README.md). In this edition the narrator delivers the printed story.

## Render locally

Use Python 3.12, NumPy, SciPy, Pillow, FFmpeg/ffprobe with libx264 and AAC, and Fontconfig. For the intended typography install P052 from URW Base 35, Open Sans, and DejaVu Sans Condensed.

```sh
python audio-src/build_audio.py
python edition.py --output Narrated-Matchup.mp4
python independent_audio_qa.py Narrated-Matchup.mp4
```

The audio build uses included dry narration and sound stems. Rendering the picture uses prepared crops and motion clips with the source ledger in [picture/sources.json](./picture/sources.json). The optional voice-generation instructions are in [audio-src/README.md](./audio-src/README.md). The rebuilt MP4 carries selectable English manuscript captions, three chapter markers and sound credits.

For a chaptered audio edition with the same encoded sound, extract the audio from the finished master.

```sh
ffmpeg -i Narrated-Matchup.mp4 -map 0:a:0 -map_chapters 0 -map_metadata 0 -c:a copy Narrated-Matchup.m4a
```

## Delivery verification

At 1280×720 and 24 fps the full edition runs 2,813 frames (117.208 seconds). The printed artwork, repo text and all 25 encoded narration cues were compared. The audio-only edition carries the same AAC payload as the full video. The independently checked result is His Majesty’s Blood 208.76, Dr. Duckhook 127.67, both 6–4, margin 81.09. The final four figures are Brock Purdy 42.86, Chuba Hubbard 36.90, Jaxon Smith-Njigba 34.10 and Vikings D/ST 26.00. The screening copy uses a smaller picture encode.

Full-quality MP4 SHA-256: `d7db02cd7c0ac59cf12eb7a3e449944f95f17934fff5f45deff62be0985c60c5`. Audio edition SHA-256: `c496597ce2882253a4d96f5eb9f9fa913417b874c74e2f7897aaf5dd05c9a57d`. [Sound credits](./audio-src/SOUND-CREDITS.txt)
