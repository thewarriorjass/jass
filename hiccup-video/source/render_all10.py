"""python render_all9.py <out folder> <part> <parts> [first last]: finished frames -> high quality JPG (4:4:4). Restartable."""
import sys,os,numpy as np,cv2; cv2.setNumThreads(1)
import comp10 as comp
_s=comp.src
def src(d,f):
    if not os.path.exists(f"{comp.HERE}/fin/{d}/{f:04d}.png"): open(f"{comp.HERE}/log/miss10.txt","a").write(f"{d} {f}\n")
    return _s(d,f)
comp.src=src
o,p,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); a,b=(int(x) for x in sys.argv[4:6]) if len(sys.argv)>5 else (0,comp.NF); os.makedirs(o,exist_ok=True)
I=list(range(a,b)); k=-(-len(I)//n)
for i in I[p*k:(p+1)*k]:
    f=f'{o}/{i:05d}.jpg'
    if os.path.exists(f): continue
    im=(np.clip(comp.frame(i),0,1)*255+.5).astype(np.uint8)[...,::-1]; cv2.imwrite(f'{o}/.{i:05d}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,97,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); os.replace(f'{o}/.{i:05d}.jpg',f)
print('PART',p,'done',flush=True)
