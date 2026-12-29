#!/bin/bash
# moving draft of exactly the frames the edit uses (every STEP-th frame, small) -> an/<scene>   draft8.sh <jobs> <step> [scenes]
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate; eval "$(python tl.py env)"; mkdir -p an log; J=$1; S=$2; shift 2
one() { TH=1 nice -n 6 python "$1.py" "an/$1" "$2:$3:$4" 0 1 .25 3 > "log/dr_$1_$2.log" 2>&1; echo "$1 $2 ok" >> log/draft10.log; }
export -f one
python -c "
import tl,sys; A=sys.argv[2:]
for n,d,a,k in tl.SHOTS:
    if not A or d in A or n in A: print(d,a,a+k,sys.argv[1])" "$S" "$@" | xargs -P "$J" -L 1 bash -c 'one $0 $1 $2 $3'
echo DRDONE >> log/draft10.log
