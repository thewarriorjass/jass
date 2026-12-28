#!/bin/bash
# thq7b.sh <tag> <scale> <samples>: both thumbnail pictures with the final framing
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate
VERT=1 LENS=${VL:-37} SY=${VSY:-.09} TH=${TH:-1} python pw7.py out/$1v 1:2:1 0 1 $2 $3 > log/$1v.log 2>&1
LENS=${WL:-50} SX=${WSX:--.41} SY=${WSY:--.03} TH=${TH:-1} python pw7.py out/$1w 1:2:1 0 1 $2 $3 > log/$1w.log 2>&1
echo THDONE >> log/$1w.log
