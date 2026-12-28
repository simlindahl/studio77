"""Measure encoded takes against the rig cues. Requires NumPy and FFmpeg."""
import json
import re
import subprocess
from pathlib import Path

import numpy as np


def read_audio(path):
    pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-vn",
                                   "-ac", "1", "-ar", "16000", "-f", "f32le", "-"])
    values = np.frombuffer(pcm, dtype="<f4")
    # Use non-overlapping 10 ms RMS windows.
    return np.sqrt(np.mean(values[:len(values)//160*160].reshape(-1,160)**2, axis=1))


def loudness(path):
    log = subprocess.run(["ffmpeg", "-i", path, "-vn", "-af", "ebur128=peak=true",
                          "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])


for name, text in json.loads(Path("labs/tal.json").read_text()).items():
    path = f"media/{name}.webm"
    rms = read_audio(path)
    level = loudness(path)
    assert 397 <= len(rms) <= 402 and abs(level + 26.6) <= 1, (name, level)
    # The longest inner run of closed rest cues represents the comic pause.
    cues = [(int(t), letter) for t, letter in re.findall(r"(\d+)([A-ZÅÄÖ_])", text)]
    assert all(a[0] < b[0] for a,b in zip(cues,cues[1:]))
    start, stop = max(((a[0], b[0]) for a,b in zip(cues,cues[1:]) if a[1] == b[1] == "_"),
                      key=lambda pair: pair[1]-pair[0])
    assert 40 <= stop-start <= 80
    middle = (start+stop)//2
    assert rms[middle-5:middle+5].max() < 10**(-35/20)
    for begin, end in [(0,start),(stop,len(rms))]:
        assert any(letter in "AEIOUYÅÄÖ" and begin < t < end for t,letter in cues)
        assert rms[begin:end].max() > 10**(-35/20)
    print(name, level, "LUFS, closed rest cues", start, stop, "cs")
