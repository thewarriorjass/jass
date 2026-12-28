"""Thumbnails: thumbnail_vertical.jpg (1080x1920) and thumbnail_wide.jpg (1280x720). args: vertical.png wide.png outdir"""
import sys,os,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import hud
rd=lambda p,s:np.clip(cv2.resize(cv2.imread(p)[...,::-1].astype(np.float32)/255,s,interpolation=cv2.INTER_LANCZOS4),0,1)**float(os.environ.get("GAM",".84"))
def pop(a,sat=1.34,con=.52):
    a=np.clip(a+.55*(a-cv2.GaussianBlur(a,(0,0),2.2)),0,1); L=(a*np.array([.3,.59,.11],np.float32)).sum(-1,keepdims=True); a=np.clip(L+(a-L)*sat,0,1); a=a*(1-con)+a*a*(3-2*a)*con; b=cv2.GaussianBlur(np.clip(a-.75,0,1),(0,0),18); return np.clip(a+b*.4,0,1)
def shade(a,cx,cy,sx,sy,k): h,w=a.shape[:2]; y,x=np.mgrid[0:h,0:w].astype(np.float32); return a*(1-k*np.exp(-(((x-cx)/sx)**2+((y-cy)/sy)**2)))[...,None]
def save(a,p,s,q=93): a=cv2.resize(a,s,interpolation=cv2.INTER_AREA) if s!=(a.shape[1],a.shape[0]) else a; cv2.imwrite(p,(np.clip(a,0,1)*255+.5).astype(np.uint8)[...,::-1],[1,q])
def arrow(a,x0,y0,x1,y1,w=26,col=(1.,.84,.04)):
    d=np.array([x1-x0,y1-y0],float); L=np.hypot(*d); d/=L; n=np.array([-d[1],d[0]]); p=lambda s,o: np.array([x0,y0])+d*s+n*o; hd=w*2.6
    P=np.array([p(0,w/2),p(L-hd,w/2),p(L-hd,w*1.45),p(L,0),p(L-hd,-w*1.45),p(L-hd,-w/2),p(0,-w/2)]); m=np.zeros(a.shape[:2],np.uint8); cv2.fillPoly(m,[np.round(P*16).astype(np.int32)],255,cv2.LINE_AA,4); m=m.astype(np.float32)/255
    o=np.clip(cv2.GaussianBlur(cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))),(0,0),1.2),0,1)[...,None]; m=m[...,None]; return (a*(1-o))*(1-m)+np.array(col,np.float32)*m
V,Wd,O=sys.argv[1:4]; YEL=(255,214,10)
import smoke
def gas(a,x0,y_,k,seed=1,t=.7):
    '''green cloud creeping up from the bottom; a is 1080x1920 or 1920x1080'''
    h,w=a.shape[:2]
    if h>w: return smoke.cloud(a,t,np.clip((smoke.yy-y_)/60,0,1)*k,seed=seed,rise=10,top=.95)
    c=np.zeros((1920,1080,3),np.float32); al=1-smoke.cloud(c+1.,t,np.clip((smoke.yy-y_)/60,0,1)*k,seed=seed,cols=((0,0,0),)*3,top=.95)[...,:1]; g=smoke.cloud(c,t,np.clip((smoke.yy-y_)/60,0,1)*k,seed=seed,top=.95); f=1080/1920; q=lambda z:cv2.resize(z,(1080,1920)); A=cv2.resize(al[840:,:,0],(1920,1080)); G=cv2.resize(g[840:],(1920,1080)); return a*(1-A[...,None])+G
TX=tuple(os.environ.get('TX',"WHO|*FARTED?*").split('|'))
v=gas(shade(pop(rd(V,(1080,1920)),1.20,.40),540,330,820,360,.34),0,float(os.environ.get('GV','185')),.9); hud.paste(v,hud.text(TX,int(os.environ.get('VS','250')),stroke=.095,lead=1.08),540,int(os.environ.get('VY','330')),1,1,-4); save(v,f'{O}/thumbnail_vertical.jpg',(1080,1920))
w=gas(shade(pop(rd(Wd,(1920,1080)),1.20,.40),560,520,760,560,.30),0,float(os.environ.get('GW','200')),.9); hud.paste(w,hud.text(TX,int(os.environ.get('WS','232')),stroke=.095,lead=1.10),int(os.environ.get('WX','560')),int(os.environ.get('WYT','520')),1,1,-4); save(w,f'{O}/thumbnail_wide.jpg',(1280,720),94)
s=np.zeros((960,1900,3),np.float32); s[:,:540]=cv2.resize(v,(540,960),interpolation=cv2.INTER_AREA); s[:720,560:1840]=cv2.resize(w,(1280,720),interpolation=cv2.INTER_AREA); s[740:835,560:728]=cv2.resize(w,(168,95),interpolation=cv2.INTER_AREA); s[740:953,760:880]=cv2.resize(v,(120,213),interpolation=cv2.INTER_AREA); save(s,HERE+'/../z.jpg',(1900,960))
