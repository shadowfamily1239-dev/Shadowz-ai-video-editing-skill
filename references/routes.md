# Production routes

Numbers match the [research ledger](sources.md). Commands assume a reviewed installation of the indicated version, dependencies, appropriate licensing and an authorized workspace. Check local help before running. Package runners can download and execute code. Use pinned local packages and lockfiles. This is an independent guide. The optional projects remain separate.

## Working across tools

Lock frame rate and framing once. For each shot save source, a preview and a delivery plate. Use square pixels, constant cadence, one agreed color transform, stereo 48 kHz WAV for stems and transparent PNG or ProRes 4444 for elements. Convert linear EXR to display space once before the SDR assembler. Keep RGB underneath transparent edges clean. Test premultiplication against white and black. Capture the same frame twice to check reproducibility. Finish on one timeline.

### 1 · OpenCut — editorial decisions

The upstream overview describes a rewrite with headless, API and MCP features on its roadmap. Check the available build first. Use the linked classic editor when appropriate. Import disposable proxies, assemble selects on the main track, place inserts above it and use isolated voice/music tracks. Export a reference cut plus a table of source names and time ranges. Conform from originals using the JSON editor. Never assume a native OpenCut project imports that JSON. If no UI is available, use the table and assembler directly.

### 2 · EffectCraft — tracked graphics and compositing

Save a versioned .ecproj. With MCP inspect get_project and get_comp, retain stable IDs, then list_commands and describe_command before making changes. Create the comp at delivery settings. Group tracked inserts under one transform, keyframe the parent and draw masks above it. In the CLI, after confirming targets in a working copy, a position key can be set with `effectcraft-cli set Main '#1' transform/position '[100,360]' --time 0 main.ecproj --save`. Preview contact, occlusion and release. Queue an alpha PNG sequence or ProRes 4444 and test in the final composite. Lottie needs a separate feature compatibility test.

### 3 · Sakuga VFX — tactile UI

Select a meaningful action, point of contact, force direction and settling pose. Start with a real accessible control. Inspect the upstream starter and shared Spring/core. At 30 fps try 3 frames of squash, a 1-frame contact accent, 5 frames of directional particles and 10 of damped return. Keep the state legible after the burst. Step the clock with look.mjs or redraw the event at fixed frame offsets. Check overflow, touch, keyboard and reduced motion. For video, avoid rapid flashes and preserve the underlying state change in the quiet variant.

### 4 · Real-ESRGAN — restoration

Before editing, inspect compression and motion on a short sample. Deinterlace first if needed. With the upstream Python dependencies and appropriate weights, try `python inference_realesrgan_video.py -i sample.mp4 -n RealESRGAN_x4plus -s 2 -t 256 -o restored`. Check installed flags, tile seams and VRAM. Compare anime footage with an animation-specific model. Inspect hair, letters and texture over consecutive frames. Reduce sharpening or retain the original if details crawl. Keep the original audio and compare timing after restoration. Disclose inferred detail. For documentary evidence prefer conservative scaling.

### 5 · huashu-motion — launch film

Write one promise and one demonstration. Map a licensed track's intro, downbeats, lift and last resolved note. With the upstream OM tools, use `om music`, select an available track with `om music use ID my-film` and inspect `om sound my-film`. Place a close-up before the lift, reveal the actual interaction on it, then hold the result. Make copy, palette and holds editable through composition variables. Add stable data-om-id values and scene labels. Tie revision notes to IDs and time. Without OM use the same cue sheet in the JSON edit.

### 6 · anidoodle — illustration

Set a recognizable silhouette and light direction. Draw large masses first, then contours, then the few details needed for recognition. Animate stroke growth by cumulative path length. Let the final stroke transform into the next scene's first shape. Use deterministic frame functions, seeded imperfections and a returning motif. The upstream tools can emit a named offline piece via `node tools/emit.mjs intro --out out/intro.html` in a prepared project. Use its own renderer or expose the draw hook in a custom scene. Check a still before animating.

### 7 · mg-styles-15 — choose a motion language

