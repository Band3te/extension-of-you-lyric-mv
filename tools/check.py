"""Check local links, shot data and the published silent proxy. Optional full decode."""

import argparse
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import subprocess as sp
from urllib.parse import urlsplit, unquote

root = Path(__file__).resolve().parents[1]
cfg = json.loads((root / "config.json").read_text(encoding="utf8"))
video = root / cfg["picture"]


def verify_link(doc, url):
    parsed = urlsplit(url)
    if parsed.scheme in ("https", "http") or not parsed.path:
        return
    target = (doc.parent / unquote(parsed.path)).resolve()
    if not target.is_relative_to(root) or not target.exists():
        raise ValueError(f"{doc.relative_to(root)}: broken link {url}")


class Links(HTMLParser):
    def __init__(self, doc):
        super().__init__()
        self.doc = doc

    def handle_starttag(self, tag, attrs):
        for name, url in attrs:
            if name in ("href", "src", "poster") and url:
                verify_link(self.doc, url)


def check():
    digest = hashlib.sha256()
    with video.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    if digest.hexdigest() != cfg["pictureSHA256"]:
        raise ValueError("Picture track differs from this release")
    beats = json.loads((root / "data/beat_timing.json").read_text(encoding="utf8"))
    if not beats or not all(0 <= a < b <= cfg["musicEnd"] for a, b in beats):
        raise ValueError("Invalid timing data")
    for folder in (
        root,
        root / "src",
        root / "docs",
        root / "tools",
        root / "export",
        root / "音频与歌词",
    ):
        for doc in folder.glob("*") if folder == root else folder.rglob("*"):
            if not doc.is_file():
                continue
            if doc.suffix == ".md":
                for url in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf8")):
                    verify_link(doc, url)
            elif doc.suffix == ".html":
                Links(doc).feed(doc.read_text(encoding="utf8"))
    print(
        f"v{cfg['version']} · picture SHA-256, local links and {len(beats)} cue intervals OK"
    )


def media_check():
    tracks = json.loads(
        sp.check_output(
            [
                os.getenv("FFPROBE", "ffprobe"),
                "-v",
                "error",
                "-show_streams",
                "-of",
                "json",
                video,
            ]
        )
    )["streams"]
    required = {
        "codec_name": "h264",
        "codec_type": "video",
        "width": 1280,
        "height": 720,
        "avg_frame_rate": "30/1",
        "nb_frames": "9000",
        "duration": "300.000000",
    }
    if len(tracks) != 1 or any(tracks[0].get(k) != v for k, v in required.items()):
        raise ValueError("Expected a single silent 720p30 video track")
    # Downsample luma for a full-frame check of the caption mattes.
    cmd = [
        os.getenv("FFMPEG", "ffmpeg"),
        "-xerror",
        "-nostdin",
        "-v",
        "error",
        "-i",
        video,
        "-an",
        "-vf",
        "extractplanes=y,scale=160:90:flags=area",
        "-pix_fmt",
        "gray",
        "-f",
        "rawvideo",
        "-",
    ]
    with sp.Popen(cmd, stdout=sp.PIPE) as proc:
        for n in range(9000):
            frame = proc.stdout.read(160 * 90)
            if len(frame) != 160 * 90:
                raise ValueError(f"Missing frame {n}")
            if 4797 <= n <= 4862:
                mask = frame
            elif 348 <= n <= 4801 or 5274 <= n <= 7986:
                mask = frame[160 * 71 :]
            else:
                continue
            if max(mask) > 35:
                raise ValueError(f"Inspect matte at public frame {n}")
        if proc.stdout.read(1) or proc.wait():
            raise ValueError("Unexpected length or decode error")
    print("720p30 · 9,000 frames · one video stream · matte checks OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--media", action="store_true", help="Also use FFmpeg and ffprobe"
    )
    args = parser.parse_args()
    check()
    if args.media:
        media_check()
