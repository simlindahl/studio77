"""Measure the luma change at both ends of each Rune cutaway."""
import subprocess

import numpy as np


def frames(name):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", f"{name}", "-pix_fmt", "gray", "-f", "rawvideo", "-"
    ])
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, 540, 640)


def distance(frame, background):
    return round(np.abs(frame.astype(float) - background).mean(), 2)


idle = frames("labs/vila.webp")[0]
navy = round(14 * .299 + 33 * .587 + 49 * .114)
for name in ("bulle", "klipp", "tack"):
    clip = frames("media/"+name+".webm")
    for direction, frame in [("in", clip[0]), ("out", clip[-1])]:
        print(name, direction, distance(frame, navy), distance(frame, idle))