The repository provides films, prompts, demos, audio and a rendering harness. Inspect one relevant demo and its source. Use an original composition. Preserve the principle that makes the style recognizable.

| Style | Construction | Common failure to test |
|---|---|---|
| Line boil | Cycle three independently drawn contours on twos | silhouette drifting |
| Isometric | fixed parallel axes, staggered construction | inconsistent perspective |
| Flat vector | silhouettes and shared anchor points | weightless easing |
| Line art | reveal by path length | uneven drawing speed |
| 3D render | area lights and grazing highlights | crushed edges |
| Shape morph | match perimeter direction and vertex count | intersections |
| Sticker explainer | thick cut edge and contact shadow | stickers covering evidence |
| HUD / FUI | link marks to live measurements | decorative false readings |
| Collage | tracked paper texture, hinged cuts | texture sliding |
| Aurora and glass | slow light field, readable opaque type | low contrast |
| Bauhaus | modular grid and geometric counterpoint | monotonous timing |
| Synthwave / VHS | perspective grid and selective analog noise | damaged type |
| Pixel art | integer movement and nearest scaling | subpixel shimmer |
| Liquid | volume-preserving arcs, delayed droplets | random blobs |
| Variety captions | stress words timed to speech | competing simultaneous cues |

Review the whole piece in a half-second contact sheet, a frame strip around its fastest movement and full-size key frames. Identify the weakest shot by time and fix it.

### 8 · Motion Canvas — causal diagrams

In a configured TypeScript project, register a makeScene2D scene. Create nodes with createRef, place the initial diagram, then yield* one change per spoken claim. Use all for concurrent dependencies, sequence for stagger and waitUntil for named audio events. Preview by scrubbing backward. Render with a configured FFmpeg exporter or image sequence. Prevent a diagram from jumping when labels change width.

### 9 · Manim Community — mathematics

Use the Community edition. Define values and units, plot known points, and verify the math numerically. A minimal scene in lesson.py follows.

```python
from manim import Scene, Axes, Create, BLUE

class Square(Scene):
    def construct(self):
        axes = Axes(x_range=[-2, 2, 1], y_range=[0, 4, 1], tips=False)
        graph = axes.plot(lambda x: x*x, x_range=[-2, 2], color=BLUE)
        self.play(Create(axes), run_time=1)
        self.play(Create(graph), run_time=2)
        self.wait(1)
```

Preview with `manim -ql lesson.py Square`, then `manim -qh --fps 30 lesson.py Square`. Check the origin, extrema and text. MathTex requires LaTeX.

### 10 · GSAP — seekable timing

Install GSAP locally and load its reviewed browser bundle. Wait for fonts before measuring layout. Create one paused timeline, put labels on significant changes and animate transforms of children. For the bundled capture tool expose `window.draw = (i, fps) => { tl.seek(i / fps, false) }`. Avoid wall-clock callbacks and unsynchronized CSS transitions. Replace scroll progress with a deterministic mapping. Check a backward seek and the final hold. Review the GSAP Standard License before redistributing the library.

### 11 · anything2explainer — narrated education

The upstream toolkit is PolyForm Noncommercial. Obtain authorization for commercial toolkit use. Our local example is independently implemented. For a full lesson validate scope and audience, build a sourced argument, draft a spoken script, record a voice test, storyboard against sentence timings, animate, caption, assemble and review. Check scope, script, representative scene and final cut against the brief. For each claim identify what the viewer should see change. Align to measured speech, preserve pauses and define chapter points at conceptual boundaries. Use examples/voice.py for English scratch audio. Replace it with approved production narration and re-time before delivery.

### 12 · LTX-2 — synchronized synthetic plates

Check model license separately from code, text encoder terms, hardware and storage. Use matching transformer, audio and video VAEs, upsampler and encoder for a single release. In a prepared checkout inspect `uv run python -m ltx_pipelines.distilled --help`. Start from that release's documented invocation. Specify framing, subject motion, camera, environment, dialogue and audible events in chronological order. Use a fixed seed and release-supported frame count and dimensions. Compare two short candidates for lip sync, identity, contact and temporal stability. Record settings and preserve the selected audio stem. If unavailable, use supplied footage or a designed animation and disclose the substitution.

