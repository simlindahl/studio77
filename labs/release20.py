"""One damaged component per trial. Never change the published directory."""
from pathlib import Path
import json
import shutil
import sys
import tempfile

sys.path.insert(0, "tests")
from package import check

plan = "Episodes/kvall.json"
act = "Episodes/third-act.json"
with tempfile.TemporaryDirectory() as temp:
    root = Path(temp) / "STUDIO 77"
    shutil.copytree("artifacts/show", root)
    check(root)
    order = json.loads((root / plan).read_text())
    order[0]["segments"][0]["answerSeconds"] += 1
    short = json.loads((root / act).read_text())[:-1]
    cases = [
        ("start.ps1", b"", "start.ps1"),
        ("VERSION.txt", b"test", "VERSION.txt"),
        ("wwwroot/css/interval.css", b"", "interval.css"),
        ("wwwroot/bulle.webm", b"", "bulle.webm"),
        ("Intros/6.mp3", b"", "6.mp3"),
        ("wwwroot/intro", b"x", "public static"),
        (plan, json.dumps(order).encode(), "900 seconds"),
        (act, json.dumps(short).encode(), "Unexpected segments"),
        ("wwwroot/02.svg", b"", "02.svg"),
        (".env", b"dummy", "private file"),
    ]
    for name, data, expected in cases:
        target = root / name
        original = target.read_bytes() if target.exists() else None
        target.write_bytes(data)
        try:
            check(root)
        except ValueError as error:
            assert expected in str(error), error
            print("Rejected", name)
        else:
            raise AssertionError(name)
        if original is None:
            target.unlink()
        else:
            target.write_bytes(original)
    check(root)
