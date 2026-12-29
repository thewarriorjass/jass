#!/bin/bash
# sheet9.sh <out.jpg> t1 t2 ... : finished frames at film times, 8 in a row, two workers
cd "$(dirname "$0")" || exit 1; source ../venv/bin/activate; python mk_comp10.py; O=$1; shift; rm -f tmp/sh_*.jpg
printf '%s\n' "$@" | xargs -n 4 | nl -w3 -n rz | xargs -P 3 -I{} bash -c 'set -- {}; k=$1; shift; python cs10.py tmp/sh_$k.jpg 4 "$@" 2>&1 | grep -v WARN | tail -3'
python - "$O" <<'P'
import cv2,glob,numpy as np,sys
I=[cv2.imread(f) for f in sorted(glob.glob('tmp/sh_*.jpg'))]; 
if len(I)%2: I.append(I[0]*0)
cv2.imwrite(sys.argv[1],cv2.resize(np.vstack([np.hstack(I[k:k+2]) for k in range(0,len(I),2)]),None,fx=.52,fy=.52,interpolation=cv2.INTER_AREA),[1,90])
P
