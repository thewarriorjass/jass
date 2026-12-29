#!/bin/bash
# thq10.sh <tag> <scale> <samples>: both thumbnail pictures side by side
cd "$(dirname "$0")" || exit 1; source ../venv/bin/activate; eval "$(python tl.py env)"; export F=112
VERT=1 HB=2.9,-7,-2.6 CAM=-1.8,-24,-6,0,-.2 TH=${TH:-2} python pw10.py out/$1v 112:113:1 0 1 $2 $3 > log/$1v.log 2>&1 &
HB=3.0,-7,-2.9 CAM=-1.6,-22,-5,.1,-1.0 SX=-.40 TH=${TH:-2} python pw10.py out/$1w 112:113:1 0 1 $2 $3 > log/$1w.log 2>&1 & wait
echo THDONE >> log/$1w.log
