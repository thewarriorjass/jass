#!/bin/bash
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate
until grep -q ALLDONE fin/done.txt 2>/dev/null; do sleep 3; done
for p in 0 1; do TH=1 nice -n 12 python s7.py fin/s7c 1:58:1 $p 2 .8 4 >> fin/s7c.log 2>&1 & done
wait; echo S7CDONE >> fin/done.txt
