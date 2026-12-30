"""Verify the shipped performances, independent of the offline 3D toolchain."""
import json
from pathlib import Path
import re
import subprocess as sp
import numpy as np

shots = json.loads(Path("labs/rune/shots.json").read_text())
for name, scenes in shots.items():
    path = Path("prelude" if name == "kontroll" else "media") / (name + ".webm")
    check = json.loads(sp.check_output(["ffprobe", "-v", "error", "-count_packets",
        "-show_entries", "stream=codec_type,width,height,r_frame_rate,nb_read_packets:format=duration",
        "-of", "json", path]))
    video, audio = check["streams"]
    assert video["codec_type"] == "video" and audio["codec_type"] == "audio", name
    assert (video["width"], video["height"]) == ((640, 360) if name == "kontroll" else (1280, 720)), name
    assert video["r_frame_rate"] == "24/1", name
    assert int(video["nb_read_packets"]) == 96 * len(scenes), name
    assert abs(float(check["format"]["duration"]) - 4*len(scenes)) < .06, name
    data = sp.check_output(["ffmpeg", "-v", "error", "-i", path, "-vn",
                            "-ar", "24000", "-ac", "1", "-f", "f32le", "-"])
    samples = np.frombuffer(data, "<f4")
    for part, shot in enumerate(scenes):
        cue = [(int(t), letter) for t, letter in re.findall(r"(\d+)([A-ZÅÄÖ_])", shot["syllables"])]
        assert cue[0][1] == cue[-1][1] == "_"
        assert all(a[0] < b[0] for a,b in zip(cue, cue[1:]))
        line = samples[part*96000:(part+1)*96000]
        energy = np.sqrt(np.mean(line[:len(line)//240*240].reshape(-1,240)**2, axis=1))
        active = np.where(energy > .07*energy.max())[0]
        # Check audible speech against the edges of the mouth track and its dramatic rest.
        delta = (int(active[0])-cue[0][0], cue[-1][0]-int(active[-1]))
        assert max(map(abs, delta)) <= 16, (name, part, delta)
        pause = round(shot["acting"][0]*100)
        assert any(a[1] == b[1] == "_" and a[0] <= pause <= b[0] for a,b in zip(cue, cue[1:])), name
        assert energy[pause-3:pause+3].max() < .12*energy.max(), (name, part)
        print(name, part, delta, "cs")

for name, frames in {"vila": 144, "blick": 84, "nick": 60, "blink": 60}.items():
    path = Path("media") / (name + ".webm")
    video, = json.loads(sp.check_output(["ffprobe", "-v", "error", "-count_frames",
        "-show_entries", "stream=codec_type,width,height,r_frame_rate,nb_read_frames",
        "-of", "json", path]))["streams"]
    assert video["codec_type"] == "video" and video["r_frame_rate"] == "24/1", name
    assert (video["width"], video["height"]) == (1280, 720), name
    assert int(video["nb_read_frames"]) == frames, name
    print(name, frames, "frames")
