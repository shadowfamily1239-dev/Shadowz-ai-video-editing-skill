"""Pixel-measured typography, reviewable subtitle decisions and timed motion graphics."""

import subprocess
from functools import lru_cache

from PIL import Image, ImageColor, ImageDraw, ImageFont


def require(test, msg):
    if not test:
        raise ValueError(msg)


def fields(obj, names):
    unknown = set(obj) - set(names.split())
    require(not unknown, f"Unknown title settings {unknown}")


def ease(u):
    u = max(0, min(1, u))
    return u * u * (3 - 2 * u)


def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


@lru_cache(maxsize=100)
def font(name, size):
    return ImageFont.truetype(name, size)


def wrap(tokens, face, budget):
    def width(row):
        return face.getlength(" ".join(row))

    if width(tokens) <= budget:
        return [tokens]
    choices = []
    for i in range(1, len(tokens)):
        a, b = tokens[:i], tokens[i:]
        aw, bw = width(a), width(b)
        if max(aw, bw) <= budget:
            penalty = abs(aw - bw)
            if a[-1].lower() in {"a", "the", "to", "of", "in", "an", "and"}:
                penalty += budget / 3
            if a[-1].endswith((",", "?", "!", ".")):
                penalty -= budget / 5
            choices.append((penalty, i))
    if choices:
        i = min(choices)[1]
        return [tokens[:i], tokens[i:]]
    return []


