"""Thumbnails: thumbnail_vertical.jpg (1080x1920) and thumbnail_wide.jpg (1280x720). args: vertical.png wide.png outdir"""
import sys,os,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+'/..'); sys.path.insert(0,HERE)
import hud; from gauge import gauge
rd=lambda p,s:cv2.resize(cv2.imread(p)[...,::-1].astype(np.float32)/255,s,interpolation=cv2.INTER_LANCZOS4)
def pop(a,sat=1.28,con=.42):
    a=np.clip(a+.55*(a-cv2.GaussianBlur(a,(0,0),2.2)),0,1); L=(a*np.array([.3,.59,.11],np.float32)).sum(-1,keepdims=True); a=np.clip(L+(a-L)*sat,0,1); a=a*(1-con)+a*a*(3-2*a)*con; b=cv2.GaussianBlur(np.clip(a-.75,0,1),(0,0),18); return np.clip(a+b*.5,0,1)
def shade(a,cx,cy,sx,sy,k): h,w=a.shape[:2]; y,x=np.mgrid[0:h,0:w].astype(np.float32); return a*(1-k*np.exp(-(((x-cx)/sx)**2+((y-cy)/sy)**2)))[...,None]
def save(a,p,s,q=93): a=cv2.resize(a,s,interpolation=cv2.INTER_AREA) if s!=(a.shape[1],a.shape[0]) else a; cv2.imwrite(p,(np.clip(a,0,1)*255+.5).astype(np.uint8)[...,::-1],[1,q])
V,Wd,O=sys.argv[1:4]
r0=rd(V,(1080,1920)); sm=cv2.medianBlur((np.clip(r0,0,1)*255).astype(np.uint8),31).astype(np.float32)/255; hsv=cv2.cvtColor(sm,cv2.COLOR_RGB2HSV); sky=((hsv[...,0]>195)&(hsv[...,0]<225)&(hsv[...,2]>.45)).astype(np.float32); sky[620:]=0; sky=cv2.GaussianBlur(cv2.erode(sky,np.ones((21,21))),(0,0),5)[...,None]; r0=r0*(1-sky)+cv2.GaussianBlur(sm,(0,0),6)*sky      # clean sky
v=shade(pop(r0),540,1480,900,420,.50); hud.paste(v,hud.text(("NEVER HOLD","*IT IN!*"),236,stroke=.085,lead=1.12),540,1500,1,1,-3); g=gauge(1.02,1.,.75); hud.paste(v,g,205,1130,1.0,1,-6); save(v,f'{O}/thumbnail_vertical.jpg',(1080,1920))
w=pop(rd(Wd,(1920,1080))); yy,xx=np.mgrid[0:1080,0:1920].astype(np.float32); gl=np.exp(-(((xx-1420)/420)**2+((yy-520)/520)**2))[...,None]; w=1-(1-np.clip(w,0,1))**(1+.75*gl); w=np.clip(w+(w-w.mean(-1,keepdims=True))*.22*gl,0,1)*(1+np.array([.05,-.055,.0],np.float32)*gl); w=shade(w,560,560,800,480,.42); hud.paste(w,hud.text(("NEVER","HOLD","*IT IN!*"),268,stroke=.085,lead=1.10),540,545,1,1,-3); hud.paste(w,gauge(1.02,1.,.75),1010,850,1.0,1,8); save(w,f'{O}/thumbnail_wide.jpg',(1280,720),94)
s=np.zeros((960,1900,3),np.float32); s[:,:540]=cv2.resize(v,(540,960),interpolation=cv2.INTER_AREA); s[:720,560:1840]=cv2.resize(w,(1280,720),interpolation=cv2.INTER_AREA); s[740:835,560:728]=cv2.resize(w,(168,95),interpolation=cv2.INTER_AREA); s[740:953,760:880]=cv2.resize(v,(120,213),interpolation=cv2.INTER_AREA); save(s,'../z.jpg',(1900,960))
