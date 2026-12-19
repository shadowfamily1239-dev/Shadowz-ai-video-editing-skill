"""Inspect one source and create an editable project, optionally timing speech locally."""

import argparse
import json
import os
import re
import subprocess as sp
from fractions import Fraction
from pathlib import Path

from studio import check, probe


def speech(file, model, language):
    from faster_whisper import WhisperModel

    engine = WhisperModel(
        str(model), device="cpu", compute_type="int8", local_files_only=True
    )
    import numpy as np

    raw = sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(file),
            "-map",
            "0:a:0",
            "-ar",
            "16000",
            "-ac",
            "1",
            "-f",
            "f32le",
            "-",
        ]
    )
    segments, info = engine.transcribe(
        np.frombuffer(raw, dtype="<f4").copy(),
        language=language,
        word_timestamps=True,
        vad_filter=True,
        condition_on_previous_text=False,
    )
    words = []
    for segment in segments:
        for w in segment.words or []:
            if w.word.strip():
                words.append(
                    {
                        "start": w.start,
                        "end": w.end,
                        "text": w.word.strip(),
                        "confidence": round(w.probability, 3),
                    }
                )
    return words, info.language


def detect(file, audio):
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-nostdin",
        "-i",
        str(file),
        "-vf",
        r"scale=320:-2,select=gt(scene\,0.32),showinfo",
    ]
    if audio:
        cmd += ["-af", "silencedetect=noise=-38dB:d=0.45"]
    log = sp.run(
        cmd + ["-f", "null", "-"], stderr=sp.PIPE, text=True, check=True
    ).stderr
    return {
        key: [float(x) for x in re.findall(pattern, log)]
        for key, pattern in [
            ("possible_cuts", r"pts_time:\s*([0-9.]+)"),
            ("silence_starts", r"silence_start: ([0-9.]+)"),
            ("silence_ends", r"silence_end: ([0-9.]+)"),
        ]
    }


def group(words, fps, end, portrait=False):
    """Keep actual word times. Split on pauses, punctuation and line budgets."""
    cues = []
    batch = []
    for word in words:
        a = max(0, round(word["start"] * fps))
        b = min(end, max(a + 1, round(word["end"] * fps)))
        text = word["text"].strip()
        if not text or a >= end:
            continue
        if batch and (a == batch[-1][0] or text.startswith("-")):
            batch[-1][2] += ("" if text.startswith("-") else " ") + text
            batch[-1][1] = max(batch[-1][1], b)
            continue
        if (
            batch
            and a > batch[-1][0]
            and (
                a - batch[-1][1] > 0.40 * fps
                or batch[-1][2].endswith((".", "?", "!", "。", "！", "？"))
                or (len(batch) >= 3 and batch[-1][2].endswith((",", ";", ":")))
                or len(batch) >= (5 if portrait else 9)
                or b - batch[0][0] > fps * 3.8
                or len(" ".join(x[2] for x in batch)) + len(text)
                > (32 if portrait else 58)
            )
        ):
            cues.append(batch)
            batch = []
        batch.append([a, b, text])
    if batch:
        cues.append(batch)
    result = []
    for i, chunk in enumerate(cues):
        next_start = cues[i + 1][0][0] if i + 1 < len(cues) else end
        for j, token in enumerate(chunk):
            if j and token[0] <= chunk[j - 1][0]:
                raise ValueError(
                    "Two word starts share a frame. Correct transcript timing or merge tokens."
                )
            token[1] = min(
                token[1], chunk[j + 1][0] if j + 1 < len(chunk) else next_start
            )
        start = chunk[0][0]
        stop = min(
            next_start, max(chunk[-1][1] + round(0.12 * fps), start + round(0.85 * fps))
        )
        result.append({"at": start, "end": stop, "words": chunk})
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--scan", action="store_true")
    cli.add_argument(
        "--model", type=Path, help="Local CTranslate2 Whisper model directory"
    )
    cli.add_argument("--language")
    cli.add_argument("--fps", type=int)
    cli.add_argument("--size", type=int, nargs=2)
    cli.add_argument(
        "--style", choices=["clean", "focus", "editorial"], default="clean"
    )
    opt = cli.parse_args()
    file = opt.source.resolve()
    info = probe(file)
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    audio = any(s["codec_type"] == "audio" for s in info["streams"])
    w, h = video["width"], video["height"]
    if any(
        abs(s.get("rotation", 0)) % 180 == 90 for s in video.get("side_data_list", [])
    ):
        w, h = h, w
    w, h = opt.size or [w - w % 2, h - h % 2]
    fps = opt.fps or round(Fraction(video["avg_frame_rate"]))
    check(fps > 0, "Supply a positive integer frame rate")
    total = round(float(video.get("duration") or info["format"]["duration"]) * fps)
    opt.folder.mkdir(parents=True, exist_ok=False)

    def save(name, data):
        (opt.folder / name).write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf8"
        )

    save("source.json", info)
    project = {
        "size": [w, h],
        "fps": fps,
        "shots": [{"src": os.path.relpath(file, opt.folder), "frames": total}],
    }
    save("project.json", project)
    if opt.scan:
        save("markers.json", detect(file, audio))
    if opt.model:
        check(audio, "Source has no audio")
        check(opt.model.is_dir(), "Provide a local model directory")
        words, language = speech(file, opt.model, opt.language)
        save("transcript.json", {"language": language, "words": words})
        check(words, "No speech detected. Check the audio and language.")
        project["subtitles"] = {
            "style": opt.style,
            "cues": group(words, fps, total, h > w),
        }
        save("project.json", project)
    print(opt.folder / "project.json")


if __name__ == "__main__":
    main()
