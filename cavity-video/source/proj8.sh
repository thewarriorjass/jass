#!/bin/bash
# proj8.sh <jobs> : all screen tracks -> track8.json
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate; eval "$(python tl.py env)"
printf '%s\n' c1 c2 c3 c7 c11 | xargs -P "$1" -I{} sh -c 'python proj8.py {} > log/pj_{}.log 2>&1'
python -c "
import json,glob; d={}
for f in sorted(glob.glob('tmp/tr_c*.json')): d.update(json.load(open(f)))
json.dump(d,open('track8.json','w')); print({k:len(v) for k,v in d.items()})"
