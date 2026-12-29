"""From repo root: python labs/rune/render.py [rune ...]. Use CHROMIUM for a local Chromium executable."""
import base64
import json
import os
from pathlib import Path
import subprocess as sp
import sys
import numpy as np
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent
cache = Path("artifacts/rig").resolve()
cache.mkdir(parents=True, exist_ok=True)
shots = json.loads((root / "shots.json").read_text())
bundle = sp.check_output([os.getenv("ESBUILD","esbuild"), str(root/"puppet.js"), "--bundle","--minify"])
page_path = cache/f"stage-{os.getpid()}.html"
page_path.write_bytes(b'<!doctype html><meta charset=utf-8><canvas style="width:640px;height:540px"></canvas><script>'+bundle+b'</script>')
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"),
        args=["--enable-unsafe-swiftshader","--use-angle=swiftshader"])
    for name in sys.argv[1:] or shots:
        target = Path("prelude" if name=="kontroll" else "media") / (name+".webm")
        pcm = sp.check_output(["ffmpeg","-v","error","-i",target,"-vn","-ar","24000","-ac","1","-f","f32le","-"])
        frames = cache/name
        frames.mkdir(exist_ok=True)
        for part, shot in enumerate(shots[name]):
            samples = np.frombuffer(pcm, "<f4")[part*96000:(part+1)*96000]
            rms = np.sqrt(np.mean(np.pad(samples,(0,96000-len(samples))).reshape(400,240)**2,axis=1))
            envelope = np.minimum(1,np.sqrt(rms/np.percentile(rms,93)))
            page = browser.new_page()
            page.on("pageerror", lambda e: print(e,flush=True))
            page.goto(page_path.as_uri())
            page.evaluate("o=>begin(o)",dict(**shot,callback=name=="retur",envelope=envelope.tolist()))
            for frame in range(96):
                skip = bool(os.getenv("CONTACT")) and frame not in (16,36,55,78)
                data = page.evaluate("([f,s])=>renderFrame(f,s)",[frame,skip])
                if not skip:
                    (frames/f"{96*part+frame:03}.jpg").write_bytes(base64.b64decode(data.split(",")[1]))
                if frame%24==0: print(name,part,frame,flush=True)
            page.close()
        if os.getenv("CONTACT"):
            continue
        temp=cache/(name+"-new.webm")
        sp.run(["ffmpeg","-v","error","-y","-framerate","24","-i",str(frames/"%03d.jpg"),
                "-i",target,"-map","0:v","-map","1:a","-c:a","copy","-c:v","libvpx-vp9",
                "-pix_fmt","yuv420p","-threads","4","-speed","4","-crf","30","-b:v","0",temp],check=True)
        temp.replace(target)
    browser.close()
