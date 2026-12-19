# Optional source examples

Run from the repository root. The main workflow edits existing footage. These are independent examples for learning the timeline and specialist rendering options.

## Reproduce the sample renders

Use isolated Python environments for optional packages. Instructions below use a POSIX shell. On Windows use a matching Python executable and native file-copy commands.

### Flux · motion design and audio

Install DejaVu Sans Bold and DejaVu Sans Mono in a font location Pillow can find. The generator draws a rotating 3D parametric knot, creates three alpha title cards and synthesizes an original stereo score. It writes an editable nine-second project.

```sh
python -m pip install numpy Pillow
mkdir work
python examples/flux.py work/demo
python scripts/studio.py work/demo/project.json work/Flux.mp4
python scripts/review.py work/Flux.mp4 work/flux-qc --at 1 3.8 7
```

### Waves · HTML, voice and captions

The browser capture tool expects a trusted self-contained local folder. It maps local files into a Playwright page and blocks external HTTP requests. It is not a security sandbox. Provide an async or synchronous window.draw(frame,fps) that produces the exact requested frame. The capture is silent. Use the separate audio layer for sound. The voice example needs FFmpeg's optional flite filter with the slt voice. It produces scratch narration and measures each line.

```sh
python -m pip install playwright
python -m playwright install chromium
python scripts/capture.py examples/wave.html work/Waves.mp4 --frames 180
python examples/voice.py work/Waves.mp4 work/vo
python scripts/studio.py work/vo/project.json work/Narrated.mp4
```

Use --browser /path/to/chromium with an existing compatible browser. For production, substitute cleared narration and adjust cue points to its timing.

### Orbit · Blender and mixed edit

Tested with Blender 4.3.2. Run in a fresh background instance. The script resets that instance, saves a .blend and sets up a 120-frame Cycles loop. The first command renders one preview frame. The next renders the sequence. For a quicker draft, lower resolution percentage and samples. The shared preview uses 50% and 8 samples.

```sh
blender -b --python-exit-code 1 -P examples/orbit.py -f 1 -- work/orbit
blender -b work/orbit/orbit.blend -a
ffmpeg -n -framerate 30 -start_number 1 -i work/orbit/ring_%04d.png -c:v libx264 -crf 16 -pix_fmt yuv420p work/Orbit.mp4
cp examples/edit.json work/edit.json
python scripts/studio.py work/edit.json work/Composite.mp4
```

The last two lines combine the Flux assets with Orbit. The two overlaps yield exactly 252 frames. For only the 3D film stop after Orbit.mp4.
