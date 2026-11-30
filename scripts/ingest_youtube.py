"""Download a YouTube video into projects/<slug>/source.mp4 (Stage C1)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:48] or "clip-project"


def download(url: str, slug: str | None, max_height: int, cookies: str | None, cookies_from_browser: str | None) -> Path:
    try:
        import yt_dlp
    except ImportError:
        print("yt-dlp belum terpasang. Jalankan: pip install -r requirements.txt", file=sys.stderr)
        raise SystemExit(1)

    base_opts: dict = {"quiet": True, "no_warnings": True, "noplaylist": True}
    if cookies:
        base_opts["cookiefile"] = cookies
    if cookies_from_browser:
        base_opts["cookiesfrombrowser"] = (cookies_from_browser,)

    with yt_dlp.YoutubeDL(base_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    slug = slug or slugify(info.get("title") or info.get("id") or "video")
    project_dir = ROOT_DIR / "projects" / slug
    project_dir.mkdir(parents=True, exist_ok=True)

    opts = dict(base_opts)
    opts.update(
        {
            "quiet": False,
            "format": (
                f"bv*[height<={max_height}][ext=mp4]+ba[ext=m4a]/"
                f"bv*[height<={max_height}]+ba/b[height<={max_height}]/b"
            ),
            "merge_output_format": "mp4",
            "outtmpl": str(project_dir / "source.%(ext)s"),
            "overwrites": True,
        }
    )
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])

    source = project_dir / "source.mp4"
    if not source.exists():
        candidates = sorted(project_dir.glob("source.*"))
        if not candidates:
            raise SystemExit("Download selesai tapi file source tidak ditemukan.")
        source = candidates[0]

    meta = {
        "url": info.get("webpage_url") or url,
        "id": info.get("id"),
        "title": info.get("title"),
        "uploader": info.get("uploader"),
        "durationMs": int((info.get("duration") or 0) * 1000),
        "sourceFile": source.name,
    }
    (project_dir / "source.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return project_dir


def main() -> int:
    parser = argparse.ArgumentParser(description="Download a YouTube video into projects/<slug>/")
    parser.add_argument("url", help="YouTube URL")
    parser.add_argument("--slug", help="Project folder name (default: from video title)")
    parser.add_argument("--max-height", type=int, default=1080, help="Max video height (default 1080)")
    parser.add_argument("--cookies", help="Path to a cookies.txt file (if YouTube asks to sign in)")
    parser.add_argument("--cookies-from-browser", help="e.g. chrome, firefox, edge")
    args = parser.parse_args()
    project_dir = download(args.url, args.slug, args.max_height, args.cookies, args.cookies_from_browser)
    print(f"Project: {project_dir.relative_to(ROOT_DIR)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
