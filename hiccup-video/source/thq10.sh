#!/bin/bash
# thq10.sh <tag> <scale> <samples>: both thumbnail pictures side by side
cd "$(dirname "$0")" || exit 1; source ../venv/bin/activate; eval "$(python tl.py env)"; F=${F:-112}; export F
VERT=1 TH=${TH:-1} python pw10.py out/$1v $F:$((F+1)):1 0 1 $2 $3 > log/$1v.log 2>&1 &
TH=${TH:-1} python pw10.py out/$1w $F:$((F+1)):1 0 1 $2 $3 > log/$1w.log 2>&1 & wait
echo THDONE >> log/$1w.log
