"""side by side: python sh.py out.jpg TAG shot:frame ..."""
import sys,cv2,numpy as np
o,tag,*L=sys.argv[1:]; I=[]
for a in L:
    s,f=a.split(':'); i=cv2.imread(f'out/{tag}/{s}/{int(f):04d}.png'); 
    if i is None: print('missing',a); continue
    I.append(cv2.putText(cv2.resize(i,(540,960),interpolation=cv2.INTER_AREA),a,(8,24),0,.7,(255,255,255),2))
k=4 if len(I)>3 else len(I); I+= [I[0]*0]*((-len(I))%k); cv2.imwrite(o,np.vstack([np.hstack(I[j:j+k]) for j in range(0,len(I),k)]),[1,88])
