"""film strips of drafts: st6.py <out.jpg> scene[:from:to] ... (an/<scene>, every 2nd draft frame)"""
import sys,glob,cv2,numpy as np
o=sys.argv[1]; R=[]
for a in sys.argv[2:]:
    p=a.split(':'); s=p[0]; F=sorted(glob.glob(f'an/{s}/[0-9]*.png')); lo,hi=(int(p[1]),int(p[2])) if len(p)>2 else (0,9999); F=[f for f in F if lo<=int(f[-8:-4])<=hi]; k=max(1,-(-len(F)//14)); I=[]
    for f in F[::k][:14]: i=cv2.imread(f); i=cv2.resize(i,(180,320)); cv2.putText(i,f"{s} {int(f[-8:-4])}",(4,16),0,.45,(255,255,255),1); I.append(i)
    while len(I)<14: I.append(np.zeros((320,180,3),np.uint8))
    R.append(np.hstack(I))
cv2.imwrite(o,np.vstack(R)); print([r.shape for r in R])
