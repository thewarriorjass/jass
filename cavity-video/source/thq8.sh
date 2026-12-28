#!/bin/bash
# thq8.sh <tag> <scale> <samples>: both thumbnail pictures with the final framing
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate; eval "$(python tl.py env)"; F=${F:-88}
VERT=1 LENS=${VL:-34} SY=${VSY:-.12} TH=${TH:-1} python pw8.py out/$1v $F:$((F+1)):1 0 1 $2 $3 > log/$1v.log 2>&1
LENS=${WL:-44} SX=${WSX:--.40} SY=${WSY:-0} TH=${TH:-1} python pw8.py out/$1w $F:$((F+1)):1 0 1 $2 $3 > log/$1w.log 2>&1
echo THDONE >> log/$1w.log
