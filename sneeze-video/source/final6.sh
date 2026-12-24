#!/bin/bash
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate
until grep -q S7B2DONE fin/done.txt 2>/dev/null; do sleep 3; done
TH=2 nice -n 12 python s7b.py fin/s7b2 100:110:1 0 1 .9 4 >> fin/s7b2.log 2>&1
echo HOLDDONE >> fin/done.txt
