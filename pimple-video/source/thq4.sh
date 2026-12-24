#!/bin/bash
# high resolution pictures for the two thumbnails
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate
(TH=2 python p10.py fin/thv 43:44:1 0 1 1.5 14 > fin/thv.log 2>&1) &
(TH=2 python p10w.py fin/thw 43:44:1 0 1 1.5 14 > fin/thw.log 2>&1) &
wait; echo THDONE >> fin/done.txt
