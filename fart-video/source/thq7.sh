#!/bin/bash
# pictures for the two thumbnails: thq7.sh <tag> <scale> <samples>
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate
VERT=1 TH=${TH:-1} python pw7.py out/$1v 1:2:1 0 1 $2 $3 > log/$1v.log 2>&1
TH=${TH:-1} python pw7.py out/$1w 1:2:1 0 1 $2 $3 > log/$1w.log 2>&1
echo THDONE >> log/$1w.log
