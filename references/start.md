# Getting started with real footage

## Host requirements

The agent needs project file access, a shell and permission to run media tools. It must be able to inspect frames and listen to audio to perform creative review. The skill itself is portable Markdown. Rendering requires the host environment. There is no automatic installation of the external projects listed in the research ledger.

Use Python 3.10–3.12, FFmpeg and ffprobe with libx264, AAC, qtrle, overlay, xfade, sidechaincompress, zoompan, alimiter and ebur128. Install the DejaVu Sans family or provide approved font paths. Tested on Linux with Python 3.12 and FFmpeg 7.1. The standard library covers the basic timeline. Install Pillow for on-screen type. Local transcription additionally needs faster-whisper, NumPy and compatible model files.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
ffmpeg -version
ffprobe -version
python -m unittest discover -s tests -v
```

On Windows use .venv\Scripts\Activate.ps1 and substitute Windows paths. On a different drive, place the working project and source media on the same drive for relative paths.

## Edit a clip

Replace input.mp4 with your recording. Use a fresh job folder. For material with speech, use the next section before rendering.

```sh
python scripts/ingest.py input.mp4 work/interview --scan
python scripts/review.py input.mp4 work/source-check --at 0
python scripts/studio.py work/interview/project.json
```

Open the marker file and contact sheets. Plan the selects. Edit project.json to change trims, order, shots, graphics, sound and captions. Each shot reads a relative or absolute source. Break long programs into chapters. The renderer creates one input per shot or stem, so file descriptors and command length can constrain long projects.

## Local transcription

Use a trusted Whisper model converted to CTranslate2 format. Check its model card and license. Choose a multilingual model for languages other than English. To reproduce the English test setup, download the model once in the activated environment. This command contacts Hugging Face and transfers model files. Ingestion itself uses a local path.

```sh
python -m pip install -r requirements-speech.txt
python -c "from huggingface_hub import snapshot_download; snapshot_download('Systran/faster-whisper-base.en', local_dir='models/whisper', allow_patterns=['config.json','model.bin','tokenizer.json','vocabulary.txt'])"
python scripts/ingest.py input.mp4 work/spoken --scan --model models/whisper --language en --style focus
```

The CPU path extracts the first audio stream at 16 kHz mono in memory. Divide very long recordings into manageable sections. Choose the correct language or omit --language for detection. The model is fallible. Audit the transcript and timings before export. For revised speech use scripts/captions.py to reapply a corrected transcript or plain SRT, as shown in [the advanced guide](finishing.md).

## Export

```sh
python scripts/studio.py work/spoken/project.json
python scripts/studio.py work/spoken/project.json work/spoken/cut-01.mp4
python scripts/review.py work/spoken/cut-01.mp4 work/spoken/check-01 --at 0
```

The first command previews the plan and validates settings without rendering. The second writes a new MP4, report and SRT when captions exist. The last creates review sheets, a probe and audio measurements in decode.log. Pick another output stem for revisions. Inspect the actual render before delivery.

## Troubleshooting

| Symptom | Next check |
|---|---|
| Missing glyphs or font error | Install the intended face or set theme.font and theme.regular. Check script coverage at full resolution. |
| Caption blocked or too long | Inspect timed protect regions, move the cue or graphic, or split text into shorter natural phrases. |
| Unexpected output length | Check VFR, source end trims, stream offsets and overlaps. Conform to CFR and leave handles. |
| H.265, log, HDR or anamorphic footage looks wrong | Convert via an appropriate color-managed pipeline and set square pixels before editing. Preserve the original master. |
| Audio is missing or the wrong language | Inspect streams with ffprobe. Extract the correct track before ingest. |
| Slow render | Test short selects. Use a smaller proxy for timing. Finalize graphics at delivery resolution. A full-length temporary RGBA movie is encoded for graphics. Ensure there is enough scratch space. |
| Speech text appears during silence | Review the actual sound and delete hallucinated words. Check speaker and music tracks separately. |
| Caption drift after a recut | Transcribe the final sound timeline again and replace the old cues. |
