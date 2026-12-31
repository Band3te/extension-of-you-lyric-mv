"""D02. Original procedural ginkgo study, extracted from the D01-D04 renderer."""

import argparse, os, subprocess as sp
from pathlib import Path
import cv2 as c
import numpy as np
from math import sin, cos, pi, exp


def ease(x):
    u = min(1, max(0, x))
    return u * u * (3 - 2 * u)


red = (46, 52, 207)
iv = (190, 218, 248)
rng = np.random.default_rng(42)
noise = rng.normal(0, 2.4, (720, 1280)).astype(np.int16) + c.resize(
    rng.normal(0, 1.7, (90, 160)), (1280, 720)
).astype(np.int16)
paper = np.clip(noise[:, :, None] + [18, 20, 29], 0, 255).astype("uint8")


def pt(p):
    return tuple(np.rint(p).astype(int))


def dot(a, p, r, color=red):
    if r > 0.5:
        c.circle(a, pt(p), round(r), color, -1, c.LINE_AA)


# Bifurcating veins grow from a single petiole.
base = np.array([640.0, 520.0])


def leaf(th, r):
    return base + [r * sin(th) * 1.18 + 0.028 * r, r * (-cos(th))]


def radius(th):
    return (
        414
        - 62 * exp(-((th / 0.061) ** 2))
        - 19 * abs(sin(8 * th)) ** 3
        - 118 * (abs(th) / 1.22) ** 4
        + 5 * sin(17 * th)
    )


def curve(p, q, bend):
    u = np.linspace(0, 1, 56)[:, None]
    return (1 - u) * p + u * q + u * (1 - u) * bend


branches = []


def grow(p, th, w, k, start):
    r = radius(th)
    if k < 5:
        r = radius(th) * [0.13, 0.28, 0.45, 0.63, 0.81][k]
    q = leaf(th, r)
    a = curve(p, q, np.array([sin(th) * -25, 8]))
    branches.append((a, k, start))
    if k < 5:
        for sign in [-1, 1]:
            grow(
                q,
                th + sign * w / 2,
                w / 2,
                k + 1,
                start + 0.39 + rng.uniform(-0.03, 0.08),
            )


grow(base, 0, 1.22, 0, 0.99)
angles = np.linspace(-1.22, 1.22, 520)
edge = np.array([leaf(th, radius(th)) for th in angles])
stalk = curve(np.array([601.0, 644]), base, np.array([12.0, -34]))


def drawpath(a, path, u, col, w):
    if u <= 0:
        return
    p = np.int32(path[: max(2, round(u * len(path)))])
    c.polylines(a, [p], False, col, w, c.LINE_AA)


def frames():
    for i in range(337):
        t = i / 60
        a = paper.copy()
        v = ease((t - 0.25) / 0.75)
        dot(a, (640, 360 + 160 * v), 7 + 4 * sin(pi * min(1, t / 0.5)) ** 2)
        drawpath(a, stalk[::-1], ease((t - 0.92) / 0.87), red, 8)
        u = ease((t - 3.48) / 1.15)
        if u:
            poly = np.int32(np.vstack([base, edge, base]))
            mask = np.zeros((720, 1280), np.uint8)
            c.fillPoly(mask, [poly], 255, c.LINE_AA)
            y, x = np.where(mask > 0)
            dist = np.hypot((x - 640) / 1.18, 520 - y)
            weight = (np.clip((u * 475 - dist) / 55, 0, 1) * mask[y, x] / 255)[:, None]
            a[y, x] = a[y, x] * (1 - weight) + weight * (
                np.array(red) + noise[y, x, None]
            )
        col = tuple(round(m * (1 - u) + n * u) for m, n in zip(red, iv))
        for path, k, start in branches:
            z = ease((t - start) / 0.52)
            drawpath(a, path, z, col, [7, 5, 4, 3, 2, 1][k])
            if z:
                dot(a, path[round(55 * z)], (5 - k * 0.52) * (1 - u), iv)
        if t > 3.03:
            for line in [edge[:261], edge[259:][::-1]]:
                drawpath(a, line, ease((t - 3.03) / 0.93), red, 3)
        if t > 4.6:
            m = c.getRotationMatrix2D(
                (640, 520), -5 * ease((t - 4.6) / 1), 1 + 0.045 * ease((t - 4.6) / 1)
            )
            a = c.warpAffine(a, m, (1280, 720), borderMode=c.BORDER_REFLECT)
        yield a


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    c.setNumThreads(2)
    cmd = [
        os.environ.get("FFMPEG", "ffmpeg"),
        "-v",
        "error",
        "-nostdin",
        "-n",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-s",
        "1280x720",
        "-r",
        "60",
        "-i",
        "-",
        "-an",
        "-pix_fmt",
        "yuv420p",
        "-c:v",
        "libx264",
        "-crf",
        "13",
        args.output,
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as proc:
        for frame in frames():
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise SystemExit("Encoding failed")


if __name__ == "__main__":
    main()
