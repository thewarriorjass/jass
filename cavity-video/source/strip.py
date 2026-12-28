import cv2,glob,sys,numpy as np
out=sys.argv[1]; per=int(sys.argv[2]); rows=[]
for a in sys.argv[3:]:
    F=sorted(glob.glob(f'{a}/[0-9]*.png')); idx=np.linspace(0,len(F)-1,min(per,len(F))).astype(int); I=[cv2.resize(cv2.imread(F[i]),(180,320)) for i in idx]
    for im,i in zip(I,idx): cv2.putText(im,F[i][-8:-4],(4,14),0,.42,(255,255,255),1)
    while len(I)<per: I.append(np.zeros((320,180,3),np.uint8))
    rows.append(np.hstack(I))
cv2.imwrite(out,np.vstack(rows),[1,88])
