"""Render one contiguous, silent 4K60 segment from a local 1080p60 video."""

import argparse, json, os, subprocess as sp
from pathlib import Path
import numpy as np
import torch
import srcore

ENC_DEFAULT = dict(cq=16, maxrate="160M", bufsize="320M", bv="90M")


@torch.inference_mode()
def rgb_to_p010le_gpu(rgb):
    """ITU-R BT.709 limited-range 10bit YUV420 (p010le, 左对齐色度 + TPDF 抖动).
    经 zscale 往返验证: RGB 均值偏差 < 0.003/255, PSNR = 59.6 dB."""
    r, g, b = rgb[0, 0], rgb[0, 1], rgb[0, 2]
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    cb = (b - y) / 1.8556
    cr = (r - y) / 1.5748
    uv = torch.stack([cb, cr], dim=0).unsqueeze(0)
    uv_v = 0.5 * (uv[:, :, 0::2, :] + uv[:, :, 1::2, :])
    uv_p = torch.nn.functional.pad(uv_v, (1, 1, 0, 0), mode="replicate")
    uv_ds = (
        0.25 * uv_p[:, :, :, 0:-2:2]
        + 0.5 * uv_p[:, :, :, 1:-1:2]
        + 0.25 * uv_p[:, :, :, 2::2]
    )
    dy = torch.rand_like(y) - torch.rand_like(y)
    duv = torch.rand_like(uv_ds[0]) - torch.rand_like(uv_ds[0])
    y10 = (64.0 + 876.0 * y + dy).round().clamp(64, 940).to(torch.int32) * 64
    uv10 = (512.0 + 896.0 * uv_ds[0] + duv).round().clamp(64, 960).to(torch.int32) * 64
    return torch.cat([y10.reshape(-1), uv10.permute(1, 2, 0).reshape(-1)]).to(
        torch.uint16
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--frames", type=int, default=60)
    p.add_argument("--start", type=int, default=0)
    p.add_argument(
        "--lanczos", action="store_true", help="CUDA baseline without model weights"
    )
    a = p.parse_args()
    if a.frames < 1 or a.start < 0 or a.output.exists() or not a.input.is_file():
        p.error(
            "Provide a local source, a new output, a nonnegative start and a positive length"
        )
    ff = os.getenv("FFMPEG", "ffmpeg")
    fp = os.getenv("FFPROBE", "ffprobe")
    cfg = json.loads(Path(__file__).with_name("v78.json").read_text(encoding="utf8"))
    src = json.loads(
        sp.check_output(
            [
                fp,
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_streams",
                "-of",
                "json",
                a.input,
            ]
        )
    )["streams"][0]
    if (src["width"], src["height"], src["avg_frame_rate"]) != (1920, 1080, "60/1"):
        p.error("Expected 1920×1080 with a constant 60 fps")
    if not torch.cuda.is_available():
        p.error("CUDA required")
    method, model = ("lanczos", None) if a.lanczos else (cfg["method"], cfg["model"])
    if not a.lanczos:
        for key in ("ajn", "ajn_sharp"):
            if not Path(srcore.MODEL_FILES[key]).is_file():
                p.error(
                    "Set EOY_MODELS to the directory with both AnimeJaNai .pth files"
                )
    up = srcore.Upscaler(method, "cuda", model, cfg["params"])
    enc = cfg["enc"]
    dec_cmd = [
        ff,
        "-v",
        "error",
        "-xerror",
        "-nostdin",
        "-ss",
        str(a.start / 60),
        "-i",
        a.input,
        "-map",
        "0:v:0",
        "-an",
        "-frames:v",
        str(a.frames),
        "-vf",
        "zscale=matrixin=709:rangein=limited:chromalin=left:filter=spline36:dither=none,format=gbrp16le",
        "-f",
        "rawvideo",
        "-",
    ]
    enc_cmd = [
        ff,
        "-v",
        "error",
        "-nostdin",
        "-n",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "p010le",
        "-s",
        "3840x2160",
        "-framerate",
        "60",
        "-i",
        "-",
        "-an",
        "-c:v",
        "hevc_nvenc",
        "-preset",
        "p7",
        "-tune",
        "hq",
        "-profile:v",
        "main10",
        "-rc",
        "vbr",
        "-cq",
        str(enc["cq"]),
        "-b:v",
        enc["bv"],
        "-maxrate",
        enc["maxrate"],
        "-bufsize",
        enc["bufsize"],
        "-spatial-aq",
        "1",
        "-aq-strength",
        "6",
        "-temporal-aq",
        "1",
        "-rc-lookahead",
        "32",
        "-bf",
        "3",
        "-b_ref_mode",
        "middle",
        "-g",
        "120",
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
        a.output,
    ]
    with (
        sp.Popen(dec_cmd, stdout=sp.PIPE) as dec,
        sp.Popen(enc_cmd, stdin=sp.PIPE) as out,
    ):
        for i in range(a.frames):
            b = dec.stdout.read(1920 * 1080 * 6)
            if len(b) != 1920 * 1080 * 6:
                raise ValueError(f"Source ended before requested frame {i + a.start}")
            gbr = np.frombuffer(b, dtype="<u2").reshape(3, 1080, 1920)
            pixels = torch.from_numpy(gbr.astype(np.int32)).to("cuda")
            rgb = pixels[[2, 0, 1]].float().unsqueeze(0) / 65535
            out.stdin.write(rgb_to_p010le_gpu(up(rgb)).cpu().numpy().tobytes())
        out.stdin.close()
        if dec.wait() or out.wait():
            raise SystemExit("FFmpeg failed")
    print(f"{a.frames} frames · {method} · {a.output.name}")


if __name__ == "__main__":
    main()
