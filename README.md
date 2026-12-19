![Video Studio · Editing](assets/header.svg)

# Shadowz AI Video Editing Skill

**Video Studio · v2.0.0**

An editing skill for AI agents that can work with local files and run Python and FFmpeg. Give the agent footage, an audience and an outcome. It inspects the source, plans a cut, times the captions, builds a motion treatment, mixes sound and renders a reviewable MP4. Keep the editable timeline for revisions.

[Agent instructions](SKILL.md) · [Installation](references/start.md) · [Editing reference](references/edit.md) · [Captions and motion](references/finishing.md) · [Apollo 11 case study](references/launch.md)

## What runs locally

| Stage | Included implementation |
|---|---|
| Source inspection | Stream inventory, possible cut and silence markers, contact sheets, local word transcription and confidence values |
| Picture | Frame-based trims, hard cuts, six overlap transitions, speed with tempo correction, eased pan and zoom, cover or contain, SDR contrast, brightness and saturation |
| Graphics | Timed titles, lower thirds, callout leaders, progress bars, transparent overlays, reusable HTML capture and a custom audio-driven example |
| Subtitles | SRT import and export, sentence grouping, measured two-line wrapping, active-word highlighting, timed blocked areas, placement checks and reading-speed warnings |
| Audio | Production sound, delayed music and effects, gain, fades, automatic ducking, crossfades, limiter and EBU R128 measurement |
| Delivery | H.264/AAC MP4, SRT, JSON shot and subtitle report, decode and duration checks, full-size frames and contact sheets |

The agent still makes the creative decisions. Scene and silence markers are suggestions. Protected areas are specified by the editor. The tool does not recognize faces or automatically solve tracking, rotoscoping or color management. Use a specialist compositor for those shots.

## Install the skill

From your project root, install the skill for Codex with this command.

```sh
git clone https://github.com/shadowfamily1239-dev/Shadowz-ai-video-editing-skill.git .agents/skills/video-studio
```

For Claude Code, use `.claude/skills/video-studio` as the destination. The skill name is `video-studio`.

For other agents with local workspace access, point them to SKILL.md and keep the scripts and references alongside it. Reload skill discovery as needed. A chat-only host can prepare an edit plan but cannot render a local file.

Install Python 3.10–3.12, FFmpeg with ffprobe, and DejaVu Sans. From the repo root, activate a virtual environment, then run the following.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/ingest.py input.mp4 work/cut --scan
```

Inspect the markers and edit work/cut/project.json before rendering. Without changes the initial timeline simply preserves the original sequence. For word timing use [local speech setup](references/start.md#local-transcription). With an existing plain SRT aligned to the cut, try the following.

```sh
python scripts/captions.py work/cut/project.json interview.srt work/cut/titled.json --style editorial
python scripts/studio.py work/cut/titled.json
python scripts/studio.py work/cut/titled.json work/cut/master.mp4
python scripts/review.py work/cut/master.mp4 work/cut/check --at 0
```

Use project.json directly if no captions are needed. A render writes master.mp4 and master.json plus master.srt for captioned jobs. The editable input stays separate. Use a fresh output stem for each revision.

## Example agent requests

**Interview**

> Use video-studio on the interviews in rushes. Make a 45-second vertical cut for viewers new to the topic. Open on the clearest supported quote, keep the speaker's meaning and use relevant B-roll. Protect faces and existing text. Give me a captioned cut, clean cut, SRT, editable timeline and a list of revisions after review.

**Product walkthrough**

> Edit my screen recording into a 30-second demonstration. Show the initial problem, one continuous successful interaction and the resulting state. Reframe around the pointer, animate a callout for the key setting and leave the final result unobstructed. Check the smallest text on a phone-size preview.

**Film**

> Build a scene from the supplied takes. Prioritize performance and eyelines. Let the next line arrive before the reverse shot when it helps. Match exposure and room tone. Deliver a quiet version with separate subtitles and explain the two most consequential cuts.

## A worked edit

The [Apollo 11 example](references/launch.md) uses actual NASA archive footage and radio audio. It reconstructs a damaged camera change, keeps the voice continuous, animates a dial and waveform, and marks a later cutaway. The transcript missed a spoken number. Listening to the audio and correcting the timing was part of the edit. The case study includes reproduction commands, source attribution and a shot-by-shot explanation. No archival media is bundled.

## Project map

| File | Purpose |
|---|---|
| [SKILL.md](SKILL.md) | Portable agent workflow and acceptance checks |
| [scripts/ingest.py](scripts/ingest.py) | Inspect source and start a timeline |
| [scripts/captions.py](scripts/captions.py) | Import a timed transcript or SRT |
| [scripts/titles.py](scripts/titles.py) | Measure, position and draw graphics and captions |
| [scripts/studio.py](scripts/studio.py) | Validate and render the timeline |
| [scripts/review.py](scripts/review.py) | Inspect encoded output and measure loudness |
| [scripts/capture.py](scripts/capture.py) | Capture a trusted deterministic HTML scene |
| [examples](examples) | Editable examples and [optional workflows](references/optional-examples.md) |
| [tests](tests) | Offline regression tests using synthetic fixtures |
| [Research ledger](references/sources.md) | All 20 original sources and reviewed files |
| [Specialist routes](references/routes.md) | External editor, compositor, 3D and restoration handoffs |

## Quality, scope and privacy

Use integer-rate SDR, square pixels, one primary video stream and aligned audio for the included editor. Handle HDR, broadcast timecode, fractional frame-rate preservation, multicam sync and multichannel finishing in a suitable native workflow. Review language-specific typography, accessibility, exposure, sound and transitions before release. Original footage quality, agent capabilities and creative review determine the result.

Keep media, transcripts, private project files, model weights, fonts and secrets outside version control. Use only material you are authorized to edit. The core editor works offline after installation. External engines and model weights have their own licenses and are separate from this repository. This project is distributed under the [MIT License](LICENSE).

## Development

Run the test command above from the root. The GitHub Actions workflow repeats the offline suite on pushes and pull requests. Tests cover vertical mixed media, trims, transitions, audio mixing, camera motion, timed titles, caption placement, SRT parsing and invalid inputs. The speech model and optional creative applications are excluded from CI. See [contributing](CONTRIBUTING.md) for release checks.
