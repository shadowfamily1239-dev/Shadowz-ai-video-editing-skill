"""Attach a final-timeline SRT or corrected Whisper transcript to a project copy."""

import argparse
import json
import re
from pathlib import Path

from ingest import group
from studio import check


def parse_srt(text, fps, total):
    def timecode(raw):
        m = re.fullmatch(r"(\d+):([0-5]\d):([0-5]\d)[,.](\d{3})", raw.strip())
        check(m, f"Bad SRT time {raw}")
        h, m, s, ms = map(int, m.groups())
        return round((3600 * h + 60 * m + s + ms / 1000) * fps)

    cues = []
    last = 0
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.splitlines()
        if lines and lines[0].strip().isdigit():
            lines.pop(0)
        check(len(lines) >= 2 and "-->" in lines[0], "Expected plain SRT cue")
        a, b = map(timecode, lines[0].split("-->"))
        words = " ".join(" ".join(lines[1:]).split())
        check(
            last <= a < b <= total and words,
            f"Overlap, empty text or out of bounds at {a}",
        )
        check(
            not re.search(r"</?[a-zA-Z][^>]*>", words),
            "Remove inline markup before import",
        )
        cues.append({"at": a, "end": b, "text": words})
        last = b
    return cues


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("project", type=Path)
    cli.add_argument("timing", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument(
        "--style", choices=["clean", "editorial", "focus"], default="clean"
    )
    opt = cli.parse_args()
    check(
        opt.output.resolve().parent == opt.project.resolve().parent,
        "Keep the new file next to the project to preserve paths",
    )
    p = json.loads(opt.project.read_text(encoding="utf8"))
    total = sum(s["frames"] - s.get("overlap", 0) for s in p["shots"])
    data = opt.timing.read_text(encoding="utf-8-sig")
    if opt.timing.suffix.lower() == ".srt":
        check(
            opt.style != "focus", "SRT has no word timing. Choose clean or editorial."
        )
        cues = parse_srt(data, p["fps"], total)
    else:
        words = json.loads(data)["words"]
        check(
            all(0 <= w["start"] <= w["end"] <= total / p["fps"] + 0.02 for w in words),
            "Use a transcript aligned to this final edit",
        )
        cues = group(words, p["fps"], total, p["size"][1] > p["size"][0])
    check(cues, "No captions")
    p.pop("captions", None)
    p.setdefault("subtitles", {}).update(style=opt.style, cues=cues)
    with opt.output.open("x", encoding="utf8") as dest:
        json.dump(p, dest, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
