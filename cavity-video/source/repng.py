"""Losslessly repack finished frames so they take less disk. python repng.py <folder> [once]   Only files that have been still for 20 s; pixels are compared before the swap."""
import sys,glob,os,time,cv2,numpy as np; cv2.setNumThreads(1); seen=set()
while True:
    for f in glob.glob(sys.argv[1]+'/*/[0-9]*.png'):
        if f in seen or time.time()-os.path.getmtime(f)<20: continue
        a=cv2.imread(f,-1)
        if a is None: continue
        seen.add(f)
        if os.path.getsize(f)<a.size*.97: continue
        t=os.path.dirname(f)+'/.t_'+os.path.basename(f); cv2.imwrite(t,a,[cv2.IMWRITE_PNG_COMPRESSION,5]); b=cv2.imread(t,-1)
        if b is not None and np.array_equal(a,b) and os.path.getsize(t)<os.path.getsize(f): os.replace(t,f)
        else: os.remove(t)
    if len(sys.argv)>2 or os.path.exists(sys.argv[1]+'/STOPREPNG'): break
    time.sleep(15)
