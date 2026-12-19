"""Record a trusted local HTML scene exposing async window.draw(frame, fps)."""

import argparse
import subprocess
from pathlib import Path

from playwright.sync_api import sync_playwright

cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument("html", type=Path)
cli.add_argument("output", type=Path)
cli.add_argument("--frames", type=int, required=True)
cli.add_argument("--fps", type=int, default=30)
cli.add_argument("--size", type=int, nargs=2, default=[1280, 720])
cli.add_argument("--browser", help="Installed Chromium executable")
opt = cli.parse_args()
w, h = opt.size
if min(w, h, opt.frames, opt.fps) < 1 or w % 2 or h % 2 or opt.output.exists():
    cli.error("Choose positive timing, even dimensions and a fresh file")
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=opt.browser)
    page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    from urllib.parse import unquote, urlsplit

    root = opt.html.resolve().parent

    def serve(route):
        url = urlsplit(route.request.url)
        file = (root / unquote(url.path.lstrip("/"))).resolve()
        if url.netloc == "localhost" and root in file.parents and file.is_file():
            route.fulfill(path=file)
        else:
            route.abort()

    page.route("**/*", serve)
    page.goto("http://localhost/" + opt.html.name)
    page.evaluate("document.fonts.ready.then(()=>true)")
    with subprocess.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-n",
            "-f",
            "image2pipe",
            "-framerate",
            str(opt.fps),
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-crf",
            "12",
            "-pix_fmt",
            "yuv420p",
            str(opt.output),
        ],
        stdin=subprocess.PIPE,
    ) as proc:
        for frame in range(opt.frames):
            page.evaluate("async ([i,f])=>{await window.draw(i,f)}", [frame, opt.fps])
            if errors:
                raise RuntimeError(errors)
            proc.stdin.write(page.screenshot(type="png"))
    browser.close()
    if proc.returncode:
        raise SystemExit(proc.returncode)
