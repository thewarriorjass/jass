#!/bin/bash
# final frames, exact ranges used in the edit; args: shot from to part scale
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate
job() { TH=1 nice -n 12 python "$1.py" "fin/$1" "$2:$3:1" "$4" 2 "$5" 4 >> "fin/$1.log" 2>&1; }
export -f job
while read -r s a b sc; do echo "$s $a $b 0 $sc"; echo "$s $a $b 1 $sc"; done <<'L' | xargs -P 4 -L 1 bash -c 'job $0 $1 $2 $3 $4'
s2 0 63 .9
s1 0 88 .9
s10g 1 100 .9
s3 2 48 .9
s9 0 29 .75
s4b 2 42 .9
s12 0 126 .9
s11b 0 90 .9
s4 0 86 .75
s7b 0 23 .9
s7b 31 54 .9
s7b 61 100 .9
s6 0 45 .75
s5 2 38 .75
s7 1 57 .75
s11 0 62 .9
L
echo ALLDONE > fin/done.txt
