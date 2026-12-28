#!/bin/bash
# progress of the final render
cd "$(dirname "$0")"; T=$(grep -v '^#' final_list7.txt | awk '{s+=$3-$2}END{print s}'); D=$(ls fin/*/0*.png | wc -l); R=$(find fin -name '0*.png' -mmin -10 | wc -l); echo "$D of $T, $R in the last 10 min, left about $(( R>0 ? (T-D)*10/R : -1 )) min; $(for d in fin/g*; do echo -n "$(basename $d) $(ls $d | wc -l); "; done)"
