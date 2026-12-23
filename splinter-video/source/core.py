"""Compositing helpers. Scene coordinates are 1080x1920; a camera (zoom, look point, roll, shake) maps them to the screen."""
import cv2, numpy as np, os
cv2.setNumThreads(1)
W,H=1080,1920; HERE=os.path.dirname(os.path.abspath(__file__))
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
rd=lambda p: cv2.imread(f'{HERE}/{p}')[...,::-1].astype(np.float32)/255
spr=lambda n: np.load(f'{HERE}/src/{n}.npy').astype(np.float32)
def ss(a,b,x): u=np.clip((x-a)/(b-a),0,1); return u*u*(3-2*u)
def lerp(a,b,u): return a+(b-a)*u
def kf(t,*k):
    """smooth keyframes: (time,value)..."""
    if t<=k[0][0]: return k[0][1]
    for (a,x),(b,y) in zip(k,k[1:]):
        if t<=b: return x+(y-x)*ss(a,b,t)
    return k[-1][1]
def decay(t,t0,f,d): return 0. if t<t0 else float(np.exp(-(t-t0)*d)*np.sin((t-t0)*f*2*np.pi))
def hash1(i,s=0): return np.random.default_rng(int(i)*7919+s).random()
def wob(t,seed,f=.6): 
    r=np.random.default_rng(seed); p=r.uniform(0,6.28,3); return float(np.sin(t*f*6.28+p[0])*.6+np.sin(t*f*1.7*6.28+p[1])*.3+np.sin(t*f*2.9*6.28+p[2])*.15)
