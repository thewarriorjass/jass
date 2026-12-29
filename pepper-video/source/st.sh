#!/bin/bash
# quick stills side by side: st.sh TAG scale spp scene:frame ...  -> out/TAG.jpg
cd "$(dirname "$0")" || exit 1; source ../venv/bin/activate; T=$1; S=$2; P=$3; shift 3
one() { s=${4%%:*}; f=${4##*:}; TH=1 python "$s.py" "out/$1/$s" "$f:$((f+1)):1" 0 1 "$2" "$3" > "log/$1_$s_$f.log" 2>&1 || tail -n 3 "log/$1_$s_$f.log" | cut -c1-300; }
export -f one
printf '%s\n' "$@" | xargs -P "${J:-4}" -L 1 bash -c 'one '"$T $S $P"' $0'
python - "$T" "$@" <<'P'
import cv2,numpy as np,sys
T,*A=sys.argv[1:]; I=[]
for a in A:
    s,f=a.split(':'); x=cv2.imread(f'out/{T}/{s}/{int(f):04d}.png')
    if x is None: print('missing',a); continue
    x=cv2.resize(x,(360,640)); cv2.putText(x,a,(6,18),0,.5,(255,255,255),1); I.append(x)
n=4 if len(I)>3 else len(I)
while len(I)%n: I.append(np.zeros((640,360,3),np.uint8))
cv2.imwrite(f'out/{T}.jpg',np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]),[1,90])
P
