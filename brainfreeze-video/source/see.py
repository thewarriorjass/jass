"""contact sheet of a still test: see.py <out.jpg> <TAG> [height]"""
import sys,glob,cv2,numpy as np
o,t=sys.argv[1:3]; H=int(sys.argv[3]) if len(sys.argv)>3 else 800
F=sorted(glob.glob(f'out/{t}/*/[0-9]*.png')); I=[]
for f in F: a=cv2.imread(f); a=cv2.resize(a,(int(a.shape[1]*H/a.shape[0]),H),interpolation=cv2.INTER_AREA); cv2.putText(a,'/'.join(f.split('/')[-2:])[:-4],(6,20),0,.6,(255,255,255),2); I.append(a)
cv2.imwrite(o,np.hstack(I)); print(len(I))
