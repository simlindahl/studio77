#!/usr/bin/env bash
# One fresh game process for each trial, without registry writes.
set -euo pipefail
image=$1
test "$(docker image inspect -f '{{.Config.User}}' "$image")" -gt 0
for cpu in 0.5 0.25; do
  start=$(date +%s%3N)
  cid=$(docker run --rm -d --cpus="$cpu" --memory=512m --memory-swap=512m \
    -p 127.0.0.1:5187:8080 "$image")
  trap 'docker logs --tail 20 "$cid"; docker rm -f "$cid" >/dev/null' EXIT
  for i in {1..120}; do
    if curl -fsS http://127.0.0.1:5187/healthz >/dev/null 2>&1; then break; fi
    sleep .25
  done
  curl -fsS http://127.0.0.1:5187/healthz -o /dev/null
  echo "CPU $cpu local startup $(( $(date +%s%3N) - start )) ms"
  curl -fsS http://127.0.0.1:5187/ -o /dev/null
  curl -fsS http://127.0.0.1:5187/rune.webm -o /dev/null
  timeout 90 python -B -u tests/cloud_load.py
  docker stats --no-stream --format 'After test {{.MemUsage}}' "$cid"
  docker rm -f "$cid" >/dev/null
  trap - EXIT
done
