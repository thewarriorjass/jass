"""graded contact sheet of test stills: python sheet3.py out/TAG shot:frame ..."""
import cv2,sys,os,numpy as np
d,P=sys.argv[1],sys.argv[2:]; per=8 if len(P)>6 else len(P); w=300 if per>6 else 400; h=w*16//9; I=[]
def g(a,sat=1.18,con=.32): a=np.clip(a+.5*(a-cv2.GaussianBlur(a,(0,0),1.2)),0,1); L=(a*np.array([.11,.59,.30],np.float32)).sum(-1,keepdims=True); a=np.clip(L+(a-L)*sat,0,1); return a*(1-con)+a*a*(3-2*a)*con
for p in P:
    s,f=p.split(':'); q=f'{d}/{s}/{int(f):04d}.png'; im=(g(cv2.resize(cv2.imread(q),(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255)*255).astype(np.uint8).copy() if os.path.exists(q) else np.zeros((h,w,3),np.uint8); cv2.putText(im,p,(6,18),0,.5,(255,255,255),1); I.append(im)
while len(I)%per: I.append(np.zeros((h,w,3),np.uint8))
cv2.imwrite('../z.jpg',np.vstack([np.hstack(I[i:i+per]) for i in range(0,len(I),per)]),[1,90])
