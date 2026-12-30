"""Wait for the public game assets to converge before opening a test room."""
import os
from hashlib import sha256
from pathlib import Path
from time import monotonic, sleep
from urllib.request import Request, urlopen
from http.client import HTTPException

from package import MEDIA


def fetch(url, size):
    request = Request(url, headers={"Cache-Control": "no-cache"})
    with urlopen(request, timeout=20) as response:
        if response.status != 200 or response.url != url:
            raise OSError("Unexpected HTTP response")
        return response.read(size + 1)


def verify(origin, assets, read=fetch, pause=sleep, attempts=8):
    for attempt in range(1, attempts + 1):
        for path in assets:
            expected = path.read_bytes()
            try:
                actual = read(f"{origin}/{path.name}", len(expected))
                if actual == expected:
                    continue
                issue = f"expected {sha256(expected).hexdigest()}, received {sha256(actual).hexdigest()}"
            except (OSError, HTTPException) as error:
                issue = str(error)
            print(f"Pass {attempt}, {path.name}: {issue}", flush=True)
            break
        else:
            print(f"Pass {attempt}: all {len(assets)} public assets match")
            return
        if attempt < attempts:
            pause(min(2 ** attempt, 15))
    raise RuntimeError(f"No complete matching pass after {attempts} attempts")


if __name__ == "__main__":
    start = monotonic()
    files = [Path("media") / name for name in MEDIA]
    files += sorted(Path("src/Studio77.Client/wwwroot").glob("*.js"))
    verify(os.environ["STUDIO_TEST_URL"].rstrip("/"), files)
    web = Path("src/Studio77.Client/wwwroot")
    origin = os.environ["STUDIO_TEST_URL"].rstrip("/")
    verify(origin + "/nyar-2026", sorted((web / "nyar-2026").glob("*")))
    verify(origin + "/css", [web / "css/app.css"])
    print(f"Assets verified in {monotonic() - start:.1f} seconds")
