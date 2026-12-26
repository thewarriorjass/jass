"""strip of finished frames: rs.py <folder> <out.jpg> <cols> <from> <to> <step>"""
import sys,cv2,numpy as np,os
d,o,n,a,b,s=sys.argv[1],sys.argv[2],*[int(x) for x in sys.argv[3:7]]; I=[]
for f in range(a,b,s):
    p=f'{d}/{f:05d}.png'
    if not os.path.exists(p): continue
    im=cv2.resize(cv2.imread(p),(270,480),interpolation=cv2.INTER_AREA); cv2.putText(im,f'{f} {f/30:.2f}',(4,474),0,.45,(255,255,255),1); I.append(im)
while len(I)%n: I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+n]) for k in range(0,len(I),n)]),[1,86])
