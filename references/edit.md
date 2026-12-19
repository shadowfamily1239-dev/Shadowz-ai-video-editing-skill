# Editing and finishing

Use a fresh output stem. A successful render creates master.mp4, a master.json cut report and, when requested, master.srt. The original project is the editable file. Keep it and all sources. Use the report to find actual start and end frames after overlaps.

## Timeline

Example for a 6.6-second vertical cut with voice, a title and a subtitle cue.

```json
{
  "size": [1080,1920], "fps": 30,
  "shots": [
    {"src":"talk.mp4","in":3.4,"frames":120,"gain":0.87},
    {"src":"insert.mov","frames":90,"speed":1.2,"overlap":12,"join":"fade","gain":0}
  ],
  "layers": [{"src":"title.png","at":8,"frames":68,"x":80,"y":240,"width":920,"fade":5}],
  "audio": [{"src":"line.wav","at":108,"gain":0.8},{"src":"bed.wav","frames":198,"gain":0.12,"fade":12}],
  "captions": [[108,176,"Watch the indicator change."]]
}
```

Use matching real media and align captions to the actual words. All paths are relative to the project file unless absolute. Uppercase/lowercase matters. Only **in** is in source seconds. All other timing uses integer output frames. Frame zero is the beginning. Ends are exclusive.

| Field | Meaning |
|---|---|
| size, fps, shots | Required even width and height, positive integer fps, ordered nonempty list |
| shot src, frames | Required movie or static PNG/JPEG/BMP/WebP and output duration. Needs frames × speed ÷ fps seconds of source after in |
| fit | cover crops centrally, contain adds black bars. For subject tracking pre-reframe the source |
| speed, gain | 0.5–2× with audio tempo correction, linear amplitude 0–5. Both default to 1. Set gain 0 for silent plates |
| contrast, saturation, brightness | Defaults 1, 1, 0. Ranges 0.1–3, 0–3, −1–1. Simple SDR adjustments |
| overlap, join | Incoming overlap in frames, subtracted from total. Zero cuts. Positive defaults to fade. Also wipeleft, slideright, circleopen, dissolve or smoothup. Sound crossfades. Leave clean frames on both sides |
| layers | List in paint order. Required src, at and frames. Optional in, width in pixels, x and y from upper left, fade length on each end. Audio ignored. A PNG can carry titles, watermarks or masks already applied to graphics |
| audio | List of additional stems. Required src. Optional in, at (default 0), frames (defaults to available timeline), gain and fade. Short tracks end naturally. Use explicit length for a fade before the stem ends |
| captions | Ordered [start, end, text] cues. No overlaps. Writes UTF-8 SRT, no burn-in by default |

**Conform.** Use aligned, square-pixel sources with one primary video and audio stream. Extract the wanted streams first for complex recordings. Convert smartphone variable rate footage to the target rate and verify lip sync at both ends. Keep camera originals. A hard cut uses no overlap. Three shots of 72, 108 and 90 frames with overlaps 12 and 6 give 252 frames, 8.4 seconds at 30 fps.

**Dialogue edits.** Mute picture clips. For an interview cut at frame 120, start the next voice at 108 for a 12-frame J-cut, or let the previous voice run through 132 for an L-cut. Set source in independently for each stem. Cover a jump cut with a relevant insert. Add room tone in gaps. Set music lower under speech using separate trimmed regions or pre-mix a continuous ducked bed.

## Finishing recipes

Run on copies in a working folder. Substitute real filenames, rates, colors, sample ranges and targets. Each command creates a new file.

```sh
ffprobe -v error -show_format -show_streams -of json source.mov
ffmpeg -n -i source.mov -map 0:v:0 -map '0:a:0?' -vf fps=30 -c:v prores_ks -profile:v 3 -c:a pcm_s24le -ar 48000 conform.mov
ffmpeg -n -i green.mov -vf "format=yuva444p,chromakey=0x00ff00:0.12:0.06" -an -c:v prores_ks -profile:v 4 -pix_fmt yuva444p10le keyed.mov
ffmpeg -n -i master.mp4 -vf "subtitles=master.srt:force_style='FontSize=20,Outline=2,MarginV=36'" -c:v libx264 -crf 16 -c:a copy captioned.mp4
ffmpeg -n -i master.mp4 -i master.srt -map 0:v -map 0:a -map 1:s -c:v copy -c:a copy -c:s mov_text selectable.mp4
ffmpeg -n -ss 2.8 -i master.mp4 -frames:v 1 -vf "scale=320:-2,tile=5x3" transition.png
```

**Compositing.** Sample screen color from the source and tune similarity and softness on a difficult edge. Inspect alpha with alphaextract. Use a garbage matte, despill and matched grain if needed. For a moving screen replacement track four corners on the undistorted plate, check solves across blurred frames, apply perspective, restore foreground occlusions, motion blur and lens distortion. Bake this in Blender or EffectCraft before assembly. Inspect reflections and check both sides of each cut.

**Sound.** The assembler sums levels and limits peaks. Measure the finished encode. Use the platform target. For a web preview a starting point is −16 LUFS integrated with true peaks below −1 dBTP. A quiet intentional passage can stay quiet. For strict delivery run loudnorm twice and remeasure AAC.

```sh
ffmpeg -i master.mp4 -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null -
```

For the second run use the first report's input_i, input_tp, input_lra, input_thresh and target_offset as measured_I, measured_TP, measured_LRA, measured_thresh and offset respectively. Add linear=true to the same loudnorm filter. Encode with -ar 48000 -c:a aac -b:a 192k -c:v copy. Check the resulting integrated loudness and peak in review.py's decode.log. Listen on headphones and a phone when available.

**QC and revisions.** At each transition examine the final clean outgoing frame, overlap midpoint and first clean incoming frame. Confirm no repeated flash frames or audio pops. Check overlay start and end against the report. For captions read at normal speed with sound off. Keep to two lines and avoid covering faces, controls or key values. For vertical variants recompose type and moving subjects independently. Save a new project version and annotate changed frame ranges.
