"""Make the silent, matted public proxy of the specific V7.8 master."""

import argparse
import json
import os
from pathlib import Path
import subprocess as sp

FFMPEG = os.environ.get("FFMPEG", "ffmpeg")
FFPROBE = os.environ.get("FFPROBE", "ffprobe")
BAND = "between(n,348,4801)+between(n,5274,7986)"
CARD = "between(n,4797,4862)"


def probe(path):
    return json.loads(
        sp.check_output([FFPROBE, "-v", "error", "-show_streams", "-of", "json", path])
    )["streams"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("master", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--cuda", action="store_true", help="use NVIDIA decode and scaling"
    )
    args = parser.parse_args()
    video = next(s for s in probe(args.master) if s["codec_type"] == "video")
    if (
        video["width"],
        video["height"],
        video["avg_frame_rate"],
        video.get("nb_frames"),
    ) != (3840, 2160, "60/1", "18000"):
        parser.error("Expected the V7.8 4K60 master with 18,000 frames")
    hw = ["-hwaccel", "cuda", "-hwaccel_output_format", "cuda"] if args.cuda else []
    scaler = (
        "scale_cuda=1280:720:interp_algo=lanczos:format=nv12,hwdownload,format=nv12,"
        if args.cuda
        else "scale=1280:720:flags=lanczos,"
    )
    # Masks are indexed in the *output* timeline. Keep these in sync with tools/check.py.
    vf = (
        "fps=30," + scaler + "format=yuv420p,setsar=1,"
        f"drawbox=x=0:y=558:w=iw:h=162:color=black:t=fill:enable='{BAND}',"
        f"drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill:enable='{CARD}'"
    )
    cmd = [
        FFMPEG,
        "-v",
        "warning",
        "-nostdin",
        "-n",
        "-xerror",
        *hw,
        "-i",
        args.master,
        "-map",
        "0:v:0",
        "-an",
        "-sn",
        "-dn",
        "-map_metadata",
        "-1",
        "-map_chapters",
        "-1",
        "-vf",
        vf,
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "20",
        "-maxrate",
        "1150k",
        "-bufsize",
        "2300k",
        "-threads",
        "6",
        "-preset",
        "medium",
        "-g",
        "90",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_range",
        "tv",
        "-movflags",
        "+faststart",
        args.output,
    ]
    sp.run(cmd, check=True)
    tracks = probe(args.output)
    if len(tracks) != 1 or tracks[0].get("nb_frames") != "9000":
        raise SystemExit("Unexpected track count or duration. Inspect the output.")
    print(
        f"{args.output.name} · {args.output.stat().st_size:,} bytes · 9,000 silent frames"
    )


if __name__ == "__main__":
    main()
