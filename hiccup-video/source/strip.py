"""strip.py <out.jpg> <per row> <width> files..."""
import cv2,sys,numpy as np
o,n,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); J=[]
for f in sys.argv[4:]: a=cv2.imread(f); a=cv2.resize(a,(w,w*16//9)); cv2.putText(a,f.split('/')[-2]+' '+f[-7:-4],(4,18),0,.5,(255,255,255),1,cv2.LINE_AA); J.append(a)
while len(J)%n: J.append(J[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(J[i:i+n]) for i in range(0,len(J),n)]))