class Titles:
    def __init__(self, p, total, root):
        self.w, self.h = w, h = p["size"]
        self.fps = f = p["fps"]
        self.total = total
        self.events = []
        self.captions = []
        self.notes = []
        self.boxes = []
        self.layout = []
        theme = p.get("theme", {})
        fields(theme, "font regular accent ink panel safe")
        self.accent = ImageColor.getrgb(theme.get("accent", "#ffd25b"))
        self.ink = ImageColor.getrgb(theme.get("ink", "#ffffff"))
        self.panel = ImageColor.getrgb(theme.get("panel", "#0b1019"))
        require(
            all(len(c) == 3 for c in [self.ink, self.panel, self.accent]),
            "Use RGB colors",
        )
        self.safe = margin = theme.get("safe", 0.075)
        require(0.025 <= margin < 0.25, "Check safe margin")

        def face(key, default):
            return str((root / theme[key]).resolve()) if key in theme else default

        self.bold = face("font", "DejaVuSans-Bold.ttf")
        self.regular = face("regular", "DejaVuSans.ttf")
        scale = min(w, h)
        for zone in p.get("protect", []):
            fields(zone, "at end box")
            self.timing(zone["at"], zone["end"])
            x, y, r, b = zone["box"]
            require(0 <= x < r <= 1 and 0 <= y < b <= 1, "Invalid protected region")
            self.boxes.append((zone["at"], zone["end"], (x * w, y * h, r * w, b * h)))
        for g in p.get("graphics", []):
            fields(g, "kind at end text label x y size width target")
            kind = g["kind"]
            require(
                kind in {"title", "lower", "callout", "progress"}, "Unknown graphic"
            )
            a, b = g["at"], g["end"]
            self.timing(a, b)
            x, y = round(g.get("x", margin) * w), round(g.get("y", 0.15) * h)
            if kind == "progress":
                length = round(g.get("width", 1 - 2 * margin) * w)
                box = (x, y, x + length, y + max(2, round(0.005 * scale)))
                event = (kind, box)
            else:
                text = g["text"]
                require(
                    text.strip() and "\n" not in text, "Use single-line graphic text"
                )
                size = round(
                    scale
                    * g.get(
                        "size", {"title": 0.112, "lower": 0.056, "callout": 0.04}[kind]
                    )
                )
                require(6 <= size <= scale, "Check title size")
                face1 = font(self.bold, size)
                face2 = font(self.regular, max(8, round(size * 0.48)))
                label = g.get("label", "")
                pad = round(size * 0.38)
                tw = max(face1.getlength(text), face2.getlength(label))
                box = (
                    x,
                    y,
                    x + round(tw) + 2 * pad,
                    y + round(size * (2.65 if label else 2)),
                )
                target = None
                if kind == "callout":
                    tx, ty = g["target"]
                    require(0 <= tx <= 1 and 0 <= ty <= 1, "Target outside picture")
                    target = (round(tx * w), round(ty * h))
                event = (kind, box, face1, face2, text, label, pad, target)
            require(
                0 <= x < box[2] <= w and 0 <= y < box[3] <= h,
                f"Graphic outside picture at frame {a}",
            )
            self.boxes.append((a, b, box))
            self.events.append((a, b, event))
        sub = p.get("subtitles", {})
        fields(sub, "style cues position size center baseline")
        center = sub.get("center", 0.5)
        baseline = sub.get("baseline", 1 - max(margin, 0.19 if h > w else 0.095))
        require(
            margin < center < 1 - margin and 0 < baseline <= 1,
            "Check subtitle center and baseline",
        )
        self.style = style = sub.get("style", "clean")
        require(style in {"clean", "focus", "editorial"}, "Unknown caption style")
        last = 0
        for cue in sub.get("cues", []):
            fields(cue, "at end text words position")
            a, b = cue["at"], cue["end"]
            self.timing(a, b)
            require(a >= last, "Subtitle cues overlap")
            last = b
            require(("text" in cue) != ("words" in cue), "Supply either text or words")
            words = cue.get("words", [])
            prev = a
            for t, u, word in words:
                self.timing(t, u)
                require(
                    prev <= t < u <= b and word.strip(), "Check word timing or text"
                )
                prev = u
            tokens = [x[2] for x in words] if words else cue.get("text", "").split()
            require(tokens, "Empty subtitle")
            if style == "focus":
                require(words, "Focus style requires word timings")
            pos = cue.get("position", sub.get("position", "auto"))
            require(
                pos in {"top", "middle", "bottom", "auto"}, "Invalid caption position"
            )
            width = 2 * w * (min(center, 1 - center) - margin)
            base = round(scale * sub.get("size", 0.063 if h > w else 0.054))
            require(7 <= base <= scale * 0.15, "Check subtitle size")
            for size in range(base, round(base * 0.80) - 1, -1):
                ft = font(self.bold if style != "editorial" else self.regular, size)
                lines = wrap(tokens, ft, width - size)
                if lines:
                    break
            require(lines, f"Split caption at frame {a} to fit two lines")
            step = round(size * 1.34)
            bh = step * len(lines) + round(size * 0.52)
            bw = round(max(ft.getlength(" ".join(line)) for line in lines) + size)
            positions = {
                "bottom": round(h * baseline) - bh,
                "top": round(h * max(margin, 0.105)),
                "middle": round((h - bh) * 0.5),
            }
            for key in ["bottom", "top", "middle"] if pos == "auto" else [pos]:
                y = positions[key]
                box = (
                    round(w * center - bw / 2),
                    y,
                    round(w * center + bw / 2),
                    y + bh,
                )
                if (
                    y >= 0
                    and y + bh <= h
                    and not any(
                        a < v and u < b and overlap(box, r) for u, v, r in self.boxes
                    )
                ):
                    break
            else:
                raise ValueError(
                    f"Caption blocked at frame {a}. Reposition, retime or split it."
                )
            self.events.append((a, b, ("subtitle", box, ft, lines, words, step)))
            line = "\n".join(" ".join(row) for row in lines)
            self.captions.append((a, b, line))
            self.layout.append(
                {
                    "at": a,
                    "end": b,
                    "position": key,
                    "box": box,
                    "size": size,
                    "text": line,
                }
            )
            if len(line) * f / (b - a) > 20 or b - a < 0.75 * f:
                self.notes.append(f"Fast caption at {a}: {line}")

    def timing(self, a, b):
        require(
            type(a) is int and type(b) is int and 0 <= a < b <= self.total,
            f"Timing outside timeline: {a}..{b}",
        )

    def draw(self, n, live):
        im = Image.new("RGBA", (self.w, self.h))
        d = ImageDraw.Draw(im)
        for a, b, event in live:
            kind, (x, y, r, t), *data = event
            if kind == "progress":
                d.rectangle((x, y, r, t), fill=(*self.panel, 180))
                d.rectangle(
                    (x, y, x + round((r - x) * (n - a + 1) / (b - a)), t),
                    fill=self.accent,
                )
            elif kind == "subtitle":
                ft, rows, words, step = data
                s = ft.size
                d.rounded_rectangle(
                    (x, y, r, t), radius=round(s * 0.24), fill=(*self.panel, 212)
                )
                index = 0
                for j, row in enumerate(rows):
                    text = " ".join(row)
                    cy = y + (t - y - step * len(rows)) / 2 + step * (j + 0.5)
                    left = (x + r - ft.getlength(text)) / 2
                    if self.style != "focus":
                        d.text(
                            ((x + r) / 2, cy), text, font=ft, fill=self.ink, anchor="mm"
                        )
                    else:
                        for k, token in enumerate(row):
                            start, end, _ = words[index]
                            offset = ft.getlength(" ".join(row[:k]) + " ") if k else 0
                            color = self.accent if start <= n < end else self.ink
                            d.text(
                                (left + offset, cy),
                                token,
                                font=ft,
                                fill=color,
                                anchor="lm",
                            )
                            index += 1
            else:
                face, small, text, label, pad, target = data
                ramp = min((b - a) / 3, self.fps * 0.36)
                z = ease(min(n - a + 1, b - n) / ramp)
                if target:
                    tx, ty = target
                    px = x if tx < x else r
                    py = (y + t) // 2
                    d.line(
                        (tx, ty, tx + (px - tx) * z, ty + (py - ty) * z),
                        fill=self.accent,
                        width=max(1, pad // 6),
                    )
                    m = pad * 0.4
                    d.ellipse((tx - m, ty - m, tx + m, ty + m), fill=self.accent)
                card = Image.new("RGBA", (r - x, t - y))
                pen = ImageDraw.Draw(card)
                pen.rectangle((0, 0, r - x, t - y), fill=(*self.panel, 223))
                pen.rectangle(
                    (0, 0, max(2, pad // 5), round((t - y) * z)), fill=self.accent
                )
                dx = pad + round((1 - z) * pad * 0.6)
                if label:
                    pen.text(
                        (dx, pad), label, anchor="lt", fill=self.accent, font=small
                    )
                pen.text(
                    (dx, (t - y) * (0.62 if label else 0.49)),
                    text,
                    anchor="lm",
                    font=face,
                    fill=self.ink,
                )
                card.putalpha(card.getchannel("A").point(lambda c, z=z: round(c * z)))
                im.alpha_composite(card, (x, y))
        return im.tobytes()

    def render(self, file):
        cmd = [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgba",
            "-s",
            f"{self.w}x{self.h}",
            "-r",
            str(self.fps),
            "-i",
            "-",
            "-c:v",
            "qtrle",
            str(file),
        ]
        starts = sorted(self.events, key=lambda e: e[0], reverse=True)
        live = []
        previous = None
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
            for n in range(self.total):
                live = [e for e in live if e[1] > n]
                while starts and starts[-1][0] == n:
                    live.append(starts.pop())
                live.sort(key=lambda e: e[2][0] == "subtitle")
                signature = tuple(
                    (
                        a,
                        b,
                        id(event),
                        n if event[0] != "subtitle" or self.style == "focus" else None,
                    )
                    for a, b, event in live
                )
                if signature != previous:
                    raw = self.draw(n, live)
                    previous = signature
                proc.stdin.write(raw)
        require(proc.returncode == 0, "Failed to encode graphics")
