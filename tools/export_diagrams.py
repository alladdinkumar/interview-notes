"""Export every draw.io file whose picture is missing or older than the drawing.

    python tools/export_diagrams.py [--all]

Needs the draw.io desktop app: installed, or unpacked in .tools/drawio.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def app():
    for p in (*ROOT.glob(".tools/drawio/**/draw.io.exe"), Path("C:/Program Files/draw.io/draw.io.exe")):
        if p.is_file():
            return str(p)
    return shutil.which("draw.io") or shutil.which("drawio") or sys.exit("draw.io was not found. Install it from https://www.drawio.com")


def export(exe, path):
    out = path.with_suffix(".svg")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        p = subprocess.run([exe, "--export", "--format", "svg", "--border", "8", "--output", str(out), str(path), f"--user-data-dir={profile}"], capture_output=True, text=True, errors="replace", timeout=120)
    if not out.is_file() or out.stat().st_mtime < path.stat().st_mtime:
        return f"FAILED {path}: {(p.stdout + p.stderr)[-400:]}"
    svg = out.read_text(encoding="utf-8")
    svg = re.sub(r'\scontent="[^"]*"', "", svg, count=1)            # the drawing itself, already kept beside it
    svg = re.sub(r"<image [^>]*data:image/png[^>]*/>", "", svg)             # picture copies of the text, for viewers from before 2015
    svg = svg.replace("color-scheme: light dark", "color-scheme: light")     # the page shows drawings on white
    svg = re.sub(r"ge-svg-[\w-]+", "drawing", svg)                          # a random name, so the same drawing gives the same file
    out.write_text(svg, encoding="utf-8", newline="\n")
    return None


def main():
    drawings = [p for p in ROOT.rglob("*.drawio") if not {".tools", "site", "build", ".venv"} & set(p.relative_to(ROOT).parts)]
    todo = [p for p in drawings if "--all" in sys.argv or not p.with_suffix(".svg").is_file() or p.with_suffix(".svg").stat().st_mtime < p.stat().st_mtime]
    if todo:
        exe = app()
        with ThreadPoolExecutor(3) as pool:
            bad = [r for r in pool.map(lambda p: export(exe, p), todo) if r]
        if bad:
            sys.exit("\n".join(bad))
    print(f"{len(todo)} exported, {len(drawings) - len(todo)} already up to date")


if __name__ == "__main__":
    main()
