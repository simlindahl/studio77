"""Render three spoken takes from the original Rune-Tal working directory."""
import base64
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from playwright.sync_api import sync_playwright

root = Path(sys.argv[1]).resolve()
source = (root / "speaker.js").read_text()
audio = Path(sys.argv[2])
takes = {"jubel":10, "lika":6, "vandning":2}
lines = json.loads(Path("labs/tal.json").read_text())
source = source[:source.index("function button()")]
assert "let height=aperture*" in source
source = source.replace("let height=aperture*(.75+.38*power)", "let height=aperture")
source = source.replace("let eyesOnAudience=Math.min(1,look)", """
    let eyesOnAudience=Math.min(1,look)
    if(i===6) q=Math.sin(5*u)
    if(i===2) turn+=.3*Math.sin(u*3)*Math.min(1,u*2)
""")
for name,index in takes.items():
    source += f'\nscore[{index}]={json.dumps(lines[name])}.split(" ").map(s=>[parseInt(s),s.match(/[^0-9]/)[0],s.endsWith("*")]);'
source += """
blinkTimes[2]=1.57;
window.take=(index,frame)=>{
 if(!frame){zoom=false; yaw=-.12; choose(index); glide=0}
 u=(frame+.5)/24; t=index*4+u;
 draw(1/24)
 return c.toDataURL('image/jpeg',.97)
}
"""
bundle = subprocess.run([root/"node_modules/.bin/esbuild","--bundle","--minify"],
    cwd=root,input=source.encode(),stdout=subprocess.PIPE,check=True).stdout
with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    path = Path(tmp)/"scene.html"
    path.write_bytes((root/"header").read_bytes()+bundle+b"</script></html>")
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"),
        args=["--enable-unsafe-swiftshader","--use-angle=swiftshader"])
    for name,index in takes.items():
        if sys.argv[3:] and name not in sys.argv[3:]:
            continue
        page=browser.new_page(viewport=dict(width=700,height=930))
        page.on("pageerror",lambda e: print(e,flush=True))
        page.goto(path.as_uri())
        page.evaluate("document.querySelector('canvas').style='width:640px;height:540px';window.onresize()")
        for frame in range(96):
            data=page.evaluate("([i,f])=>take(i,f)",[index,frame])
            (Path(tmp)/f"{frame:02}.jpg").write_bytes(base64.b64decode(data.split(",")[1]))
        page.close()
        subprocess.run(["ffmpeg","-v","error","-y","-framerate","24","-i",f"{tmp}/%02d.jpg",
                        "-i",str(audio/f"{name}.wav"),"-c:a","libopus","-b:a","64k",
                        "-c:v","libvpx-vp9","-pix_fmt","yuv420p","-threads","4","-speed","4",
                        "-crf","32","-b:v","0",f"media/{name}.webm"],check=True)
        print(name,flush=True)
    browser.close()
