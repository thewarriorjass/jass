"""contact sheet of composited frames at given film times: cs6.py <out.jpg> <columns> t1 t2 ..."""
import sys,numpy as np,cv2,comp10 as c
o,n=sys.argv[1],int(sys.argv[2]); I=[]
for t in sys.argv[3:]:
    i=min(int(float(t)*30),c.NF-1); im=(np.clip(c.frame(i),0,1)*255).astype(np.uint8)[...,::-1]; im=cv2.resize(im,(504,896),interpolation=cv2.INTER_AREA); cv2.putText(im,f'{t} {c.shot(i)[0]}',(4,890),0,.5,(255,255,255),1); I.append(im)
while len(I)%n: I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+n]) for k in range(0,len(I),n)]),[1,88])
