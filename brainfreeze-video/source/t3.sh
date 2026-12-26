#!/bin/bash
# test frames in the background, three at a time: t3.sh TAG shot:frame ...   (SC size, SPP samples)
cd "$(dirname "$0")"; source ../venv/bin/activate; export TAG=$1; shift; mkdir -p log out/$TAG
one(){ s=${1%%:*}; f=${1##*:}; rm -f out/$TAG/$s/$(printf %04d $f).png; TH=1 nice -n 5 timeout 280 python $s.py out/$TAG/$s $f:$((f+1)):1 0 1 ${SC:-.6} ${SPP:-5} 2>&1 | grep -v CUEW | grep -E "^[pq][0-9a-z]+ |Error|line [0-9]|built" | sed "s/^/$1 /"; }
export -f one; printf '%s\n' "$@" | xargs -P ${PP:-2} -I{} bash -c 'one {}' > log/t3_$TAG.log 2>&1; echo DONE >> log/t3_$TAG.log
