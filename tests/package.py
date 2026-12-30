"""Validate the extracted STUDIO 77 release without executing any of its contents."""

import argparse
import json
import re
from pathlib import Path

MEDIA = (
    "vila.webp", "vila.webm", "blick.webm", "nick.webm", "blink.webm",
    "rune.webm", "bulle.webm", "klipp.webm", "tack.webm",
    "jubel.webm", "lika.webm", "vandning.webm", "retur.webm",
    "pris.mp3", "final.mp3", "tick.mp3", "facit.mp3",
    "orkester.mp3", "vinjett.mp3", "publik.mp3",
)
EXCLUDED = {
    ".git", ".github", ".ssh", ".vs", "tests", "obj", "testresults", ".vscode",
    "launchsettings.json", "nuget.config", "secrets.json", "credentials.json",
    "id_rsa", "id_dsa", "id_ed25519", "id_ecdsa", ".npmrc", ".netrc",
}
KEY_EXTENSIONS = {".key", ".pem", ".pfx", ".p12", ".ppk", ".snk", ".jks", ".keystore"}


def require(valid, message):
    if not valid:
        raise ValueError(message)


def inventory(root):
    require(root.is_dir(), f"Not a package directory: {root}")
    for entry in root.rglob("*"):
        path = entry.relative_to(root)
        require(not entry.is_symlink() and not getattr(entry, "is_junction", lambda: False)(),
                f"Linked entry: {path}")
        name = entry.name.casefold()
        blocked = (name in EXCLUDED or entry.suffix.casefold() in KEY_EXTENSIONS
                   or name == ".env" or name.startswith(".env.")
                   or (name.startswith("appsettings.") and name.endswith(".json"))
                   or name.endswith((".development.json", ".runtimeconfig.dev.json", ".user")))
        require(not blocked, f"Unexpected development or private file: {path}")
        if entry.is_file():
            with entry.open("rb") as stream:
                header = stream.read(1024)
            require(not re.search(rb"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----", header),
                    f"Private key header in {path}")


def required(root, name):
    path = root / name
    require(path.is_file() and path.stat().st_size > 0, f"Missing or empty file: {path}")
    return path


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def check_runtime(root):
    options = load(required(root, "Studio77.Server.runtimeconfig.json"))["runtimeOptions"]
    require(options.get("tfm") == "net10.0", "Expected target net10.0")
    frameworks = {f["name"]: f["version"] for f in options["frameworks"]}
    for name in ("Microsoft.NETCore.App", "Microsoft.AspNetCore.App"):
        require(re.fullmatch(r"10[.]0[.][0-9]+", frameworks.get(name, "")),
                f"Expected {name} 10.0.x")


def check_episodes(root, web):
    episodes = root / "Episodes"
    plan = required(episodes, "kvall.json")
    acts = load(plan)
    require(len(acts) == 4, "Expected four acts")
    for act in acts:
        segments = act["segments"]
        require(len(segments) == 3 and sum(
            s["rounds"] * (s["answerSeconds"] + s["revealSeconds"]) for s in segments
        ) == 900, "Expected three segments in 900 seconds")
    schedules = ("first-act.json", "second-act.json", "third-act.json", "fourth-act.json")
    for filename in ("pilot.json", "encore.json", "smoke.json", *schedules):
        required(episodes, filename)
    special = episodes / "Shows" / "nyar-2026"
    info = load(required(special, "show.json"))
    require(info["id"] == special.name and len(info["acts"]) == 4, "Invalid special")
    for clip in ("start", "slut"):
        required(web, f"{special.name}/{clip}.webm")
    for path in [*episodes.glob("*.json"), *(required(special, f) for f in schedules)]:
        if path == plan:
            continue
        images = []
        questions = load(path)
        require(isinstance(questions, list) and questions, f"Empty or invalid episode: {path}")
        for index, question in enumerate(questions, 1):
            # Match the server's case-insensitive property names.
            fields = {key.casefold(): value for key, value in question.items()}
            image = fields.get("image")
            if image is None and fields["kind"].casefold() != "picture":
                continue
            # Only relative URL segments. Disallow escapes, drive letters and backslashes.
            require(isinstance(image, str) and all(
                re.fullmatch(r"[a-zA-Z0-9_-]+(?:[.][a-zA-Z0-9_-]+)*", part)
                for part in image.split("/")), f"Invalid image path in {path.name} question {index}")
            require((web / image).resolve().is_relative_to(web.resolve()),
                    f"Image outside wwwroot in {path.name} question {index}")
            required(web, image)
            images.append(image)
        if path.name in schedules:
            act = acts[schedules.index(path.name)]
            expected = [s["id"] for s in act["segments"] for _ in range(s["rounds"])]
            require([q["kind"].casefold() for q in questions] == expected, f"Unexpected segments in {path.name}")
            for number, kind in enumerate(expected, 1):
                if kind == "intro":
                    required(root, f"Intros/{number}.mp3")
                    require(not (web / "intro").exists(), "Intros must not be public static files")
        if path.name in ("pilot.json", "encore.json"):
            first = 1 if path.name == "pilot.json" else 6
            expected = [f"{i:02}.svg" for i in range(first, first + 5)]
            require(len(questions) == 12 and images == expected, f"Incomplete episode: {path.name}")


def check_web(web):
    for name in ("css/app.css", "css/interval.css", "studio.js", "sound.js", "intro.js", *MEDIA):
        required(web, name)
    html = required(web, "index.html").read_text(encoding="utf-8-sig")
    # Match the actual script, preload and import-map values, not the unhashed aliases.
    links = re.findall(r'(?:src=|href=|:\s*)"((?:[.]/)?_framework/[a-zA-Z0-9_.-]+[.]js)"', html)
    require(any("blazor.webassembly" in link for link in links), "Missing Blazor bootstrap")
    for link in links:
        required(web, link)
    for pattern in ("dotnet*.js", "dotnet.native*.wasm", "Studio77.Client*.wasm"):
        require(any(p.is_file() and p.stat().st_size for p in (web / "_framework").glob(pattern)),
                f"Missing browser runtime component: {pattern}")


def check(root):
    inventory(root)
    for name in ("start.ps1", "SPELTEST.md", "Studio77.Server.dll", "Studio77.Domain.dll",
                 "Studio77.Server.deps.json"):
        required(root, name)
    commit = required(root, "VERSION.txt").read_text(encoding="utf-8-sig").rstrip("\r\n")
    require(re.fullmatch("[0-9a-fA-F]{40}", commit), "VERSION.txt must contain one 40-digit Git hash")
    check_runtime(root)
    check_web(root / "wwwroot")
    check_episodes(root, root / "wwwroot")
    print(f"STUDIO 77 package OK, commit {commit}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    try:
        check(parser.parse_args().folder.resolve())
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        parser.exit(1, f"Package validation failed: {error}\n")
