import bpy,numpy as np,cv2,glob,os
O=[]
for f in sorted(glob.glob('venv/lib/python3.13/site-packages/bpy/5.3/datafiles/studiolights/world/*.exr')):
    im=bpy.data.images.load(os.path.abspath(f)); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1,:,:3]; n=os.path.basename(f)[:-4]
    cv2.imwrite(f'mz/tex/env_{n}.hdr',a[...,::-1]); g=a/np.percentile(a,80)*.7; O.append(cv2.putText((np.clip(cv2.resize(g,(800,400),interpolation=cv2.INTER_AREA),0,1)**.45*255).astype(np.uint8)[...,::-1].copy(),f'{n} {w}x{h}',(10,30),0,1,(0,0,255),2))
g=cv2.imread('mz/tex/garden2.hdr',-1); O.append((np.clip(cv2.resize(g,(800,400)),0,1)**.45*255).astype(np.uint8)); O.append(O[-1]*0)
cv2.imwrite('z.jpg',np.vstack([np.hstack(O[k:k+2]) for k in range(0,len(O)//2*2,2)]))
