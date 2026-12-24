#!/bin/bash
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate
until grep -q ALLDONE fin/done.txt 2>/dev/null; do sleep 5; done
(TH=2 python s7b.py fin/thv 50:51:1 0 1 1.5 12; TH=2 python s7b.py fin/thv 42:43:1 0 1 1.5 12) > fin/thv.log 2>&1 &
(TH=2 python s10w.py fin/thw 58:59:1 0 1 1.5 12; TH=2 python s10w.py fin/thw 50:51:1 0 1 1.5 12) > fin/thw.log 2>&1 &
wait; echo THDONE >> fin/done.txt
