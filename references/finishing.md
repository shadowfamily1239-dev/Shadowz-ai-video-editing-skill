# Editing existing footage

Read [the timeline specification](edit.md) for required fields, media types and export checks. This guide extends that JSON format. Work in a new folder and keep originals read-only.

## 1. Plan from the material

Run `python scripts/ingest.py source.mov job --scan`. For word timing add `--model /absolute/path/to/local/model --language en`. The scan pass decodes the file and flags visual changes above 0.32 and quiet intervals below −38 dB lasting at least 450 ms. The files are source.json (probe), markers.json (optional seconds), transcript.json (optional seconds with confidence scores), and project.json (editable output frames). Check rotation, stream choice, VFR and color before creating proxies. The importer rounds to an integer output rate. Override it with --fps 30 or specify --size 1080 1920. Protect faces in the reframed output.

Build the first cut from performances. Mark source, in, out, quote, framing and reason for every change. Retain intentional silence and breaths. A scene marker might be a flash. Listen before trimming. Keep the sequence intelligible with music muted. Add an insert only where it supplies evidence, masks an edit or establishes geography.

| Material | Edit strategy | Typography and motion |
|---|---|---|
| Interview or podcast | Keep speaker turns intact. Use an incoming voice under the listener's reaction. Cut on phrases. | One introduction per person, protected face regions, restrained clean subtitles. |
| Short vertical talk | Lead with the best supported sentence. Reframe the eyes and hands. Leave room for app controls. | Short clauses, timed emphasis for important words, no bouncing between frames. |
| Product walkthrough | Establish context, move into the relevant control, show the result, hold for verification. | One precise callout, hide it before the pointer or confirmation appears. |
| Documentary | Preserve chronology and location. Disclose illustrative inserts. Keep atmosphere under cuts. | Quiet editorial captions, source credits, dates only when verified. |
| Sports or music | Mark real transients, anticipate impact and hold the outcome. Preserve screen direction. | Use one graphic system for scores or chapters. Let the strongest action fill the frame. |
| Narrative film | Shape a performance with reaction time, eyeline and sound bridges. | Skip decorative graphics. Provide separate subtitles unless requested on screen. |

## 2. Subtitle workflow

Use speech from the locked edit for timing. If cutting changes duration, do not reuse the source cues unchanged. Render the clean cut without graphics, then transcribe that cut. Reattach the resulting corrected timeline to the original project to avoid encoding the picture twice.

```sh
python scripts/studio.py job/picture.json job/clean.mp4
python scripts/ingest.py job/clean.mp4 job/timed --model models/whisper --language en
python scripts/captions.py job/picture.json job/timed/transcript.json job/titled.json --style focus
python scripts/studio.py job/titled.json
python scripts/studio.py job/titled.json job/final.mp4
```

A reviewed UTF-8 plain SRT for the final timeline can replace transcript.json with --style clean or editorial. Keep the output beside the original project. SRT must be ordered, without overlaps or tags. The importer reflows text. The transcript format is an object with words containing start and end in seconds and text. For example, `{"words":[{"start":0.4,"end":1.2,"text":"Welcome."}]}`.

Correct names, omissions, numbers, negations and speaker changes by ear. Low confidence is a clue, and high confidence is no guarantee. Check the first and last consonants. Prefer short grammatical units. Avoid leaving an article or preposition stranded. Include relevant non-speech cues for accessibility. The layout report flags over 20 characters per second and durations below 750 ms. Adjust by language and audience. Split or retime difficult lines. Verify translated and right-to-left text with a native reader. For complex shaping, bidirectional or unspaced scripts, use a suitable font and proof an entire cue. Prefer manually segmented text and a native subtitle renderer if highlighting changes the reading order.

### Subtitle settings

```json
{
  "theme": {"ink":"#ffffff", "panel":"#101418", "accent":"#ffcf66", "safe":0.075},
  "protect": [{"at":0,"end":90,"box":[0.05,0.57,0.90,0.95]}],
  "subtitles": {
    "style":"focus",
    "position":"auto",
    "size":0.055,
    "cues":[{"at":4,"end":74,"words":[[4,17,"Watch"],[18,28,"the"],[29,63,"signal."]]}]
  }
}
```

