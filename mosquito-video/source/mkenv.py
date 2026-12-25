"""bigger, smoother surroundings with lens discs on the bright spots"""
import cv2,numpy as np,sys
for n,d in (('forest',9),('sunrise',9),('sunset',7),('interior',7),('courtyard',7),('night',7)):
    a=cv2.imread(f'tex/env_{n}.hdr',-1); a=np.pad(a,((0,0),(32,32),(0,0)),mode='wrap'); a=cv2.resize(a,None,fx=2.5,fy=2.5,interpolation=cv2.INTER_CUBIC).clip(0,None); k=np.zeros((2*d+1,)*2,np.float32); cv2.circle(k,(d,d),d,1,-1,cv2.LINE_AA); k/=k.sum(); p=np.percentile(a,97); b=cv2.filter2D(np.minimum(a,p*14)**1.7,-1,k)**(1/1.7); b=cv2.GaussianBlur(b,(0,0),1.6); b=b[:,80:-80]; cv2.imwrite(f'tex/envb_{n}.hdr',b); print(n,b.shape)
