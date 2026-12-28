#!/usr/bin/env bash
# Run after building Studio77.Schedule in Release. Use timeout 20 for stalled transitions.
set -euo pipefail

schedule=(dotnet tools/Studio77.Schedule/bin/Release/net10.0/Studio77.Schedule.dll shows/kvall.json --repetera)
if "${schedule[@]}" 60:00 </dev/null; then
    echo "Start efter programslut accepterades" >&2
    exit 1
else
    test "$?" -eq 2
fi

paused=$(printf '\n\nq\n' | "${schedule[@]}" 15:00)
grep -F '15:00  Spelar · Akt 2 · Gissa introt' <<<"$paused"
test "$(grep -Fc '15:00  Paus · Akt 2 · Gissa introt' <<<"$paused")" -eq 2
grep -F 'Återuppta med --repetera 15:00' <<<"$paused"

# Keep stdin open until the clock itself changes act or finishes.
transition_test() {
    coproc SHOW { "${schedule[@]}" "$1"; }
    local pid=$SHOW_PID input=${SHOW[1]} output=${SHOW[0]}
    printf '\n' >&"$input"
    grep -Fm1 "$2" <&"$output"
    if [[ "$1" != "59:59" ]]; then
        printf 'q\n' >&"$input"
    fi
    wait "$pid"
}

transition_test 14:59 '15:00  Spelar · Akt 2 · Gissa introt · Omgång 1 · Svar'
transition_test 59:59 '60:00  Repetitionen är slut.'
