# POV video pipeline

This is the editing pipeline behind *POV: the CIA ladder*. It takes a folder of numbered still images and a narration track and turns them into a captioned video with camera motion and music, in the style of the reference video. It makes 16:9 (1920x1080) by default; set `FMT=916` for 9:16 (1080x1920).

## Style (taken from the reference video)
- **Cuts:** a hard cut about every 3 s, always placed in a gap between words. There are no transitions.
- **Camera:** each shot moves gently, cycling through a slow push-in (1.00→1.07), a slow pull-out and a sideways drift.
- **Keyword captions:** two styles.
  - `hand`: white Kalam Bold marker text with a black outline, slightly rotated, with a red underline that draws itself in.
  - `pop`: yellow Anton capitals with a dark brown outline.
  - Both pop in over about 4 frames and stay on screen for up to 2.8 s.
- **Music:** a synthesized dark minor pad (Dm, Bb, Gm, A) with a soft low pulse. Near the end it switches to warm chords (F, C, Dm, Bb). It sits at -21 dB, dips under the voice, and the full mix is normalised to -14 LUFS.

## Requirements
ffmpeg plus `pip install -r requirements.txt`. The first run downloads the Whisper `small.en` model from huggingface.co.

## Work folder layout
Every script reads from and writes to `$WORK` (default `work/`):

```
work/
  vo.mp3            narration
  imgs/001.webp …   images in story order, 1920x1080 (any format PIL reads, named NNN.webp)
  plan_data.py      the edit decisions for this story (see below)
```

## Steps
```bash
export WORK=work FMT=169
python3 scripts/tx.py $WORK/vo.mp3 $WORK/vo_words.json small.en   # word-level timestamps
# write $WORK/plan_data.py   (start from examples/cia_ladder_plan_data.py)
python3 scripts/plan.py                    # -> plan.json: image cut times, shots, captions
python3 scripts/sb.py && python3 scripts/sbhtml.py   # -> storyboard.html for approval
WARM_AT=943 python3 scripts/music.py       # -> music.wav (WARM_AT = when the warm ending starts, in seconds)
./mix.sh                                   # -> mix.wav
./render.sh output/video_16x9.mp4 4        # 4 parallel workers, ~450 MB for 17 min
./chapters.sh output/video_16x9.mp4 5      # 5 chapters cut at image changes, verified lossless
./upload_drive.sh <drive_folder_id> $WORK/chapters/*.mp4
```

## plan_data.py
- **`IMAGES`:** `{n: (anchor phrase, [focus x positions])}`. Image *n* cuts in just before the first time its anchor phrase is spoken, searching forward from the previous image's anchor. The focus positions (0 to 1 across the frame) say where each shot within that image centres its crop.
- **`CAPTIONS`:** a list of `(trigger phrase, on-screen text, 'hand' | 'pop')`. Each caption pops in on the first word of its trigger phrase.

If `plan.py` stops with `NOT FOUND`, Whisper heard that phrase differently (for example, it split "mid-level"). Check `vo_words.json` and change the anchor phrase to match.

## Delivery notes
- The Google Drive connector only uploads files up to about 7 MB. `upload_drive.sh` uses the Drive API's resumable upload instead, which has no such limit. In a Claude cloud session, save a Drive access token as a network credential for `www.googleapis.com`; the proxy then adds it to each request.
- `chapters.sh` rejoins the chapters and checks that every decoded frame and the audio match the full video, so no part can go missing.

Fonts: Kalam and Anton are from Google Fonts and are under the SIL Open Font License.
