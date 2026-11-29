# Many Unhappy Returns • Director’s cut

[Play the 42.5-second screening copy](./Screening-Copy.mp4) · [Original proof](../Duckhook-HMB-200-Burger.mp4) · [Bullpen screening notes](../SCREENING_REVIEW.md)

The gold ribbon now slips free under Duckhook’s glove. His Majesty’s Blood takes the separate cake off its stand and turns it toward his host. When Duckhook says “Happy birthday to me,” his bill and eyes are in frame. The edit uses the original Week 10 artwork, four lossless sound stems and the approved proof. All shot rendering runs locally.

| Film time | Revision |
|---|---|
| 9–14s | A three-second handoff and two-second ribbon release. The glove passes in front of the photographed bow, and the ribbon clears on the framing used for the next shot. |
| 14–24s | The approved reveal and Duckhook’s reaction use the original compressed video packets. The exposed “200 BURGER” pennant remains on screen briefly again at 24s. |
| 25–29s | HMB reaches in from screen left. His thumb and fingertips load the cake board before it lifts from the stationary stand. Separate elbow and cape movements follow the carry. |
| 29–36.5s | The original single press leads to a new frosting-covered face shot. Six timed bill movements, a blink and a settling head motion give Duckhook the closing line. The crowd dips 5.5 dB under the line, then rises back into the room. |
| 36.5–42.5s | A wider view of the intact burger sits beside the club-green score panel. Exact scores, both records and the margin are fully visible for more than five seconds. |

The gift pickup, cake pickup and frosted-face response use layered 2D articulation. The edit still cuts between the lifting and pressing angles. Dialogue is synthetic, and the face movement is hand-timed to the line. The release includes optional English captions.

## Rebuild

Use Python 3.12, FFmpeg with libx264 and AAC, ffprobe, and Fontconfig. The score uses the P052 upright, bold and italic fonts from URW Base 35 and the DejaVu Sans family. Start in this directory with the adjacent original MP4 present in the repository checkout.

```sh
python -m pip install -r requirements.txt
python render.py --output build/Duckhook-HMB-Directors-Cut.mp4
python verify.py --cut build/Duckhook-HMB-Directors-Cut.mp4
```

The render checks the original film’s SHA-256, builds the four replacement picture sections and sound mix, and assembles the edit at 32 fps. The output is staged before replacement, and an encode must decode fully to pass. Use `--use-rendered-shots` after a successful shot build to adjust assembly without rendering the composites again. The recipe includes its source layers in [inputs](./inputs), its individual shot and mix builders in [src](./src), and the subtitle text in [dialogue.srt](./dialogue.srt).

## Verification

A clean build from the included inputs produced a 1280×720 H.264 MP4 with stereo AAC and an English caption track. All 1,360 video frames and both audio channels decoded. The Umpire checked the ribbon, cake support and carry, single contact, the line at 34.10–35.62s and final 208.76–127.67 result, including the 81.09 margin and both 6–4 records.

The verifier compares decoded frame hashes across 752 frames retained from the approved film, including all 160 frames of the five-second reveal. It also checks the delivered captions against their source text. The final line measures 5.96 dB above the concurrent effects in the stereo mix, up from 0.82 dB in the proof. These measurements are separate from a human listening test.

The checked-in screening copy uses a compact H.264 picture encode with the same cut, audio and captions. The full-quality master is the output of the build command above.

Full-quality release SHA-256: `195215d7b0d10ebf52d144ffd2c876694274764bca7cc360fffa21a7b9b76f51`. Bitwise identity across different encoders and font versions may vary. [Sound credits](./inputs/audio/SOUND-CREDITS.txt)
