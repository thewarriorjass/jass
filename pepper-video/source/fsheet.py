"""fsheet.py <frames dir> <out.jpg> <columns> <height> f1 f2 ...: sheet of finished frames with their numbers"""
import sys,cv2,numpy as np
d,o,c,h=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); I=[]
for f in sys.argv[5:]:
    a=cv2.imread(f'{d}/{int(f):05d}.jpg'); a=cv2.resize(a,(h*9//16,h),interpolation=cv2.INTER_AREA); cv2.putText(a,f'{int(f)} {int(f)/30:.1f}s',(6,18),0,.5,(255,255,255),2); cv2.putText(a,f'{int(f)} {int(f)/30:.1f}s',(6,18),0,.5,(0,0,0),1); I.append(a)
while len(I)%c: I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]),[1,90])
