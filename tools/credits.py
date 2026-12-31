"""Render the 8s production card or add V7.8 credits to a clean 8s shot."""

import argparse, os, subprocess as sp
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["card", "credits", "english"])
    p.add_argument("output", type=Path)
    p.add_argument(
        "--input", type=Path, help="Synchronized 4K60 clip starting at 04:44"
    )
    p.add_argument(
        "--cpu", action="store_true", help="Encode with libx265 instead of NVIDIA"
    )
    a = p.parse_args()
    path = Path(__file__).resolve().parents[1] / "src" / "credits"
    if a.output.exists():
        p.error("Output file already exists")
    if a.mode == "card":
        source = [
            "-f",
            "lavfi",
            "-i",
            "color=c=black:size=3840x2160:rate=60:duration=8,format=yuv420p10le",
        ]
        # The counters were timed against an earlier cut that began 20 frames sooner.
        overlay = "ass=layout.ass,setpts=PTS+20,ass=stats.ass,setpts=PTS-20"
    else:
        if not a.input or not a.input.is_file():
            p.error("Provide --input")
        source = ["-i", a.input.resolve()]
        layers = "ass=chinese.ass," if a.mode == "credits" else ""
        # 04:44.000 is frame 1072 of the original outro composition.
        overlay = "setpts=PTS+1072," + layers + "ass=english.ass,setpts=PTS-1072"
    vf = (
        "format=yuv420p10le,settb=1/60,setpts=PTS-STARTPTS,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709,"
        + overlay
    )
    if a.cpu:
        encoder = "-c:v libx265 -preset fast -crf 15 -pix_fmt yuv420p10le".split()
    else:
        encoder = (
            "-c:v hevc_nvenc -preset p7 -tune hq -profile:v main10 -rc vbr -cq 1 -b:v 90M -maxrate 160M -bufsize 320M -spatial-aq 1 -aq-strength 6 -temporal-aq 1 -rc-lookahead 32 -bf 3 -b_ref_mode middle -g 120 -pix_fmt p010le"
        ).split()
    args = [
        os.getenv("FFMPEG", "ffmpeg"),
        "-v",
        "error",
        "-nostdin",
        "-n",
        "-xerror",
        *source,
        "-map",
        "0:v:0",
        "-an",
        "-vf",
        vf,
        "-frames:v",
        "480",
        *encoder,
        "-color_range",
        "tv",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_primaries",
        "bt709",
        "-tag:v",
        "hvc1",
        "-video_track_timescale",
        "15360",
        "-movflags",
        "+faststart",
        a.output.resolve(),
    ]
    sp.run(args, cwd=path, check=True)


if __name__ == "__main__":
    main()
