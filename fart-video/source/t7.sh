#!/bin/bash
# stills: t7.sh TAG threads scale spp shot:frame ...   -> out/TAG/<shot>/
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate; [ -f shots.json ] && eval "$(python tl.py env 2>/dev/null)"
T=$1; TH_=$2; S=$3; P=$4; shift 4
for x in "$@"; do s=${x%%:*}; f=${x##*:}; TH=$TH_ python "$s.py" "out/$T/$s" "$f:$((f+1)):1" 0 1 "$S" "$P" >> "log/$T.log" 2>&1; done; echo TDONE >> "log/$T.log"
