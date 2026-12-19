import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from studio import build, probe


class Edit(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.path = self.folder / "timeline.json"
        self.out = self.folder / "master.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-f",
                "lavfi",
                "-i",
                "testsrc2=s=320x180:r=24:d=4",
                "-f",
                "lavfi",
                "-i",
                "sine=d=4",
                "-c:v",
                "libx264",
                "-c:a",
                "aac",
                str(self.folder / "a clip.mp4"),
            ],
            check=True,
        )
        subprocess.run(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-f",
                "lavfi",
                "-i",
                "color=red:s=80x80",
                "-frames:v",
                "1",
                "-threads",
                "1",
                str(self.folder / "red.png"),
            ],
            check=True,
        )
        self.edit = {
            "size": [180, 320],
            "fps": 30,
            "shots": [
                dict(src="a clip.mp4", frames=30, speed=1.5, **{"in": 0.2}),
                {
                    "src": "red.png",
                    "frames": 30,
                    "fit": "contain",
                    "overlap": 6,
                    "join": "wipeleft",
                },
                {"src": "a clip.mp4", "frames": 30, "saturation": 0, "gain": 0},
            ],
            "layers": [
                {
                    "src": "red.png",
                    "at": 5,
                    "frames": 15,
                    "width": 40,
                    "x": 20,
                    "y": 20,
                    "fade": 2,
                }
            ],
            "audio": [
                {"src": "a clip.mp4", "at": 10, "frames": 30, "gain": 0.2, "fade": 3}
            ],
            "captions": [[0, 30, "One"], [30, 70, "Two"]],
        }

    def render(self):
        self.path.write_text(json.dumps(self.edit))
        return build(self.path, self.out)

    def test_mixed(self):
        report = self.render()
        self.assertEqual(report["shots"][2]["start"], 54)
        self.assertEqual(probe(self.out)["streams"][0]["nb_frames"], "84")
        self.assertIn("00:00:02,333", self.out.with_suffix(".srt").read_text())
        with self.assertRaisesRegex(ValueError, "exists"):
            self.render()

    def test_reject(self):
        self.edit["shots"][1]["overlap"] = 30
        with self.assertRaisesRegex(ValueError, "Transition"):
            self.render()
        self.edit["shots"][1]["overlap"] = 6
        self.edit["captions"][1][0] = 29
        with self.assertRaisesRegex(ValueError, "caption"):
            self.render()
