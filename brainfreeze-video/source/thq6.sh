#!/bin/bash
# pictures for the two thumbnails: thq6.sh <tag> <scale> <samples>
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate; eval "$(python tl.py env)"; F=${F:-186}
VERT=1 TH=${TH:-1} python pw6.py out/$1v $F:$((F+1)):1 0 1 $2 $3 > log/$1v.log 2>&1 &
TH=${TH:-1} python pw6.py out/$1w $F:$((F+1)):1 0 1 $2 $3 > log/$1w.log 2>&1 &
wait; echo THDONE >> log/$1v.log
