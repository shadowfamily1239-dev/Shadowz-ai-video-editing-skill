"""Sample a movie, inspect audio and check decoding. Writes a new review folder."""

import argparse
import json
import subprocess as sp
from pathlib import Path

from studio import probe

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("movie", type=Path)
parser.add_argument("folder", type=Path)
parser.add_argument(
    "--at", type=float, nargs="*", default=[], help="hero times in seconds"
)
p = parser.parse_args()
info = probe(p.movie)
p.folder.mkdir(parents=True, exist_ok=False)
(p.folder / "probe.json").write_text(json.dumps(info, indent=2))
cmd = ["ffmpeg", "-hide_banner", "-nostdin", "-xerror", "-i", str(p.movie)]
if any(s["codec_type"] == "audio" for s in info["streams"]):
    cmd += ["-af", "ebur128=peak=true"]
with (p.folder / "decode.log").open("w") as log:
    sp.run(cmd + ["-f", "null", "-"], stderr=log, check=True)
duration = float(info["format"]["duration"])
interval = min(0.5, duration / 2)
sp.run(
    [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(p.movie),
        "-vf",
        f"fps=1/{interval},scale=320:-2,tile=4x4",
        "-fps_mode",
        "vfr",
        str(p.folder / "sheet-%04d.jpg"),
    ],
    check=True,
)
for i, t in enumerate(p.at):
    if not 0 <= t < duration:
        parser.error("Sample outside movie")
    name = p.folder / f"hero-{i}-{t}.png"
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-ss",
            str(t),
            "-i",
            str(p.movie),
            "-frames:v",
            "1",
            str(name),
        ],
        check=True,
    )
    if not name.exists():
        raise ValueError("No frame at " + str(t))
print("Review sheets and decode.log in", p.folder)
