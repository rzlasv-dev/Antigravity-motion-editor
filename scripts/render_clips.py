"""Render every projects/<slug>/clips/clip-NN.timeline.json with the ClipReel composition (Stage C5)."""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import subprocess
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description="Render clips of a project to out/<slug>/")
    parser.add_argument("project", type=Path, help="projects/<slug>")
    parser.add_argument("--only", help="Comma-separated clip numbers, e.g. 1,3")
    parser.add_argument("--browser-executable", help="Custom Chrome/Chromium path for Remotion")
    args = parser.parse_args()

    project_dir = args.project.resolve()
    slug = project_dir.name
    only = {int(v) for v in args.only.split(",")} if args.only else None
    props_files = sorted((project_dir / "clips").glob("clip-*.timeline.json"))
    if not props_files:
        print("Belum ada clip. Jalankan cut_clips.py dulu.", file=sys.stderr)
        return 1

    npx = shutil.which("npx") or "npx"
    out_dir = ROOT_DIR / "out" / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    for props in props_files:
        index = int(props.name.split("-")[1].split(".")[0])
        if only and index not in only:
            continue
        output = out_dir / props.name.replace(".timeline.json", ".mp4")
        cmd = [npx, "remotion", "render", "src/index.ts", "ClipReel", str(output), f"--props={props}"]
        if args.browser_executable:
            cmd.append(f"--browser-executable={args.browser_executable}")
        print(f"Rendering {output.relative_to(ROOT_DIR)} ...")
        subprocess.run(cmd, cwd=ROOT_DIR, check=True)
    print(f"Selesai. Hasil di {out_dir.relative_to(ROOT_DIR)}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
