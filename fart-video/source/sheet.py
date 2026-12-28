"""sheet.py <out> <height> <cols> files... : contact sheet"""
import sys,cv2,numpy as np
o,H,cols=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); I=[]
for f in sys.argv[4:]: a=cv2.imread(f); a=cv2.resize(a,(int(a.shape[1]*H/a.shape[0]),H),interpolation=cv2.INTER_AREA); cv2.putText(a,'/'.join(f.split('/')[-2:])[:-4],(6,20),0,.55,(0,0,0),3); cv2.putText(a,'/'.join(f.split('/')[-2:])[:-4],(6,20),0,.55,(255,255,255),1); I.append(a)
while len(I)%cols: I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+cols]) for k in range(0,len(I),cols)]))
