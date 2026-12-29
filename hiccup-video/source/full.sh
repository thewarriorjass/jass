#!/bin/bash
# full.sh <folder> scene:frame ... : single frames at final size, four at a time
cd "$(dirname "$0")" || exit 1; source ../venv/bin/activate; eval "$(python tl.py env)"; T=$1; shift
printf '%s\n' "$@" | xargs -P 4 -I{} bash -c 'x={}; s=${x%%:*}; f=${x##*:}; TH=1 python $s.py '"$T"'/$s $f:$((f+1)):1 0 1 .85 4 > log/full_$s.$f.log 2>&1'; echo FULLDONE
