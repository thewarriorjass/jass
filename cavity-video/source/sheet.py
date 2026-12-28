"""sheet.py out.jpg height img..."""
import sys,cv2,numpy as np
H=int(sys.argv[2]); I=[]
for f in sys.argv[3:]:
    a=cv2.imread(f); a=cv2.resize(a,(int(a.shape[1]*H/a.shape[0]),H),interpolation=cv2.INTER_AREA); cv2.putText(a,'/'.join(f.split('/')[-2:])[:-4],(6,18),0,.5,(255,255,255),1); I.append(a)
cv2.imwrite(sys.argv[1],np.hstack(I),[1,90])
