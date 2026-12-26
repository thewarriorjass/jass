#!/bin/bash
# one full-size frame per scene into fin/: keyf.sh scene:frame ...
cd "$(dirname "$0")"; source ../venv/bin/activate; eval "$(python tl.py env)"
one(){ s=${1%%:*}; f=${1##*:}; mkdir -p fin/$s; TH=1 python $s.py fin/$s $f:$((f+1)):1 0 1 .9 5 >> log/key_$s.log 2>&1; grep "^$s " log/key_$s.log | tail -1; }
export -f one; printf '%s\n' "$@" | xargs -P 4 -I{} bash -c 'one {}' > log/keyf.log 2>&1; echo KEYDONE >> log/keyf.log
