# Case study · Apollo 11 launch edit

**Goal** — Make an 18-second, accessible archival edit that preserves the announcer's cadence. Every visual element derives from the source, a date, a location or the countdown.

**Source** — NASA Kennedy Space Center, [Video – Apollo 11 Pre-Launch and Launch](https://images-assets.nasa.gov/video/KSC-19690716-MH-NAS01-0001-Apollo_11_Launch_President_Johnson_Jack_King_Narration_Press_Site-B_1372/KSC-19690716-MH-NAS01-0001-Apollo_11_Launch_President_Johnson_Jack_King_Narration_Press_Site-B_1372~medium.mp4). The file is external to this repo. Credit NASA/KSC and consult [NASA media usage guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/) for reuse. No endorsement is implied.

## Reproduce

Use Python with Pillow, DejaVu Sans Bold and DejaVu Sans Mono, and FFmpeg with network access for the first step only. Run from the repository root. The time reference depends on the specific medium MP4. If the upstream encode changes, check that the excerpt at 29 seconds begins just before the ignition call. Adjust cuts to the actual file.

```sh
mkdir -p work
ffmpeg -n -sseof -280 -i 'https://images-assets.nasa.gov/video/KSC-19690716-MH-NAS01-0001-Apollo_11_Launch_President_Johnson_Jack_King_Narration_Press_Site-B_1372/KSC-19690716-MH-NAS01-0001-Apollo_11_Launch_President_Johnson_Jack_King_Narration_Press_Site-B_1372~medium.mp4' -t 132 -c copy work/ignition.mp4
python examples/launch.py work/ignition.mp4 work/launch
python scripts/studio.py work/launch/project.json work/Apollo-Edit.mp4
python scripts/review.py work/Apollo-Edit.mp4 work/qc --at 1.05 7 8.14 11.4 14 16.6
```

If working from the separate editable demo archive, extract it and run the last two commands with the paths adjusted to the extracted project. The clock.mov layer is pre-rendered. To change its design, update the Python source and rebuild in a new directory.

## Edit decisions

| Frames | Picture | Reason |
|---|---|---|
| 0–31 | Archival overhead angle | Establish the scale during ignition |
| 32–243 | Launch hardware, 82% speed | Keep the smoke buildup and bypass a broken analog camera change |
| 244–419 | Color footage of exhaust | Pick up after the unstable switch |
| 420–539 | Later ascent angle, labeled on screen | Show the result without implying exact real-time synchronization |

The dial follows the spoken countdown. It is an editorial graphic, not telemetry. The small waveform uses actual per-frame audio peaks. A narrow crop removes pillarboxing and film edges. The new edit retains the archive's grain and changes in color.

The original radio track runs continuously from source seconds 29–47. A high-pass, low-pass, loudness pass and brief end fade precede the final mix. The local transcript omitted “six” and confused “past” with “push”. Check the recording by ear and correct such errors. The example uses reviewed timings, independent of a model download. Match text emphasis and dial changes to those frames. The review encode measured −16.1 LUFS integrated, −5.9 dBTP, 540 frames at 30 fps, 1280×720 H.264 and stereo AAC from a mono archival mix.

## Adapt the approach

Replace the dial with a real diagram, location label or relevant measurement. Use this split composition only when the source leaves room or has archival bars. Keep the image full-frame for expressive close-ups. Match spoken emphasis after locking the sound cut. For an unobstructed master remove the graphics, layers and subtitles and use full-frame original media instead of the padded plates.
