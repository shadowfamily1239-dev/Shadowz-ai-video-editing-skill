"""Exercise speech layout without a model, network or copyrighted fixtures."""

import sys
import unittest
from pathlib import Path

from test_edit import Edit as _Base

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from captions import parse_srt
from ingest import group
from titles import Titles


class Typography(unittest.TestCase):
    def setUp(self):
        self.p = {
            "size": [720, 1280],
            "fps": 30,
            "subtitles": {
                "style": "focus",
                "cues": [
                    {"at": 0, "end": 45, "words": [[0, 20, "You"], [20, 42, "decide."]]}
                ],
            },
        }

    def layout(self):
        return Titles(self.p, 60, Path.cwd())

    def test_avoid(self):
        self.p["protect"] = [{"at": 0, "end": 45, "box": [0, 0.6, 1, 1]}]
        titles = self.layout()
        self.assertEqual(titles.layout[0]["position"], "top")
        self.assertNotEqual(
            titles.draw(3, titles.events), titles.draw(23, titles.events)
        )
        self.p["protect"][0]["box"] = [0, 0, 1, 1]
        with self.assertRaisesRegex(ValueError, "blocked"):
            self.layout()

    def test_srt(self):
        sample = "1\n00:00:00,500 --> 00:00:01,500\nFirst\nline"
        self.assertEqual(
            parse_srt(sample, 30, 60), [{"at": 15, "end": 45, "text": "First line"}]
        )
        with self.assertRaises(ValueError):
            parse_srt(sample + "\n\n" + sample, 30, 60)

    def test_bad_timing(self):
        self.p["subtitles"]["cues"][0]["words"][1][0] = 19
        with self.assertRaisesRegex(ValueError, "word timing"):
            self.layout()

    def test_group(self):
        words = [
            {"start": a, "end": b, "text": t}
            for a, b, t in [
                (0, 0.01, "T"),
                (0.01, 0.3, "-minus"),
                (0.3, 0.85, "five."),
                (1.1, 1.55, "Go!"),
            ]
        ]
        cues = group(words, 30, 60)
        self.assertEqual(cues[0]["words"][0][2], "T-minus")
        self.assertEqual(len(cues), 2)
        self.assertLessEqual(cues[0]["end"], cues[1]["at"])

    def test_reject_overflow(self):
        self.p["subtitles"]["cues"][0]["words"][0][2] = "huge" * 30
        with self.assertRaisesRegex(ValueError, "Split caption"):
            self.layout()


class Effects(unittest.TestCase):
    setUp = _Base.setUp
    render = _Base.render

    def test_motion_mix(self):
        self.edit.pop("captions")
        self.edit["shots"][0]["camera"] = {
            "from": [1, 0.5, 0.5],
            "to": [1.16, 0.3, 0.4],
        }
        self.edit["audio"][0]["duck"] = True
        self.edit["subtitles"] = {
            "style": "editorial",
            "cues": [{"at": 1, "end": 51, "text": "Keep moving."}],
        }
        self.edit["graphics"] = [
            {"at": 1, "end": 30, "kind": "lower", "text": "Ava", "label": "Host"},
            {
                "at": 31,
                "end": 60,
                "kind": "callout",
                "text": "Look",
                "target": [0.6, 0.5],
            },
            {"at": 0, "end": 84, "kind": "progress", "y": 0.93},
        ]
        report = self.render()
        self.assertEqual(report["frames"], 84)
        self.assertIn("Keep moving.", self.out.with_suffix(".srt").read_text())


del _Base
