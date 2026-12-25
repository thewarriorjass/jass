"""python render_all.py <out folder> <part> <parts> [first last]: composited frames -> PNG"""
import sys,os,numpy as np,cv2; cv2.setNumThreads(1)
import comp5 as comp
o,p,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); a,b=(int(x) for x in sys.argv[4:6]) if len(sys.argv)>5 else (0,comp.NF); os.makedirs(o,exist_ok=True)
I=list(range(a,b)); k=-(-len(I)//n)      # contiguous blocks keep the frame cache useful
for i in I[p*k:(p+1)*k]:
    f=f'{o}/{i:05d}.png'
    if os.path.exists(f): continue
    im=(np.clip(comp.frame(i),0,1)*255+.5).astype(np.uint8)[...,::-1]; cv2.imwrite(f'{o}/.{i:05d}.png',im,[16,1]); os.replace(f'{o}/.{i:05d}.png',f)
