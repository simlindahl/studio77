#!/usr/bin/env bash
# Linux release check. Start only the freshly built repository artifact on loopback.
set -euo pipefail
root=$PWD
temp=$(mktemp -d)
folder="$temp/STUDIO 77"
cleanup() {
  if [[ -n ${server:-} ]]; then kill -- "-$server" 2>/dev/null || true; fi
  rm -rf -- "$temp"
}
trap cleanup EXIT
python -m zipfile -c "$temp/show.zip" artifacts/show/*
python -m zipfile -e "$temp/show.zip" "$folder"
python tests/package.py "$folder"
test "$(cat "$folder/VERSION.txt")" = "$(git rev-parse HEAD)"
mv "$folder/wwwroot/rune.webm" "$temp/"
if python tests/package.py "$folder"; then exit 1; fi
mv "$temp/rune.webm" "$folder/wwwroot/"
cd "$temp"
launcher=(pwsh -NoProfile -File "$folder/start.ps1")
"${launcher[@]}" -Address 127.0.0.1 -CheckOnly
if "${launcher[@]}" -Address 0.0.0.0 -CheckOnly; then exit 1; fi
export Show__Smoke=true Show__QuestionSeconds=3 Show__RevealSeconds=1
setsid "${launcher[@]}" -Address 127.0.0.1 -Port 5196 >server.log 2>&1 &
server=$!
for attempt in {1..100}; do
  if grep -Fq 'Now listening on: http://127.0.0.1:5196' server.log; then break; fi
  sleep .1
done
grep -Fq 'Now listening on: http://127.0.0.1:5196' server.log || { cat server.log; exit 1; }
python "$root/tests/live.py" ws://127.0.0.1:5196/show
