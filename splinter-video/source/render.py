"""python render.py [t0 t1]  -> fr/00000.png ...  (30 fps, 723 frames). Skips frames that already exist."""
import sys,os,time,cv2
from multiprocessing import Pool
import shots
def one(i):
    p=f'fr/{i:05d}.png'; f=shots.frame(i); cv2.imwrite(p+'.tmp.png',(f.clip(0,1)*255+.5).astype('uint8')[...,::-1],[cv2.IMWRITE_PNG_COMPRESSION,1]); os.replace(p+'.tmp.png',p); return i
if __name__=='__main__':
    a,b=(float(x) for x in sys.argv[1:3]) if len(sys.argv)>2 else (0,24.1); fr=[i for i in range(round(a*30),min(723,round(b*30))) if not os.path.exists(f'fr/{i:05d}.png')]; shots.load(); cv2.setNumThreads(1); t=time.time()
    with Pool(4) as p:
        for n,i in enumerate(p.imap_unordered(one,fr,chunksize=1),1):
            if n%40==0: print(n,len(fr),round(time.time()-t),flush=True)
    print('done',len(fr),round(time.time()-t),flush=True)
