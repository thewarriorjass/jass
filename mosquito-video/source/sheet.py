# sheet.py <out.jpg> <scene...>: 9 finished frames per scene, one row each
import cv2,numpy as np,sys,glob,os
def row(d,w=240,n=9):
    a=sorted(int(os.path.basename(x)[:4]) for x in glob.glob(f'fin/{d}/*.png')); F=[a[i] for i in np.linspace(0,len(a)-1,n).round().astype(int)]
    return np.hstack([cv2.putText(cv2.resize(cv2.imread(f'fin/{d}/{f:04d}.png'),(w,w*16//9),interpolation=cv2.INTER_AREA),d+' '+str(f),(6,20),0,.6,(255,255,255),2) for f in F])
cv2.imwrite(sys.argv[1],np.vstack([row(d) for d in sys.argv[2:]]),[1,90])
