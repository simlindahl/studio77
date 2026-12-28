#!/usr/bin/env bash
# Run from the repository root after publish.ps1 and installation of browser dependencies.
set -euo pipefail
mkdir -p artifacts/rehearsal
cd artifacts/show
Show__Smoke=false Show__QuestionSeconds=6 Show__RevealSeconds=5 \
  dotnet Studio77.Server.dll --urls http://127.0.0.1:0 >../rehearsal/server.log 2>&1 &
server=$!
trap 'kill "$server" 2>/dev/null || true' EXIT
cd ../..
for attempt in {1..100}; do
  kill -0 "$server"
  url=$(sed -n 's|.*Now listening on: \(http://127.0.0.1:[0-9]*\).*|\1|p' artifacts/rehearsal/server.log)
  if [[ -n "$url" ]]; then break; fi
  sleep .1
done
export STUDIO_TEST_URL="${url:?Server did not start}/"
curl -fsS "$STUDIO_TEST_URL" -o /dev/null
for episode in 0 1; do
  FULL_SHOW=0 ENCORE=$episode python -u tests/screens.py >"artifacts/rehearsal/$episode.log" 2>&1 &
  jobs[$episode]=$!
done
status=0
for episode in 0 1; do
  wait "${jobs[$episode]}" || status=1
  cat "artifacts/rehearsal/$episode.log"
done
if ((status)); then exit "$status"; fi
awk '/^Began / { if ($2 > latest) latest=$2; starts++ }
     /^Finished / { if (!first || $2 < first) first=$2; ends++ }
     END { print "Overlap in seconds", first-latest; exit !(starts==2 && ends==2 && first-latest>100) }' \
  artifacts/rehearsal/{0,1}.log