_N=cv2.resize(np.random.default_rng(3).normal(size=(68,40)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
GRAIN=[cv2.GaussianBlur(np.random.default_rng(k).normal(size=(H,W)).astype(np.float32),(0,0),.75)*1.7 for k in range(6)]
class Cam:
    def __init__(s,z=1.,cx=540,cy=960,rot=0.,dx=0.,dy=0.): s.z,s.cx,s.cy,s.r,s.dx,s.dy=z,cx,cy,np.radians(rot),dx,dy; s.c,s.s=np.cos(s.r),np.sin(s.r)
    def P(s,x,y): u,v=(x-s.cx)*s.z,(y-s.cy)*s.z; return s.cx+s.c*u-s.s*v+s.dx, s.cy+s.s*u+s.c*v+s.dy
    def inv(s): u,v=XX-s.cx-s.dx,YY-s.cy-s.dy; return (s.c*u+s.s*v)/s.z+s.cx,(-s.s*u+s.c*v)/s.z+s.cy
def shake(t,hits,amp=14):
    dx=wob(t,1,.35)*3; dy=wob(t,2,.31)*3; r=wob(t,3,.22)*.12
    for t0,a in hits:
        if t>=t0: e=a*amp*np.exp(-(t-t0)*11); dx+=e*np.sin((t-t0)*95+1); dy+=e*np.cos((t-t0)*83); r+=e*.03*np.sin((t-t0)*70)
    return dx,dy,r
def over(img,s,x0,y0,op=1.):
    h,w=s.shape[:2]; a0,b0,a1,b1=max(x0,0),max(y0,0),min(x0+w,W),min(y0+h,H)
    if a1<=a0 or b1<=b0: return
    p=s[b0-y0:b1-y0,a0-x0:a1-x0]; r=img[b0:b1,a0:a1]; r*=1-p[...,3:]*op; r+=p[...,:3]*op
def shadow(img,al,x0,y0,k=.6,sig=14,off=(8,14),tint=(.25,.02,.02)):
    P=int(sig*3); a=cv2.GaussianBlur(np.pad(al,P),(0,0),sig)*k; h,w=a.shape; x0+=off[0]-P; y0+=off[1]-P; a0,b0,a1,b1=max(x0,0),max(y0,0),min(x0+w,W),min(y0+h,H)
    if a1<=a0 or b1<=b0: return
    p=a[b0-y0:b1-y0,a0-x0:a1-x0,None]; r=img[b0:b1,a0:a1]; r*=1-p*(1-np.array(tint,np.float32))
def mips(s):
    L=[s]
    while min(L[-1].shape[:2])>90: L.append(cv2.resize(L[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    return L
def pick(L,sc):
    k=0
    while sc<.62 and k<len(L)-1: sc*=2; k+=1
    return L[k],sc
def sprite(L,cam,x,y,size,rot=0.,sx=1.,sy=1.,fn=None,axis=1,pivot=(.5,.5)):
    """Place sprite pyramid L so its width(axis=1)/height(0) is `size` scene px. fn(u,v)->(u,v) warps in normalised local coords (-1..1 ~ half size)."""
    s0=L[0]; sc=size*cam.z/s0.shape[axis]; s,sc=pick(L,sc); h,w=s.shape[:2]; px,py=cam.P(x,y); th=np.radians(rot)+cam.r; hw,hh=w*sc*sx/2,h*sc*sy/2; m=1.0 if fn is None else 1.5
    R=int(np.ceil(np.hypot(hw*2*max(pivot[0],1-pivot[0]),hh*2*max(pivot[1],1-pivot[1]))*m))+3; x0,y0=int(px)-R,int(py)-R
    if x0>W or y0>H or x0+2*R<0 or y0+2*R<0: return None
    yy,xx=np.mgrid[0:2*R,0:2*R].astype(np.float32); u,v=xx+x0-px,yy+y0-py; a,b=np.cos(th)*u+np.sin(th)*v,-np.sin(th)*u+np.cos(th)*v; a/=hw; b/=hh
    a=a+(2*pivot[0]-1); b=b+(2*pivot[1]-1)
    if fn is not None: a,b=fn(a,b)
    o=cv2.remap(s,((a+1)*w/2-.5).astype(np.float32),((b+1)*h/2-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); return o,x0,y0
def jelly(t,seed,amp=.045,lobes=(),pin=0.):
    """organic outline wobble in polar space; lobes=(angle_deg,length,width_deg)"""
    r=np.random.default_rng(seed); ph=r.uniform(0,6.28,8); sp=r.uniform(.5,1.3,8)
    def f(a,b):
        rho=np.sqrt(a*a+b*b)+1e-6; phi=np.arctan2(b,a); s=np.ones_like(rho)
        for k in range(2,7): s+=amp*(1.5/k)*np.sin(k*phi+ph[k]+t*sp[k]*4.2)
        for ang,L,wd in lobes: d=(phi-np.radians(ang)+np.pi)%(2*np.pi)-np.pi; s+=L*np.exp(-(d/np.radians(wd))**2)
        q=rho/lerp(1.,s,ss(.15,.95,rho)); return a/rho*q,b/rho*q
    return f
def bloom(img,th=.72,k=.35):
    s=cv2.resize(img,(W//4,H//4),interpolation=cv2.INTER_AREA); b=np.maximum(s-th,0); b=cv2.GaussianBlur(b,(0,0),5)*.6+cv2.GaussianBlur(b,(0,0),18)*.6; b=b*np.array([1.,.82,.7],np.float32); return img+cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)*k*2.2
_v=np.sqrt(((XX-540)/760)**2+((YY-1000)/1250)**2); VIG=(1-.55*ss(.55,1.35,_v))[...,None]
def finish(img,i,vig=1.,grain=.020,bl=.35,top=.42):
    img=bloom(img,k=bl); img=img*lerp(1.,VIG,vig); img=img*(1-top*(1-ss(140,860,YY))[...,None])
    ab=1.6; r=cv2.warpAffine(img[...,0],np.float32([[1+ab/540,0,-ab],[0,1+ab/540,-ab*960/540]]),(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE); img[...,0]=r
    img=np.clip(img,0,None); img=np.where(img>.8,.8+.2*np.tanh((img-.8)/.2),img); g=GRAIN[i%6]; g=np.roll(g,((i*131)%H,(i*77)%W),(0,1)); L=img.mean(-1,keepdims=True); return img+g[...,None]*grain*(.35+1.1*np.sqrt(np.clip(L,0,1))*(1.15-np.clip(L,0,1)))
# ---- soft round particles, additive or lit droplets
def dots(img,xs,ys,rs,cs,al,soft=.5):
    for x,y,r,c,a in zip(xs,ys,rs,cs,al):
        R=int(r*1.5)+2; x0,y0=int(x)-R,int(y)-R; a0,b0,a1,b1=max(x0,0),max(y0,0),min(x0+2*R+1,W),min(y0+2*R+1,H)
        if a1<=a0 or b1<=b0 or a<=.003: continue
        d=np.sqrt((XX[b0:b1,a0:a1]-x)**2+(YY[b0:b1,a0:a1]-y)**2)/r; m=np.clip((1.-d)/soft,0,1)*a; img[b0:b1,a0:a1]+=m[...,None]*np.asarray(c,np.float32)
def droplet(img,x,y,r,col=(1,.86,.62),a=.9):
    R=int(r)+2; x0,y0=int(x)-R,int(y)-R; a0,b0,a1,b1=max(x0,0),max(y0,0),min(x0+2*R+1,W),min(y0+2*R+1,H)
    if a1<=a0 or b1<=b0: return
    u,v=(XX[b0:b1,a0:a1]-x)/r,(YY[b0:b1,a0:a1]-y)/r; d=np.sqrt(u*u+v*v); m=np.clip((1-d)*r,0,1)*a; hl=np.exp(-((u+.34)**2+(v+.40)**2)/.022)
    c=np.asarray(col,np.float32); L=img[b0:b1,a0:a1]; base=float(L.mean()); cau=ss(-.35,.95,v)*(1-ss(.80,1.02,d)); body=L*(.62-.40*ss(.62,1.,d))[...,None]+c*(.10+.62*cau+.10*(1-d))[...,None]*(.55+.9*min(1.,base*2.2)); L[:]=L*(1-m[...,None])+(body+hl[...,None]*np.array([1,.97,.9],np.float32))*m[...,None]
