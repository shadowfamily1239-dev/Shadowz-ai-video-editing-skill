"""Frame-based local video assembly. Paths in a project are relative to its JSON."""

import argparse
import json
import shutil
import subprocess as sp
import tempfile
from pathlib import Path


def probe(path):
    return json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_format",
                "-of",
                "json",
                str(path),
            ]
        )
    )


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def number(x, low, high):
    check(
        type(x) in (int, float) and low <= x <= high, f"Expected {low}..{high}, got {x}"
    )
    return x


def keys(obj, allowed):
    extra = set(obj) - set(allowed.split())
    check(not extra, f"Unknown settings {extra}")


def frames(x, minimum=0):
    check(type(x) is int and x >= minimum, f"Invalid frame count {x}")
    return x


def stamp(n, fps):
    s, ms = divmod(round(1000 * n / fps), 1000)
    return f"{s // 3600:02}:{s // 60 % 60:02}:{s % 60:02},{ms:03}"


def build(path, out, dry=False):
    p = json.loads(path.read_text(encoding="utf8"))
    keys(p, "size fps shots layers audio captions subtitles graphics protect theme")
    w, h = p["size"]
    f = frames(p["fps"], 1)
    check(all(frames(x, 16) % 2 == 0 for x in (w, h)), "Use even dimensions")
    check(p["shots"], "No shots")
    args = ["ffmpeg", "-v", "error", "-nostdin", "-filter_complex_threads", "2"]
    graph, edit, assets = [], [], []

    def source(item, kind):
        file = (path.parent / item["src"]).resolve()
        check(file.is_file(), f"Missing {file}")
        still = file.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".bmp")
        info = probe(file)
        streams = {x["codec_type"]: x for x in info["streams"]}
        check(kind in streams, f"No {kind} in {file}")
        i = len(assets)
        assets.append(file)
        start = number(item.get("in", 0), 0, 1e7)
        if still:
            check(not start, "Still image cannot be trimmed")
            args.extend(["-loop", "1", "-framerate", str(f)])
        elif start:
            args.extend(["-ss", str(start)])
        if "frames" in item and not still:
            duration = streams[kind].get("duration", info["format"].get("duration"))
            if duration:
                check(
                    start + item["frames"] * item.get("speed", 1) / f
                    <= float(duration) + 0.5 / f,
                    f"Too few frames in {file}",
                )
        args.extend(["-threads", "2", "-i", str(file)])
        return i, "audio" in streams

    total = prev = 0
    for j, s in enumerate(p["shots"]):
        keys(
            s,
            "src frames in speed gain fit saturation contrast brightness join overlap camera",
        )
        n = frames(s["frames"], 1)
        d = frames(s.get("overlap", 0))
        check(
            not d or d < min(prev, n),
            "Transition consumes a shot or overlaps another join",
        )
        join = s.get("join", "fade")
        check(
            join
            in ("fade", "wipeleft", "slideright", "circleopen", "dissolve", "smoothup")
            and (d or "join" not in s),
            "Invalid join or missing overlap",
        )
        rate = number(s.get("speed", 1), 0.5, 2)
        gain = number(s.get("gain", 1), 0, 5)
        sat, con, bri = [
            number(s.get(k, v), lo, hi)
            for k, v, lo, hi in [
                ("saturation", 1, 0, 3),
                ("contrast", 1, 0.1, 3),
                ("brightness", 0, -1, 1),
            ]
        ]
        i, sound = source(s, "video")
        fit = s.get("fit", "cover")
        check(fit in ("cover", "contain"), "fit must be cover or contain")
        scale = (
            f"increase,crop={w}:{h}"
            if fit == "cover"
            else f"decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2"
        )
        camera = ""
        if "camera" in s:
            move = s["camera"]
            keys(move, "from to")
            first = move["from"]
            last = move["to"]
            check(len(first) == len(last) == 3, "Camera requires [zoom,x,y] endpoints")
            u = f"(on/{max(1, n - 1)})"
            ease = f"({u}*{u}*(3-2*{u}))"

            def lerp(k, lo, hi, first=first, last=last, ease=ease):
                a, b = number(first[k], lo, hi), number(last[k], lo, hi)
                return f"({a}+({b - a})*{ease})"

            camera = (
                f",scale={2 * w}:{2 * h}:flags=lanczos,zoompan=z='{lerp(0, 1, 5)}':"
                f"x='(iw-iw/zoom)*{lerp(1, 0, 1)}':y='(ih-ih/zoom)*{lerp(2, 0, 1)}':"
                f"d=1:s={w}x{h}:fps={f},setsar=1"
            )
        graph.append(
            f"[{i}:v]setpts=(PTS-STARTPTS)/{rate},fps={f},"
            f"scale={w}:{h}:force_original_aspect_ratio={scale},setsar=1,"
            f"format=yuv444p,eq=saturation={sat}:contrast={con}:brightness={bri},"
            f"trim=end_frame={n}{camera}[s{j}]"
        )
        a = (
            f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atempo={rate},volume={gain},apad"
            if sound and gain
            else "anullsrc=r=48000:cl=stereo"
        )
        graph.append(
            f"{a},atrim=end_sample={round(n * 48000 / f)},asetpts=N/SR/TB[t{j}]"
        )
        if j:
            vjoin = (
                f"xfade=transition={join}:duration={d / f:.9f}:offset={(total - d) / f:.9f}"
                if d
                else "concat=n=2:v=1:a=0"
            )
            ajoin = (
                f"acrossfade=ns={round(d * 48000 / f)}" if d else "concat=n=2:v=0:a=1"
            )
            graph.extend(
                [
                    f"[v{j - 1}][s{j}]{vjoin},fps={f}[v{j}]",
                    f"[a{j - 1}][t{j}]{ajoin}[a{j}]",
                ]
            )
        else:
            graph.extend(["[s0]null[v0]", "[t0]anull[a0]"])
        edit.append(dict(start=total - d, end=total - d + n, **s))
        total += n - d
        prev = n - d
    video = f"v{j}"
    for layer in p.get("layers", []):
        keys(layer, "src in at frames width x y fade")
        at, n = frames(layer["at"]), frames(layer["frames"], 1)
        fade = frames(layer.get("fade", 0))
        check(at + n <= total and fade * 2 <= n, "Invalid overlay timing")
        i, _ = source(layer, "video")
        x, y = [int(layer.get(k, 0)) for k in ("x", "y")]
        width = frames(layer.get("width", w), 1)
        fx = (
            f",fade=in:s=0:n={fade}:alpha=1,fade=out:s={n - fade}:n={fade}:alpha=1"
            if fade
            else ""
        )
        graph.extend(
            [
                f"[{i}:v]fps={f},scale={width}:-1,format=rgba,trim=end_frame={n}{fx},setpts=(N+{at})/({f}*TB)[l{i}]",
                f"[{video}][l{i}]overlay={x}:{y}:eof_action=pass:enable='between(n,{at},{at + n - 1})'[o{i}]",
            ]
        )
        video = f"o{i}"
    titles = None
    if p.get("subtitles") or p.get("graphics"):
        from titles import Titles

        check(not (p.get("captions") and p.get("subtitles")), "Use one caption source")
        titles = Titles(p, total, path.parent)
        if titles.captions:
            p["captions"] = titles.captions

    mix = [f"[a{j}]"]
    music = []
    for track in p.get("audio", []):
        keys(track, "src in at gain frames fade duck")
        at = frames(track.get("at", 0))
        n = frames(track.get("frames", total - at), 1)
        fade = frames(track.get("fade", 0))
        check(at + n <= total and 2 * fade <= n, "Invalid audio timing")
        i, _ = source(track, "audio")
        gain = number(track.get("gain", 1), 0, 5)
        fx = (
            f",afade=in:d={fade / f},afade=out:st={(n - fade) / f}:d={fade / f}"
            if fade
            else ""
        )
        graph.append(
            f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=N/SR/TB,"
            f"atrim=duration={n / f},volume={gain}{fx},adelay={round(at * 48000 / f)}S:all=1[m{i}]"
        )
        duck = track.get("duck", False)
        check(type(duck) is bool, "duck must be boolean")
        (music if duck else mix).append(f"[m{i}]")
    if titles:
        graph.append(f"[{video}][{len(assets)}:v]overlay=eof_action=pass[titled]")
        video = "titled"
    if music:
        graph.append(
            "".join(mix)
            + f"amix=inputs={len(mix)}:duration=first:normalize=0,asplit=2[dialog][key]"
        )
        graph.append(
            "".join(music)
            + f"amix=inputs={len(music)}:duration=longest:normalize=0[bed]"
        )
        graph.append(
            "[bed][key]sidechaincompress=threshold=0.035:ratio=5:attack=18:release=320:link=maximum[ducked]"
        )
        mix = ["[dialog]", "[ducked]"]
    graph.append(
        "".join(mix) + f"amix=inputs={len(mix)}:duration=first:normalize=0,"
        "alimiter=limit=0.88:level=false:latency=true[mix]"
    )
    subs, last = [], 0
    for k, (a, b, line) in enumerate(p.get("captions", []), 1):
        check(
            last <= frames(a) < frames(b) <= total and line.strip(),
            "Check caption order, text and range",
        )
        subs.append(f"{k}\n{stamp(a, f)} --> {stamp(b, f)}\n{line}\n\n")
        last = b
    report = {
        "frames": total,
        "seconds": total / f,
        "fps": f,
        "size": [w, h],
        "shots": edit,
    }
    if titles:
        report.update(subtitle_layout=titles.layout, review=titles.notes)
    print(json.dumps(report, indent=2))
    if dry:
        return report
    check(out.suffix == ".mp4", "Use .mp4")
    names = [out, out.with_suffix(".json"), out.with_suffix(".srt")]
    check(
        not any(x.exists() for x in names), "Output or sidecar exists. Pick a new stem"
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        movie = Path(tmp) / "render.mp4"
        if titles:
            layer = Path(tmp) / "type.mov"
            titles.render(layer)
            args.extend(["-i", str(layer)])
        plan = Path(tmp) / "filters.txt"
        plan.write_text(";".join(graph))
        sp.run(
            args
            + [
                "-filter_complex_script",
                str(plan),
                "-map",
                f"[{video}]",
                "-map",
                "[mix]",
                "-c:v",
                "libx264",
                "-crf",
                "16",
                "-pix_fmt",
                "yuv420p",
                "-preset",
                "fast",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-movflags",
                "+faststart",
                str(movie),
            ],
            check=True,
        )
        v, a = probe(movie)["streams"]
        check(
            int(v["nb_frames"]) == total
            and (v["width"], v["height"]) == (w, h)
            and abs(float(a["duration"]) - total / f) < 0.06,
            "Unexpected output length or size",
        )
        sp.run(
            ["ffmpeg", "-v", "error", "-xerror", "-i", str(movie), "-f", "null", "-"],
            check=True,
        )
        movie.replace(out)
    names[1].write_text(json.dumps(report, indent=2), encoding="utf8")
    if subs:
        names[2].write_text("".join(subs), encoding="utf8")
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("project", type=Path)
    cli.add_argument("output", type=Path, nargs="?")
    opts = cli.parse_args()
    for tool in ["ffmpeg", "ffprobe"]:
        if not shutil.which(tool):
            cli.error("Missing " + tool)
    try:
        build(opts.project, opts.output, opts.output is None)
    except (ValueError, KeyError, OSError, sp.CalledProcessError) as e:
        cli.error(str(e))
