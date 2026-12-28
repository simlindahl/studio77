"""Measure background contrast in the welcome clip. Requires FFmpeg and NumPy."""
import subprocess
from pathlib import Path

import numpy as np


def luminance(rgb):
    c = np.asarray(rgb) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4) @ [0.2126, 0.7152, 0.0722]


def contrast(a, b):
    x, y = luminance(a), luminance(b)
    return (np.maximum(x, y) + 0.05) / (np.minimum(x, y) + 0.05)


ink = [255, 237, 203]
assert contrast([0] * 3, [255] * 3) == 21
assert contrast(ink, ink) == 1
clip = Path(__file__).resolve().parents[1] / "media" / "rune.webm"
for height in (720, 1080):
    raw = subprocess.check_output([
        "ffmpeg", "-loglevel", "error", "-ss", "1", "-i", str(clip),
        "-vf", f"scale=-2:{height}", "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
    ])
    frame = np.frombuffer(raw, dtype=np.uint8).reshape(height, -1, 3)
    sample = frame[height // 4:int(height * .70), :int(frame.shape[1] * .22)]
    for level in (.65, 1, 1.25):
        scene = np.clip(sample * level, 0, 255)
        sign = scene * .1 + np.array([21, 23, 42]) * .9
        print(height, level, *(f"{contrast(ink, np.rint(bg)).min():.2f}" for bg in (scene, sign)))
