"""Edit an archival launch excerpt. See references/launch.md for the specific source."""

import json
import math
import subprocess as sp
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

source = Path(sys.argv[1]).resolve()
dest = Path(sys.argv[2]).resolve()
dest.mkdir(parents=True, exist_ok=False)


def run(*args):
    sp.run(["ffmpeg", "-nostdin", "-v", "error", "-n", *map(str, args)], check=True)


# Keep the recording continuous. Replace the last four seconds of camera coverage
# with a later ascent cutaway from the same film. Indicate this on screen.
run(
    "-ss",
    29,
    "-i",
    source,
    "-t",
    18,
    "-af",
    "highpass=f=75,lowpass=f=7200,loudnorm=I=-16:TP=-2:LRA=10,afade=out:st=17.3:d=0.7",
    "-ar",
    48000,
    "-ac",
    1,
    dest / "radio.wav",
)
for start, length, name in [(29, 14, "pad"), (56, 4, "ascent")]:
    run(
        "-ss",
        start,
        "-i",
        source,
        "-t",
        length,
        "-vf",
        "fps=30,crop=860:614,scale=824:588,pad=1280:720:422:28:color=0x0d151d",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        13,
        dest / (name + ".mp4"),
    )

with wave.open(str(dest / "radio.wav")) as wav:
    levels = []
    for n in range(540):
        block = memoryview(wav.readframes(1600)).cast("h")
        levels.append(min(1, (max(map(abs, block), default=0) / 24000) ** 0.7))
bg = "#0d151d"
paper = "#f5efdf"
sun = "#ff7848"
steel = "#8ca2af"


def font(s, weight="Mono"):
    return ImageFont.truetype("DejaVuSans" + weight + ".ttf", s)


small = font(16)
big = font(51, "-Bold")
digits = font(107, "-Bold")
data = font(18)
events = [
    (0, "T−"),
    (75, "06"),
    (101, "05"),
    (129, "04"),
    (155, "03"),
    (187, "02"),
    (217, "01"),
    (250, "00"),
    (332, "↑"),
]
base = Image.new("RGBA", (1280, 720))
d = ImageDraw.Draw(base)
d.rectangle((0, 0, 418, 719), fill=bg)
d.text((44, 49), "16  JUL  1969    /    39A", font=small, fill=sun)
d.text((39, 81), "APOLLO 11", font=big, fill=paper)
d.line((44, 166, 374, 166), fill=steel)
d.text((44, 531), "LAUNCH  AUDIO", font=small, fill=steel)
d.text((44, 668), "NASA  /  KSC", font=small, fill=steel)
cx, cy = 209, 344
for k in range(60):
    a = k * math.pi / 30

    def polar(r, a=a):
        return (cx + math.sin(a) * r, cy - math.cos(a) * r)

    d.line(
        (polar(136), polar(121 if k % 5 == 0 else 130)),
        fill=paper if k % 5 == 0 else steel,
        width=2,
    )
d.ellipse((cx - 109, cy - 109, cx + 109, cy + 109), outline="#394956", width=1)
with sp.Popen(
    [
        "ffmpeg",
        "-v",
        "error",
        "-n",
        "-f",
        "rawvideo",
        "-s",
        "1280x720",
        "-r",
        "30",
        "-pix_fmt",
        "rgba",
        "-i",
        "-",
        "-c:v",
        "qtrle",
        str(dest / "clock.mov"),
    ],
    stdin=sp.PIPE,
) as enc:
    for n in range(540):
        im = base.copy()
        d = ImageDraw.Draw(im)
        start, label = next(e for e in reversed(events) if n >= e[0])
        z = 1 - min(1, (n - start) / 7)
        d.text(
            (cx, cy - 14 + int(10 * z * z)),
            label,
            font=digits,
            fill=paper if n < 250 else sun,
            anchor="mm",
        )
        state = (
            "IGNITION"
            if n < 75
            else "COUNTDOWN"
            if n < 250
            else "ENGINES"
            if n < 332
            else "LIFTOFF"
        )
        d.text((cx, cy + 62), state, font=data, fill=sun, anchor="mm")
        d.arc(
            (cx - 146, cy - 146, cx + 146, cy + 146),
            -90,
            -90 + 360 * min(1, n / 250),
            fill=sun,
            width=5,
        )
        for k in range(66):
            x = 44 + 5 * k
            i = n + k - 33
            half = round(1 + 29 * (levels[i] if 0 <= i < len(levels) else 0))
            d.line(
                (x, 586 - half, x, 586 + half), fill=sun if i <= n else steel, width=3
            )
        if n >= 420:
            d.rectangle((422, 28, 655, 66), fill=bg)
            d.text((436, 37), "ASCENT  /  LATER", font=small, fill=paper)
        enc.stdin.write(im.tobytes())
if enc.returncode:
    raise SystemExit("Clock render failed")

cues = []


def cue(end, *items):
    words = [
        [start, items[i + 1][0] if i + 1 < len(items) else end, text]
        for i, (start, text) in enumerate(items)
    ]
    cues.append({"at": words[0][0], "end": end, "words": words})


cue(61, (4, "Ignition"), (26, "sequence"), (42, "start."))
cue(153, (75, "Six,"), (101, "five,"), (129, "four,"))
cue(245, (155, "three,"), (187, "two,"), (217, "one,"))
cue(311, (250, "zero."), (273, "All"), (279, "engine"), (289, "running."))
cue(359, (332, "Liftoff!"))
cue(399, (359, "We"), (364, "have"), (369, "a"), (371, "liftoff,"))
cue(457, (399, "32"), (419, "minutes"), (429, "past"), (437, "the"), (440, "hour."))
cue(525, (464, "Liftoff"), (478, "on"), (485, "Apollo"), (496, "11."))
project = {
    "size": [1280, 720],
    "fps": 30,
    "shots": [
        {"src": "pad.mp4", "frames": 32},
        {"src": "pad.mp4", "in": 1.1, "frames": 212, "speed": 0.82},
        {"src": "pad.mp4", "in": 7.9, "frames": 176},
        {"src": "ascent.mp4", "frames": 120},
    ],
    "layers": [{"at": 0, "frames": 540, "src": "clock.mov"}],
    "graphics": [
        {"kind": "progress", "at": 0, "end": 540, "x": 0.33, "y": 0.865, "width": 0.644}
    ],
    "theme": {"panel": bg, "accent": "#ff986c", "ink": paper},
    "audio": [{"src": "radio.wav", "gain": 1.74}],
    "subtitles": {"style": "focus", "size": 0.046, "cues": cues},
}
# Center the caption channel below the picture.
project["subtitles"].update(center=0.65, baseline=0.966)
(dest / "project.json").write_text(json.dumps(project, indent=2))
