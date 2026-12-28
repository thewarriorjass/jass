#!/bin/bash
# moving draft of exactly the frames the edit uses (every 3rd frame, small) -> an/<scene>, old drafts are kept in an_old   draft7.sh <jobs>
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate; eval "$(python tl.py env)"; mkdir -p an log
one() { TH=1 nice -n 6 python "$1.py" "an/$1" "$2:$3:3" 0 1 .25 3 > "log/dr_$1_$2.log" 2>&1; echo "$1 $2 ok" >> log/draft7.log; }
export -f one
python -c "
import tl
for n,d,a,k in tl.SHOTS: print(d,a,a+k)" | xargs -P "$1" -L 1 bash -c 'one $0 $1 $2'
echo DRDONE >> log/draft7.log
