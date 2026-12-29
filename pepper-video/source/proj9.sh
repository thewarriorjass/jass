#!/bin/bash
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate; eval "$(python tl.py env)"
printf '%s\n' r1 r3 r4 r12 | xargs -P "$1" -I{} sh -c 'python proj9.py {} > log/pj_{}.log 2>&1'
python -c "
import json,glob; d={}
for f in sorted(glob.glob('tmp/tr_r*.json')): d.update(json.load(open(f)))
json.dump(d,open('track9.json','w')); print({k:len(v) for k,v in d.items()})"
