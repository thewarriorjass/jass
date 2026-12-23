"""Turn the stills into working layers: RGBA float sprites (premultiplied, black background removed) and plates."""
import cv2, numpy as np
rd=lambda p: cv2.imread(p)[...,::-1].astype(np.float32)/255
def cut(rgb,lo,hi,close=9,erode=0.0,soft=1.0):
    L=rgb.max(-1); m=(cv2.GaussianBlur(L,(0,0),1.2)>lo).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(close,close)))
    ff=np.pad(m,1); h,w=ff.shape; fl=ff.copy(); cv2.floodFill(fl,np.zeros((h+2,w+2),np.uint8),(0,0),2); solid=(fl!=2)[1:-1,1:-1].astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(solid); 
    if n>1: solid=(lab==1+np.argmax(st[1:,4])).astype(np.uint8)
    core=cv2.GaussianBlur(cv2.erode(solid,np.ones((3,3),np.uint8),iterations=2).astype(np.float32),(0,0),1.6*soft); core=np.clip(core*1.25-.1,0,1)
    near=cv2.dilate(solid,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41))).astype(np.float32); near=cv2.GaussianBlur(near,(0,0),6)
    a=np.maximum(core,np.clip((L-lo*.6)/(hi-lo*.6),0,1)*near); return np.dstack([np.minimum(rgb,a[...,None]) if False else rgb*np.clip(core[...,None]+ (1-core[...,None])*1,0,1),a])
def crop(s,pad=12):
    ys,xs=np.where(s[...,3]>.25); y0,y1,x0,x1=max(ys.min()-pad,0),ys.max()+pad,max(xs.min()-pad,0),xs.max()+pad; return s[y0:y1,x0:x1]
def save(n,s): np.save(f'src/{n}.npy',s.astype(np.float16)); print(n,s.shape)
if __name__=='__main__':
    def mid(p,w): im=rd(p); c=im.shape[1]//2; return im[:,c-w//2:c+w//2]
    save('wbc1',crop(cut(rd('src/wbc1.png'),.05,.25)))
    save('wbc2',crop(cut(mid('img/wbc2.png',1660),.05,.25))); save('dead',crop(cut(mid('img/dead.png',1660),.05,.22))); save('claw',crop(cut(mid('img/claw.png',1660),.05,.22)))
    save('germs',crop(cut(rd('src/germs.png'),.06,.25,5))); save('pus',crop(cut(rd('src/pus.png'),.05,.2)))
    sp=rd('src/splinter.png'); save('splinter',crop(cut(sp,.035,.14,7)))
    import os; os.system('ls -la img/cleanfinger.png img/cleanbutton.png')
    names=['wbc1','wbc2','dead','claw','germs','pus','splinter']; T=[]
    for n in names:
        s=np.load(f'src/{n}.npy').astype(np.float32); s=cv2.resize(s,None,fx=420/s.shape[0]*(.5 if n=='splinter' else 1),fy=420/s.shape[0]*(.5 if n=='splinter' else 1),interpolation=cv2.INTER_AREA); b=np.array([.62,.16,.15]); c=s[...,:3]+b*(1-s[...,3:]); 
        if c.shape[0]<420: c=np.pad(c,((0,420-c.shape[0]),(0,0),(0,0)))
        T.append(c[:420])
    r1=np.hstack(T[:4]); r2=np.hstack(T[4:]); W=max(r1.shape[1],r2.shape[1]); f=lambda r:np.pad(r,((0,0),(0,W-r.shape[1]),(0,0))); cv2.imwrite('cuts.jpg',(np.vstack([f(r1),f(r2)]).clip(0,1)*255)[...,::-1])
