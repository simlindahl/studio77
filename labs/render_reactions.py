"""Render three silent takes from the original Rune-Tal working directory."""
import base64
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from playwright.sync_api import sync_playwright

root = Path(sys.argv[1]).resolve()
source = (root / "speaker.js").read_text()
assert "let height=aperture*" in source
source = source[:source.index("function button()")].replace(
    "let height=aperture*(.75+.38*power)",
    """let gasp=beat(1.05,.48)
    width=i===2?.133:.234; pout=0; tooth=0
    let height=i===2?.173*gasp:i===10?.137*beat(1.44,.45):0"""
).replace("let follow=shapeAt(i,u*100-4)[0]", "let follow=height").replace(
    "let eyesOnAudience=Math.min(1,look)",
    """accent=beat(i===10?1.44:.96,.26); anticipate=beat(.78,.2); after=beat(1.16,.22)
    let eyesOnAudience=accent
    if(i===6) q=Math.sin(5*u)
    if(i===2) turn+=.3*Math.sin(u*3)*gaspTurn(u)
    function gaspTurn(s){return Math.min(1,s*2)}"""
)
source += """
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
    for name,index in [("jubel",10),("lika",6),("vandning",2)]:
        page=browser.new_page(viewport=dict(width=700,height=930))
        page.on("pageerror",lambda e: print(e,flush=True))
        page.goto(path.as_uri())
        page.evaluate("document.querySelector('canvas').style='width:640px;height:540px';window.onresize()")
        for frame in range(60):
            data=page.evaluate("([i,f])=>take(i,f)",[index,frame])
            (Path(tmp)/f"{frame:02}.jpg").write_bytes(base64.b64decode(data.split(",")[1]))
        page.close()
        subprocess.run(["ffmpeg","-v","error","-y","-framerate","24","-i",f"{tmp}/%02d.jpg",
                        "-c:v","libvpx-vp9","-pix_fmt","yuv420p","-threads","4","-speed","4",
                        "-crf","32","-b:v","0",f"media/{name}.webm"],check=True)
        print(name,flush=True)
    browser.close()
