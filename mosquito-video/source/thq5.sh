#!/bin/bash
# high resolution pictures for the two thumbnails
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate; eval "$(python tl.py env)"
(VERT=1 LENS=19.5 SX=-.155 SY=.02 TH=${1:-2} python pw.py out/thv 55:56:1 0 1 1.5 14 > log/thv.log 2>&1) &
(SX=.385 TH=${1:-2} python pw.py out/thw 55:56:1 0 1 1.5 14 > log/thw.log 2>&1) &
wait; echo THDONE >> log/thv.log
