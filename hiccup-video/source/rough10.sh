#!/bin/bash
# rough cut from whatever frames exist: rough9.sh <folder> <out.mp4>
cd "$(dirname "$0")" || exit 1; source ../venv/bin/activate
for p in 0 1 2 3; do nice -n 8 python render_all10d.py "$1" $p 4 > "log/$1_$p.log" 2>&1 & done; wait
./encode10.sh "$1" "$2" 24 > "log/$1_enc.log" 2>&1; python flash.py "$2" > "log/$1_flash.log" 2>&1; echo RCDONE >> "log/$1_enc.log"
