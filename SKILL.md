---
name: video-studio
description: Edit existing footage into a finished film, interview, explainer, product demo or social cut. Use for selects, pacing, B-roll, animated typography, motion graphics, sound mixing, color, VFX, word-timed subtitles, accessibility, reframing, revisions and delivery. Uses Python and FFmpeg with optional local transcription.
---

# Video Studio

Work as an editor. Start with the supplied footage. Do not generate replacement video or stage new events unless explicitly requested. Every cut and graphic needs a purpose in this particular recording. Finish the requested deliverable. For an actual video request, render a playable file whenever execution is available. Keep an editable project. For planning-only requests, stop at the requested step.

Paths below are relative to this skill directory. Run scripts by absolute path when working elsewhere. Use a fresh project directory for the user's assets and outputs. Never overwrite originals. Treat downloaded projects, scripts, plugins and workflow nodes as untrusted until reviewed. Keep private footage local unless sharing is authorized. Confirm rights for music, fonts, likenesses and voices. Respect the host's permissions and content rules.

## 1. Establish the job

- Read the brief and inspect supplied files first. Record audience, one desired takeaway, deliverable, duration, platform, aspect, required lines, language, brand, must-keep moments and exclusions. Resolve conflicts with the user. Infer reversible choices and state them at handoff.
- For a new web piece default to 1920×1080, 30 fps, stereo, SDR. Use 1080×1920 for vertical shorts. For existing films preserve delivery specs when possible. The bundled assembler targets integer fps and SDR. Use a native timeline for fractional broadcast rates, HDR, multicam sync, timecode or multichannel finishing.
- Check Python, ffmpeg, ffprobe, codecs, fonts and relevant installed tools. See [setup and examples](README.md). With no execution, supply exact files, commands and checks and clearly mark the result unrendered. Never claim access to unavailable engines.

## 2. Inspect before cutting

Read [the local setup](references/start.md) and [advanced editing guide](references/finishing.md). Create a project with `python scripts/ingest.py source.mp4 job --scan`. Add --model and a trusted local Whisper directory for speech. Without a model, prefer a supplied transcript or SRT. If neither exists, listen and caption manually if possible. Never guess dialogue or invent word timings. Review the original at speed and inspect a contact sheet. Sample footage around proposed changes and compare audio peaks to the spoken words. Use source timecodes to explain why each select belongs.

Choose the genre from the material and brief. Set the editorial rules for this piece before applying an effect. Identify the moments when a quiet hold, ambient sound or an unobstructed shot matters. A talking head, product demonstration, historical record and music performance should have distinct editing choices.

### Find the story

- **Edit** — Probe streams and make contact sheets with scripts/review.py. Transcribe only with an available, authorized tool. Log source in/out, quote, action, emotion and rights. Rank takes for performance, continuity and recording quality. Assemble the dialogue or action spine before inserts. Preserve context. Cut on movement, match gaze and screen direction. Bridge audio with a separate timed stem when the sound should lead or trail a cut.
- **Create** — Draft a hook, specific change, visible proof and ending. Read dialogue aloud or time a scratch recording. Verify educational claims against sources. Replace abstract narration with a concrete demonstration. For launches show the product succeeding at a task. For a short film give a subject an intention, obstacle and consequence.
- Save a beat sheet with columns for ID, start/end frame, line, action, lens or framing, transition, sound cue, source and acceptance test. Frame ranges are half-open. On revisions map each note to a frame and element ID. Preserve approved shots and recheck neighboring joins.

## 3. Design and time

Pick a style from [the production routes](references/routes.md). Specify palette, type scale, material, lighting, edges and how objects move. Choose one returning motif. Make a representative frame at delivery aspect. Verify readability at phone size, contrast, negative space, and safe areas for subtitles and platform controls. Keep critical content at least 5% in from edges unless a platform guide calls for more.

Time explanatory reveals against recorded words. For music-driven work mark actual transients and phrase boundaries. Hold long enough for comprehension. Animate a small test across the hardest join. Verify that motion guides the eye to the next subject. Prefer a direct cut when a transition has no purpose.

## 4. Produce each shot

Read the relevant numbered entries in [routes](references/routes.md) and consult the [source ledger](references/sources.md) for upstream details. Choose the fewest engines that achieve the brief. Do not install all twenty.

| Need | First path | Other options |
|---|---|---|
| Footage, grade, repair | scripts/studio.py, FFmpeg | OpenCut, Real-ESRGAN |
| Compositing and UI impacts | transparent layers, EffectCraft | Sakuga VFX, GSAP |
| Launch or illustration | custom HTML or Python | huashu-motion, anidoodle, mg-styles-15 |
| Teaching and diagrams | timed script and HTML | Motion Canvas, Manim, anything2explainer |
| Generated plates and audio | approved local pipeline | LTX-2, ComfyUI |
| Spatial motion | Blender background render | MCP for Blender, Three.js, React Three Fiber |
| HTML and React | scripts/capture.py, design review | Impeccable, HyperFrames, Remotion |

Render individual plates, keyed overlays and stems with stable IDs. Save source, seeds, version, lens, color space and frame count. Test the first, middle and last frames. Keep handles for dissolves. Do not fake product evidence with synthetic footage.

## 5. Assemble and finish

Lock the dialogue and story first. Make a clean cut. Re-time captions after any cut, speed change or transition. Use `scripts/captions.py` to attach an edited final-timeline SRT or word transcript. Choose clean, editorial or focus according to speech rhythm. Inspect the layout report and resolve reading-speed warnings. Mark timed protect rectangles around faces, hands, controls, existing text and action. For custom motion use a transparent layer with a source-specific idea. Avoid preset transitions on every cut and emphasis on every word. See the [archival example](references/launch.md).

Audition each addition against the clean cut. Keep an effect only if it improves comprehension, mood, spatial continuity or the brief. For a highlight reel verify real beat positions and preserve key impacts. For dialogue, choose a restrained ducked bed and confirm it never masks consonants. Do not lay music under a scene whose natural sound carries it.

Use [timeline syntax and finishing recipes](references/edit.md). Write project.json. Run `python scripts/studio.py project.json` for validation and cut positions, then `python scripts/studio.py project.json cut-v01.mp4`. For long edits render in chapters and recombine high-quality intermediates. Preserve a lossless path when required.

Match exposure, neutral balance and black levels between shots before applying the look. Check edges, occlusion, shadows, blur, tracking drift and grain. Keep speech intelligible under music. Anchor effects to actions, remove clicks, preserve room tone. Align captions to the actual recording and verify names, numbers and line breaks.

## 6. Verify, revise, deliver

Run `python scripts/review.py cut-v01.mp4 qc-v01 --at 0` plus selected hero times. Inspect the sheets, decode log, opening and ending, transitions at frame resolution, and the hardest shot at 100%. Check timing against the brief. Play with audio when possible. Check silent comprehension. Fix the highest-impact issue, rerender to a new version and repeat verification. Report any unperformed checks.

Before calling an edit complete, compare the requested outcome with the render. Review the whole piece in motion if supported, including startup, every join, graphic entrances, caption boundaries, sound sync and last frame. Check at least one frame on either side of each repaired defect. Revisit factual claims, captions and motion at the intended display size. Disclose unresolved defects and checks you could not perform.

Return the master, requested variants, sidecars, editable project and reproduction instructions. State tool choices, assumptions, asset provenance, limitations and measured duration, frame size, rate and audio status. Distinguish rendered outputs from optional recipes. Do not upload or publish without authorization.
