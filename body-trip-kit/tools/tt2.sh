#!/bin/bash
# like tt.sh but two at a time, light on memory
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate
export TAG="$1"; shift
one() { s="${1%%:*}"; f="${1##*:}"; TH=1 timeout 200 python "$s.py" "out/$TAG/$s" "$f:$((f+1)):1" 0 1 "${SC:-.4}" 4 2>&1 | grep -E "^s[0-9]|Error:|line [0-9]"; }
export -f one
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'one {}'
python sheet2.py "out/$TAG" "$@"