Merge these settings into a project of at least 90 frames. Use either subtitles for burned captions plus SRT, or legacy captions for SRT alone. Cues use absolute output frames with exclusive ends. The examples below describe supported behavior.

- clean uses steady bold text. editorial uses regular weight. Both accept text or words. focus changes the color of the active token only and requires measured word times. Avoid it for solemn interviews or rapid overlapping dialogue.
- The default font pair is DejaVu Sans Bold and Regular. Set theme.font and theme.regular to project-relative TTF paths for an approved typeface. Confirm glyphs and font licenses. Colors are RGB. Size is relative to the shorter image dimension.
- The engine measures pixel width, balances up to two lines, permits about 20% shrink and rejects overflow. The optional center controls the horizontal midpoint. baseline controls the lower edge of the bottom box. Both use fractions of the canvas. The vertical default reserves 19% below captions in portrait.
- Mark protected rectangles on final, reframed footage as normalized left, top, right, bottom. Split a moving subject's path into timed regions. Automatic placement checks bottom, top and middle for the full cue against those boxes and built-in graphic rectangles. It cannot see faces by itself, arbitrary overlay artwork or the callout leader. Inspect those manually. An explicit position on a cue overrides the global preference. A blocked placement raises an error.
- For a clean master, omit subtitles and retain the SRT from the captioned pass. Do not show a selectable subtitle by default over identical burned text.

## 3. Reframing and animated graphics

Add to a shot with cover framing to ease into a detail over the shot.

```json
"camera": {"from":[1,0.5,0.5],"to":[1.16,0.72,0.32]}
```

Triples are zoom (1–5), horizontal and vertical fractions of available crop travel (0–1). At 1× there is no travel. The camera operates after center crop or padding. Pre-crop before assembly if a subject is outside that initial field. The renderer interpolates with smoothstep on a 2× working image. Avoid amplifying noise, moving every shot, or making unsupported claims about restored detail.

Add graphics at project level. Test text at actual output dimensions. The same theme controls graphics and captions. Example for 16:9 at 30 fps with at least 240 frames.

```json
"graphics": [
  {"kind":"title","at":0,"end":70,"text":"Heat transfer","label":"CHAPTER 01","x":0.08,"y":0.3},
  {"kind":"lower","at":80,"end":155,"text":"Mira Chen","label":"ENGINEER","x":0.08,"y":0.58},
  {"kind":"callout","at":165,"end":235,"text":"Cold inlet","x":0.12,"y":0.28,"target":[0.56,0.47]},
  {"kind":"progress","at":0,"end":240,"x":0.07,"y":0.95,"width":0.86}
]
```

The engine draws a timed accent rule and eases cards in and out. x and y are top-left frame fractions. Progress uses width as a fraction. Title, lower and callout accept an optional size relative to the shorter dimension. Use a short static callout only if the target is stationary. For moving elements track and render a separate alpha layer. Use examples/launch.py as a pattern for a waveform, editorial sidebar and synchronized dial. For new work derive graphics from the footage or actual data.

## 4. Mix and release

Add `{"src":"music.wav","gain":0.22,"duck":true,"fade":12}` to audio for a bed. The editor groups ducked tracks and compresses them under the combined unducked mix, including camera sound. Starting settings are 0.035 threshold, 5:1 ratio, 18 ms attack, 320 ms release. Isolate dialogue and reduce noisy production audio if the bed pumps. Monitor consonants, room tone, stereo balance and the end cut. Gain is linear. A soundtrack can overwhelm speech even when peaks are limited.

Use scripts/review.py to decode and measure. Inspect the final report, frame sheets, full-size details and transition strips. Record defects as time, observed issue, specific change and verification. Check footage with and without audio. Compare the final loudness to the intended platform. Test at mobile size. The render report and SRT share the output stem. Only the original project file can reproduce the edit.