### 13 · ComfyUI — reproducible graphs

Review graph nodes and custom code before loading. Verify models and disable unauthorized remote API nodes. Export API format, inspect class_type and inputs for actual node IDs, then modify only declared prompt, image, seed and timing fields. With a trusted local server, queue the graph and inspect its results.

```python
import json, urllib.request as http
graph = json.load(open("workflow-api.json", encoding="utf8"))
base = "http://127.0.0.1:8188"
request = http.Request(base+"/prompt", json.dumps({"prompt":graph}).encode(),
                       {"Content-Type":"application/json"})
job = json.load(http.urlopen(request,timeout=20))["prompt_id"]
print(base+"/history/"+job)
```

Check the history URL after completion for status and actual saved outputs. Retain the sanitized graph and model identifiers. Never commit keys. Use the rendered media as a plate.

### 14 · Three.js — camera and materials

Build one scene with a PerspectiveCamera and WebGLRenderer. Set the canvas to export pixels, pixel ratio 1. Load meshes, textures and environment before frame zero. Drive the camera or object from absolute time and call renderer.render(scene,camera) inside window.draw. For animation clips use mixer.setTime. Check near/far clipping, color space, shadow acne and z-fighting. Use a fixed exposure and avoid applying tone mapping twice. Bundle modules locally before capture.

### 15 · React Three Fiber — reusable 3D

Match Fiber and React major versions. Use Canvas with frameloop="never", dpr={1}, then expose the root advance function through a child using useThree. Wait until models have mounted. Set transforms from an absolute frame prop or a ref consumed by useFrame. Advance once per captured frame and wait for paint. Avoid React state updates every tick. If embedding in Remotion, drive the scene from useCurrentFrame and its composition settings. Verify repeated captures at frame 0 and halfway.

### 16 · MCP for Blender — spatial shots

Use the current ahujasid/mcp-for-blender name. Inspect the add-on and server, connect only to a trusted local session, and save a copy before modification. Check the installed tool schemas. Query the scene, set units, block silhouettes, set focal length and lights, animate, then inspect viewport and final render. Code execution in Blender has broad access. Review generated Python first. For an unattended alternative run examples/orbit.py in a fresh background instance as described in the README. Render numbered frames so interrupted work can resume.

### 17 · Impeccable — design review

Specify brand character and density before composing UI. In a prepared installation run `npx impeccable detect --json src/`. Prioritize real hierarchy, contrast, repeated decoration, spacing and type issues. Inspect both the resting layout and transition midpoint. Confirm a viewer can identify the primary action in a two-second glance. Keep accessibility and responsive layout intact for interactive delivery.

### 18 · HyperFrames — HTML compositions

With the reviewed CLI, initialize via `npx hyperframes init my-video`. In that project set the root duration, give timed clips data-start and data-duration in seconds, and use z-index for stacking. Animate child elements. Register the paused timeline under window.__timelines using the composition ID. Run `npx hyperframes check --json`, preview and then `npx hyperframes render`. Ensure the final pose lands before the exclusive end. Use native rendering for native compositions.

### 19 · Remotion — data-driven versions

Review company license requirements. In a pinned Remotion project register a Composition with ID, dimensions, fps and durationInFrames. Type the input props, schedule Sequence ranges and use interpolate or spring with useCurrentFrame. Load assets with staticFile and wait for asynchronous resources. Validate short and long copy variants. Preview with `npx remotion studio` then `npx remotion render src/index.ts Main out.mp4 --props=props.json` using the actual entry point and ID. Keep props alongside each render.

### 20 · FFmpeg — conform, composite and deliver

Use ffprobe to inventory streams. Normalize cadence, pixel dimensions, audio layout and timestamps before joining. The [edit guide](edit.md) covers the bundled implementation, alpha, keying, loudness and exports. Check the installed build and relevant codec terms if distributing binaries. The repo ships no FFmpeg binary.
