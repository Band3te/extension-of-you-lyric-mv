"""H04B. Original 60fps transition using the prior cut and 121 new frames."""

import argparse, os, subprocess as sp
import numpy as np
import cv2 as c


def read_frame(cap, w, h):
    ok, a = cap.read()
    if not ok or a.shape[:2] != (h, w):
        raise ValueError(f"Expected another {w}x{h} frame")
    return a


def compose(u, frames):
    def ease(x):
        x = min(1, max(0, x))
        return x * x * (3 - 2 * x)

    for i in range(15970, 16080):
        orig = read_frame(u, 1920, 1080)
        f = orig
        if 15970 <= i <= 16067:
            k = i - 15970
            # full opening motion, then constant speed with a tapered landing
            q = (
                37 * k / 10
                if k < 10
                else 37 + (k - 10)
                if k <= 89
                else 120 - (97 - k) ** 2 / 16
            )
            j = int(q)
            t = q - j
            g = frames[j]
            if t > 0:
                h = frames[j + 1]
                if k >= 89:

                    def shift(im, d):
                        return c.warpAffine(
                            im,
                            np.float32([[1, 0, 0], [0, 1, d]]),
                            (1280, 720),
                            flags=c.INTER_CUBIC,
                            borderMode=c.BORDER_REPLICATE,
                        )

                    g = shift(g, -4.8 * t)
                    h = shift(h, 4.8 * (1 - t))
                g = c.addWeighted(g, 1 - t, h, t, 0)
            f = c.resize(g, (1920, 1080), interpolation=c.INTER_LANCZOS4)
            f = c.add(f, (3, 3, 3, 0))
            mix = ease(k / 4)
            if k < 5:
                f = c.addWeighted(orig, 1 - mix, f, mix, 0)
            if i == 16067:
                delta = f.astype("int16") - orig
        if 16068 <= i < 16080:
            f = (
                np.rint(orig + delta * (1 - ease((i - 16067) / 13)))
                .clip(0, 255)
                .astype("uint8")
            )

        yield f


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", help="1920x1080 previous cut starting at frame 15970")
    p.add_argument("clip", help="1280x720 source, at least 121 frames")
    p.add_argument("output")
    a = p.parse_args()
    u, v = c.VideoCapture(a.base), c.VideoCapture(a.clip)
    try:
        frames = [read_frame(v, 1280, 720) for _ in range(121)]
        cmd = [
            os.environ.get("FFMPEG", "ffmpeg"),
            "-v",
            "error",
            "-nostdin",
            "-n",
            "-f",
            "rawvideo",
            "-s",
            "1920x1080",
            "-pix_fmt",
            "bgr24",
            "-framerate",
            "60",
            "-i",
            "-",
            "-an",
            "-vf",
            "scale=out_color_matrix=bt709,setsar=1",
            "-colorspace",
            "bt709",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "10",
            "-pix_fmt",
            "yuv420p",
            a.output,
        ]
        with sp.Popen(cmd, stdin=sp.PIPE) as out:
            for f in compose(u, frames):
                out.stdin.write(f.tobytes())
            out.stdin.close()
            if out.wait():
                raise SystemExit("Encoding failed")
    finally:
        u.release()
        v.release()


if __name__ == "__main__":
    main()
