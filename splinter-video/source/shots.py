from core import *
import hud
from functools import lru_cache
# ------------------------------------------------------------------ assets
def wbc_fix(n):
    return mips(spr(n))
A={}
def load():
    for n in ('wbc1','wbc2','dead','claw','germs','pus','splinter'): A[n]=mips(spr(n))
    A['plate']=rd('src/plate.png'); A['finger']=rd('src/finger_clean.png'); A['nose']=mips(spr('nose')); A['fing2']=mips(spr('fing2'))
    A['btn']=rd('src/btn.png'); A['btn_g']=rd('src/btn_gray.png'); A['cap']=cv2.imread(f'{HERE}/src/cap.png',0).astype(np.float32)/255
    A['red']=rd('src/vs_red.png'); A['blue']=rd('src/vs_blue.png')
    A['rbc']=[cv2.imread(f'{HERE}/rbc/{k:03d}.png')[...,::-1].astype(np.float32)/255 for k in range(48)]
SPL_A=(538,1080); SPL_LEN=770; ANG=32.
beatT=[4.85+.46*k for k in range(7)]
def beat(t):
    v=0
    for b in ([.45,.62,1.25,1.42] if t<2.1 else beatT+[17.45,17.9,18.25,18.55,18.78]):
        if t>=b: v+=np.exp(-(t-b)*9)*min(1,(t-b)/.05)
    return min(v,1.2)
# ------------------------------------------------------------------ shot 1
def shot1(t,i):
    fl=decay(t,.30,5.5,6.5); dx,dy,r=shake(t,[(0,.5),(.30,.7)],10); z=1.08+.13*ss(-.2,2.03,t)
    cam=Cam(z,560,1230,r+fl*1.6,dx+fl*26,dy+190-fl*34); X,Y=cam.inv(); b=beat(t); src=A['finger']; k=src.shape[1]/1080
    # throb: the swollen area pushes outward with each beat
    d=np.sqrt(((X-545)/250)**2+((Y-1190)/190)**2); g=np.exp(-d*d*1.1); s=1-.030*b*g; X2,Y2=(X-545)*s+545,(Y-1190)*s+1190
    ys=np.where(Y2<0,-Y2*.6,Y2); img=cv2.remap(src,(X2*k).astype(np.float32),(ys*k).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    red=(g*(.40+.38*b))[...,None]*ss(.16,.4,img[...,0])[...,None]; img=img*(1-red*np.array([-.10,.50,.42],np.float32))
    # splinter: torn end is out, the rest runs beneath the skin as a raised dark shadow
    cx,cy,L,an=520,1210,655,-34.; q=1-.02*b
    o=sprite(A['splinter'],cam,cx,cy,L,an); s_,x0,y0=o; h,w=s_.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); px,py=cam.P(cx,cy); th=np.radians(an)+cam.r; u=((xx+x0-px)*np.cos(th)+(yy+y0-py)*np.sin(th))/(L*cam.z)+.5; v=(-(xx+x0-px)*np.sin(th)+(yy+y0-py)*np.cos(th))/(L*cam.z)
    edge=.56+.035*np.sin(v*70)+.02*np.sin(v*160+1); out=1-ss(edge-.012,edge+.020,u); full=s_[...,3]
    # under-skin part
    a0,b0,a1,b1=max(x0,0),max(y0,0),min(x0+w,W),min(y0+h,H); S=np.s_[b0-y0:b1-y0,a0-x0:a1-x0]; R=img[b0:b1,a0:a1]
    under=cv2.GaussianBlur(full*(1-out),(0,0),2.6*z); hgt=cv2.GaussianBlur(full*(1-out*.4),(0,0),13*z).astype(np.float32); gx,gy=cv2.Sobel(hgt,cv2.CV_32F,1,0,ksize=5)*.45,cv2.Sobel(hgt,cv2.CV_32F,0,1,ksize=5)*.45
    lit=np.clip(-(gx*.55-gy*-.25)*1.0,-1,1); relief=(-gx*.62+gy*-.55)
    wood=cv2.GaussianBlur(s_*(1-out)[...,None].astype(np.float32),(0,0),1.3*z); R*=1-under[S][...,None]*np.array([.30,.46,.50],np.float32); wp=wood[S]*np.array([.95,.62,.52],np.float32).tolist().__len__() if False else wood[S]; R[:]=R*(1-wp[...,3:]*.50)+wp[...,:3]*np.array([1.15,.62,.48],np.float32)*.50
    R*=1+np.clip(relief[S],-.40,.32)[...,None]*.55; spec=np.clip(relief[S]-.12,0,1)**2; R+=spec[...,None]*np.array([.22,.16,.13],np.float32)
    # entry lip
    lip=np.exp(-((u-edge-.012)/.020)**2)*cv2.GaussianBlur(full,(0,0),5); R*=1-(lip[S][...,None]*np.array([.25,.70,.70],np.float32)); 
    ex=s_*out[...,None]; shadow(img,ex[...,3],x0,y0,.75,9*z,(-5,15),(.20,.04,.03)); ex=ex.copy(); ex[...,:3]*=np.array([1.04,.92,.82]); over(img,ex,x0,y0)
    gl=np.exp(-(((X-640)/60)**2+((Y-1105)/26)**2))*(.10+.10*b); img+=gl[...,None]*np.array([1,.8,.7],np.float32)
    return finish(img,i,.9,top=.35)
# ------------------------------------------------------------------ shot 2
def _still(src,w,ox,oy,cam):
    X,Y=cam.inv(); k=src.shape[1]/w; return cv2.remap(src,((X-ox)*k).astype(np.float32),((Y-oy)*k).clip(0,src.shape[0]-1).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
def fall(img,t,seed,n,col,vx,vy,rng_r,box,al):
    r=np.random.default_rng(seed); x=(r.uniform(0,1,n)*(box[2]-box[0])+t*r.uniform(vx[0],vx[1],n))%(box[2]-box[0])+box[0]; y=(r.uniform(0,1,n)*(box[3]-box[1])+t*r.uniform(vy[0],vy[1],n))%(box[3]-box[1])+box[1]
    x+=np.sin(t*r.uniform(.6,2,n)+r.uniform(0,6,n))*14; R=r.uniform(rng_r[0],rng_r[1],n)**1; a=r.uniform(.2,1,n)*al*(rng_r[0]/R)**.8*(.7+.3*np.sin(t*r.uniform(2,6,n)+r.uniform(0,6,n))); dots(img,x,y,R,[col]*n,a,.7)
def shot2(t,i):
    u=t-2.03; sl=(1-min(u/.20,1))**2; ov=decay(t,2.23,7,11)*26; dx,dy,r=shake(t,[(2.24,.8),(2.30,.7),(3.60,1.3)],16); p=.05*ss(2.2,4.7,t); pu=.03*np.exp(-max(t-3.6,0)*8)*(t>=3.6)
    cL=Cam(1.03+p+pu,330,1300,r-1.2*p*10,dx-1150*sl+ov,dy); cR=Cam(1.03+p+pu,800,1300,r+.8*p*10,dx+1150*sl-ov,dy)
    kb=int(2*1150*(1-min(u/.20,1))/.20/30*.6)|1; L=_still(A['red'],830,-205,770,cL); L*=(1-.93*ss(560,720,cL.inv()[0]))[...,None]; L=cv2.blur(L,(kb,1)) if kb>2 else L; X,Y=cL.inv(); L=L*.86+L.mean(-1,keepdims=True)*.22; L*=np.array([1.5,1.25,1.2],np.float32); L*=(.55+.45*ss(560,1000,Y))[...,None]
    haze=np.exp(-(((X-380)/420)**2+((Y-1150)/620)**2)); L+=(haze*(.13+.03*np.sin(t*5)))[...,None]*np.array([1,.10,.05],np.float32); fall(L,t,11,70,(1,.42,.25),(-30,60),(-50,-8),(1.5,7),(0,300,800,1920),.55)
    Rr=_still(A['blue'],850,240,520,cR); Rr*=(1-.80*(1-ss(60,300,cR.inv()[0])))[...,None]; Rr=cv2.blur(Rr,(kb,1)) if kb>2 else Rr; X,Y=cR.inv()
    # cells breathe
    Rr*=1.18; haze=np.exp(-(((X-860)/420)**2+((Y-1200)/650)**2)); Rr+=(haze*.09)[...,None]*np.array([.12,.42,1],np.float32); fall(Rr,t,12,60,(.45,.75,1),(-55,-10),(-25,25),(1.5,8),(350,200,1100,1920),.5)
    line=lambda y:972-.350*y; d=(XX-dx*.3-line(YY-dy*.3))*.944; m=ss(-1.2,1.2,d-(1150*0))[...,None]; img=L*(1-m)+Rr*m
    e=np.exp(-(d/3.0)**2)+.33*np.exp(-(np.abs(d)/16)); fl=.75+.5*np.exp(-max(t-2.24,0)*7)*(t>2.2)+.25*np.sin(YY*.013-t*11); img+=(e*fl)[...,None]*np.where(d[...,None]<0,np.array([1,.55,.38],np.float32),np.array([.6,.85,1],np.float32))*min(1,u/.2)
    for t0,x,y in ((2.30,548,1228),(3.60,545,1640)):
        if t>=t0: g=np.exp(-(((XX-x)/330)**2+((YY-y)/190)**2)*1.3)*np.exp(-(t-t0)*9); img+=g[...,None]*np.array([1,.85,.7],np.float32)*.9
    if 2.3<=t<3.5: _sparks(img,t-2.30,548,1228,21)
    if t>=3.6: _sparks(img,t-3.60,545,1640,22)
    return finish(img,i,.85,top=.35)
def _sparks(img,t,x,y,seed,n=60):
    r=np.random.default_rng(seed); a=r.uniform(0,6.28,n); v=r.uniform(300,1500,n); k=(1-np.exp(-t*5))/5; px,py=x+np.cos(a)*v*k,y+np.sin(a)*v*k*.8+500*t*t; al=np.exp(-t*r.uniform(3,8,n))
    for q in range(3): dots(img,px-np.cos(a)*q*5,py-np.sin(a)*q*4,r.uniform(1.5,3.6,n),[(1,.72,.38)]*n,al*(1-.3*q),.8)
# ------------------------------------------------------------------ inside the skin (shots 3 to 7)
Yo=np.float32([-400,0,905,1065,1610,1920,2300]); Ys=np.float32([200,0,690,850,1500,1815,1700])
def surface_y(x,A_,sg=225): return 905-A_*np.exp(-((x-540)/sg)**2)+8*np.sin(x*.006+1)
def tissue(cam,t,red,bump,th=0.,sg=225,pink=0.,back=0.,hole=0.):
    X,Y=cam.inv(); hz=ss(.0,1.,red)*np.clip(ss(1010,880,Y),0,1)*np.clip(ss(560,760,Y),0,1)
    X=X+hz*4.2*np.sin(Y*.050-t*9+np.sin(X*.021)*2); Y=Y+hz*3.*np.sin(X*.045+t*7)
    g=np.exp(-((X-540)/sg)**2); f=np.where(Y<905,np.exp(-np.maximum(905-Y-bump*1.1,0)/170),np.exp(-(np.maximum(Y-905,0)/330)**1.6)); Yi=Y+bump*g*f; Xi=X-(X-540)*.10*(bump/140)*g*f
    b=th; dd=np.exp(-(((X-540)/330)**2+((Y-1130)/230)**2)); Yi=Yi+(Yi-1130)*-.012*b*dd; Xi=Xi+(Xi-540)*-.012*b*dd
    ys=np.interp(Yi,Yo,Ys).astype(np.float32); k=A['plate'].shape[1]/1080; img=cv2.remap(A['plate'],(Xi*k).astype(np.float32),(ys*k).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    der=ss(1035,1085,Yi)*(1-ss(1585,1635,Yi)); epi=ss(880,905,Yi)*(1-ss(1040,1085,Yi)); fat=ss(1590,1640,Yi); bg=1-ss(872,900,Yi)
    L=img.mean(-1,keepdims=True); pale=L*np.array([.62,.50,.49],np.float32)+img*.45+np.array([.10,.05,.045],np.float32); hi_=ss(.55,.95,img[...,1:2]); deep=(img*.72+L*.10)*np.array([.92,.44,.40],np.float32); deep=deep+hi_*np.array([.20,.24,.22],np.float32); dm=pale*(1-red)+deep*red; glow=np.exp(-(((X-560)/430)**2+((Y-1140)/330)**2))
    dm=dm*(1+(glow*.42*red*(1+.45*b))[...,None]*np.array([1.,.42,.32],np.float32)); img=img*(1-der[...,None])+dm*der[...,None]
    er=epi*red*(.35+.65*g)*(1+.2*b); img=img*(1-er[...,None]*np.array([.02,.40,.42],np.float32))
    if pink>0: pm=np.exp(-(((X-540)/360)**2+((Y-1290+90*pink)/150)**2))*pink*der; img=img*(1-pm[...,None]*.62)+(img.mean(-1,keepdims=True)*np.array([.95,.62,.62],np.float32)+np.array([.36,.17,.18],np.float32))*pm[...,None]*.62
    img*=(1-.40*bg)[...,None]; img*=1-fat[...,None]*np.array([.06,.20,.42],np.float32)
    img+=(bg*np.exp(-(((X-640)/520)**2+((Y-820)/360)**2))*(.05+.10*red))[...,None]*np.array([1,.42,.2],np.float32)
    if back>0: img+=(bg*np.exp(-(((X-540)/330)**2+((Y-800)/300)**2))*back)[...,None]*np.array([1,.82,.58],np.float32); rim=np.exp(-((Yi-908)/11)**2)*g; img+=(rim*back*1.1)[...,None]*np.array([1,.80,.60],np.float32)
    return img,X,Y,Yi
def vessel(img,cam,t,h,speed,alpha=1.):
    X,Y=cam.inv(); yc=1445+10*np.sin(X*.0052+.6)+4*np.sin(X*.013+t*1.2); pul=1+.05*beat(t); hh=h*pul*(1+.05*np.sin(X*.009-t*6)); d=(Y-yc)/hh; w=16+.10*h; dw=(np.abs(Y-yc)-hh)/w
    sh=np.exp(-np.maximum(np.abs(Y-yc-14)-hh-w,0)/26); img*=(1-.45*sh*(np.abs(Y-yc)>hh))[...,None]
    # flowing cells, frame blended for motion blur
    n=speed; f0=n%48; k0=int(f0); fr=f0-k0; Xc=np.clip(X,-300,1079); mxa=np.where(Xc<200,Xc+720,Xc).astype(np.float32); mxb=np.where(Xc<330,Xc+720,Xc).astype(np.float32); sw=ss(200,330,Xc)[...,None]; my=(132+d*122).astype(np.float32)
    def smp(k): q=A['rbc'][k%48]; g=lambda m: cv2.remap(q,m,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return g(mxa)*sw+g(mxb)*(1-sw)
    # x is continuous because the loop itself is periodic every 720 px; sample inside one frame
    c=smp(k0)*(1-fr)+smp(k0+1)*fr; c=c*np.array([1.35,1.12,1.1],np.float32)+np.array([.060,.004,.004],np.float32); c*=(1-.55*np.abs(d)**5)[...,None]; ins=(1-ss(-1.6,1.6,(np.abs(Y-yc)-hh)*cam.z))*alpha; img*=1-ins[...,None]; img+=c*ins[...,None]
    hl=np.exp(-((d+.70)/.055)**2)*(.6+.4*np.sin(X*.02+1.3))*.20; img+=(hl*ins)[...,None]*np.array([1,.75,.7],np.float32)
    # wall: wet muscular ring, lit from above right
    wm=ss(-.12,.02,dw)*(1-ss(.88,1.05,dw))*alpha; up=(Y<yc); prof=np.sin(np.clip(dw,0,1)*np.pi); k=A['plate'].shape[1]/1080; tx=cv2.remap(A['plate'],((X*.9+60)*k).astype(np.float32),((1010+dw*60+up*170)*k).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).mean(-1)
    lit=np.where(up,.55+.75*prof,.42+.42*prof); col=np.stack([.62*lit+.35*(tx-.4),.13*lit+.13*(tx-.4),.13*lit+.12*(tx-.4)],-1); sp=np.exp(-((dw-.62)/.12)**2)*up*np.clip(tx*2.2-.62,0,1)*.9; col=col+sp[...,None]*np.array([1,.78,.72],np.float32); img*=1-wm[...,None]; img+=np.clip(col,0,1.2)*wm[...,None]
def splint(img,cam,x=SPL_A[0],y=SPL_A[1],an=ANG,bury=1.,L=SPL_LEN,bounce=1.):
    o=sprite(A['splinter'],cam,x,y,L,an); 
    if o is None: return
    s,x0,y0=o
    if bury>0:
        shadow(img,s[...,3],x0,y0,.80*bury,20*cam.z,(4,12),(.18,.0,.0)); shadow(img,s[...,3],x0,y0,.65*bury,6*cam.z,(1,4),(.12,.0,.0))
    s=s.copy(); h=s.shape[0]; s[...,:3]*=np.array([1.08,.88,.78],np.float32)*(1.06); over(img,s,x0,y0)
    if bury>0: # wet rim light where tissue touches the wood
        a=cv2.GaussianBlur(s[...,3],(0,0),3*cam.z); e=np.clip(a-np.roll(a,(-7,-3),(0,1)),0,1)*(1-s[...,3])*bury*.9; add=np.dstack([e,e*.5,e*.45,e*0]); over(img,add,x0,y0)
def cell(img,cam,x,y,R,t,seed,tex='wbc1',rot=0.,sx=1.,sy=1.,lobes=(),amp=.04,op=1.,sh=.75,blur=0.,dim=1.,clip=None,inside=None,tint=(1,1,1)):
    o=sprite(A[tex],cam,x,y,2*R,rot+wob(t,seed+50,.18)*9,sx,sy,jelly(t,seed,amp,[(a-rot,l,w) for a,l,w in lobes]),axis=0)
    if o is None: return
    s,x0,y0=o; s=s.copy(); h,w=s.shape[:2]; yy=np.arange(h,dtype=np.float32)[:,None]; xx=np.arange(w,dtype=np.float32)[None]
    if clip is not None: cy=cam.P(x,clip)[1]-y0; s*=(1-ss(cy-10,cy+4,yy))[...,None]
    if blur>0: s=cv2.GaussianBlur(s,(0,0),blur)
    # warm bounce from the tissue below, cold key from above: ties the cell into the scene
    px,py=cam.P(x,y); r=R*cam.z; v=(yy+y0-py)/r; uu=(xx+x0-px)/r; rad=np.sqrt(uu*uu+v*v); low=ss(.0,1.,v*.8+.25); s[...,:3]*=(1-low[...,None]*np.array([.12,.52,.52],np.float32))*np.asarray(tint,np.float32)*dim
    s[...,:3]*=(1-.30*ss(.55,1.05,rad)*ss(-.6,.6,v))[...,None]; tr=1-.16*(1-ss(.2,.9,rad)); s*=(tr*op)[...,None]
    if sh>0: shadow(img,s[...,3],x0,y0,sh,.16*r,(int(.06*r),int(.16*r)))
    over(img,s,x0,y0)
def clawcell(img,cam,x,y,R,t,seed,ang,arm,pinch,op=1.,sh=.75,dim=1.):
    """white blood cell with two arms; arm 0..1 length, pinch 0..1 closes them"""
    L=A['claw']; h,w=L[0].shape[:2]; bx=(455/w)*2-1; br=470/(w/2); size=R/470*w
    def f(a,b):
        xb=bx+.62*br; ex=np.maximum(a-xb,0); a2=np.where(a>xb,xb+ex/max(arm,.05),a); k=ss(xb,1.02,a2); c=1-.10*pinch*k-(1-arm)*.25*k; b2=b/np.maximum(c,.08)+np.tanh(b*9)*.40*pinch*k*(1.15-.5*np.clip(a2-xb,0,1)); wv=.03*np.sin(a2*5-t*9)*k; b2=b2+wv
        r=np.sqrt((a2-bx)**2+(b2*h/w)**2)/br; ph=np.arctan2(b2,a2-bx); q=1+.03*np.sin(3*ph+t*4+seed)*ss(.4,1,r)*(1-k); return bx+(a2-bx)/q,b2/q
    o=sprite(L,cam,x,y,size,ang,1,1,f,axis=1,pivot=(455/w,.5))
    if o is None: return
    s,x0,y0=o; s=s.copy(); hh=s.shape[0]; yy=np.arange(hh,dtype=np.float32)[:,None]; px,py=cam.P(x,y); v=(yy+y0-py)/(R*cam.z); low=ss(0,1,v*.8+.25); s[...,:3]*=(1-low[...,None]*np.array([.12,.52,.52],np.float32))*dim; s*=op*.95; shadow(img,s[...,3],x0,y0,sh,.16*R*cam.z,(6,int(.16*R))); over(img,s,x0,y0)
def germ(img,cam,x,y,R,t,seed,op=1.,sq=1.,sh=.7):
    o=sprite(A['germs'],cam,x,y,2*R,seed*77+wob(t,seed,.3)*7,sq,1.,jelly(t,seed,.05),axis=0); 
    if o is None: return
    s,x0,y0=o; s=s*op; s[...,:3]*=np.array([.92,1.0,.80],np.float32)*1.15; shadow(img,s[...,3],x0,y0,sh*op,10,(4,9)); over(img,s,x0,y0)
def motes(img,cam,t,seed=5,n=34,a=.32): 
    r=np.random.default_rng(seed); x=(r.uniform(0,1080,n)+t*r.uniform(-30,45,n))%1080; y=1050+(r.uniform(0,560,n)+t*r.uniform(-26,8,n))%560; R=r.uniform(2,13,n); p=[cam.P(a_,b_) for a_,b_ in zip(x,y)]; dots(img,[q[0] for q in p],[q[1] for q in p],R*cam.z,[(1,.45,.36)]*n,a*(2/R)**.7*r.uniform(.3,1,n),.8)
def flow(t): # integrated loop phase: speeds up from 4.7 to 5.6, eases later
    n=24; ts=np.linspace(4.7,max(t,4.7),n*4); sp=np.interp(ts,[4.7,5.6,7.8,9.,14.,20.3],[14,52,46,30,24,22]); return float(np.trapezoid(sp,ts))
def ves_h(t): return kf(t,(4.70,34),(5.6,80),(7.8,84),(10.6,74),(14,68),(20.3,60))
def shot3(t,i):
    red=kf(t,(4.70,0.),(5.55,.92),(7.8,1.)); bump=kf(t,(4.70,0),(5.5,82),(7.8,92)); b=beat(t)*ss(4.8,5.6,t); dx,dy,r=shake(t,[(4.72,.35)],10); cam=Cam(1.02+.09*ss(4.7,7.83,t),540,1130,r,dx,dy)
    img,X,Y,Yi=tissue(cam,t,red,bump,b); vessel(img,cam,t,ves_h(t),flow(t)); splint(img,cam,y=SPL_A[1]-4*b); skinover(img,cam,t,red,bump,b,.35); motes(img,cam,t); return finish(img,i)
def skinover(img,cam,t,red,bump,b,al,sg=225):
    pass
ARMY=[ # x,y target, R, vessel exit x, start, arrive, tex, behind splinter
(92,1092,86,40,7.86,8.75,'wbc1',0),(238,1206,92,170,7.95,8.95,'wbc2',0),(392,1262,94,330,8.42,9.35,'wbc1',0),(236,985,80,300,8.36,9.30,'wbc2',1),(560,1000,86,470,8.50,9.55,'wbc1',1),(700,1290,90,640,8.58,9.70,'wbc2',0),(800,1050,88,760,8.66,9.80,'wbc2',1),(968,1150,92,900,8.80,9.92,'wbc1',0),(560,1330,74,560,9.10,9.98,'wbc1',0)]
def army(img,cam,t,layer):
    for k,(x,y,R,vx,t0,t1,tex,bh) in enumerate(ARMY):
        if bh!=layer or t<t0: continue
        wall=1445-ves_h(t)-20; te=t0+.42
        if t<te: # squeeze through the wall
            u=(t-t0)/.42; yy=lerp(1445-10,wall-R*.55,ss(0,1,u)); sx=lerp(.52,.78,u); sy=lerp(.62,1.22,ss(0,.7,u)); cell(img,cam,vx,yy,R*.86,t,k+3,tex,0,sx,sy,((-90,.13*np.sin(np.pi*u),50),),.05,min(1,u*4),.5,clip=wall+34+60*(u>.86)*(u-.86)/.14*4)
        else:
            u=ss(te,t1,t); st=u+.018*np.sin((t-te)*19)*(1-u)*(u>0); x0,y0=vx,wall-R*.55; px,py=lerp(x0,x,st),lerp(y0,y,st)-46*np.sin(np.pi*st)*(.4+hash1(k)); d=np.degrees(np.arctan2(y-y0,x-x0)); mv=np.sin(np.pi*min(1,(t-te)/(t1-te))); q=1+.10*mv*np.sin((t-te)*19); hit=.10*np.exp(-max(t-10.02,0)*9)*(t>10.02)
            S=lerp(.86,1.06,u); cell(img,cam,px,py,R*S,t,k+3,tex,0,(1/q)*lerp(.78,1,min(1,(t-te)/.2))*(1+hit),q*lerp(1.22,1,min(1,(t-te)/.2))*(1-hit),((d,.30*mv,32),(d+40,.16*mv,20)),.035+.03*mv)
def shot4(t,i):
    dx,dy,r=shake(t,[(10.02,.9)],12); cam=Cam(1.05+.10*ss(7.83,10.63,t),540,1140,r,dx,dy); img,*_=tissue(cam,t,1.,90,0); vessel(img,cam,t,ves_h(t),flow(t)); army(img,cam,t,1); splint(img,cam); army(img,cam,t,0); motes(img,cam,t); return finish(img,i)
EAT=[ # germ x,y,R, cell start, R, bite time, tex
(735,1108,62,(560,1300),92,11.50,'wbc1'),(318,1052,66,(170,1235),96,12.20,'wbc2'),(852,1262,60,(925,1062),94,12.90,'wbc1')]
def shot5(t,i):
    dx,dy,r=shake(t,[(11.5,.45),(12.2,.45),(12.9,.5)],10); cam=Cam(kf(t,(10.63,1.17),(13.07,1.34)),kf(t,(10.63,540),(11.5,590),(12.2,480),(12.75,650)),1165,r,dx,dy); img,*_=tissue(cam,t,1.,90,0); vessel(img,cam,t,ves_h(t),flow(t))
    cell(img,cam,60+6*wob(t,8),1010,70,t,31,'wbc1',blur=2.2,dim=.72,sh=.5); cell(img,cam,1010,1320+5*wob(t,9),74,t,32,'wbc2',blur=2.,dim=.75,sh=.5); splint(img,cam)
    cell(img,cam,415+8*wob(t,6),1330,84,t,33,'wbc2')
    for k,(gx,gy,gR,(cx,cy),R,tb,tex) in enumerate(EAT):
        ang=np.degrees(np.arctan2(gy-cy,gx-cx)); dist=np.hypot(gx-cx,gy-cy); ux,uy=(gx-cx)/dist,(gy-cy)/dist; near=R*1.62
        if t<tb+.06: 
            a=ss(tb-.85,tb-.30,t); d=lerp(dist,near,a); d=lerp(d,R*.55,ss(tb-.16,tb+.05,t)); px,py=gx-ux*d,gy-uy*d; arm=ss(tb-.52,tb-.20,t); pin=ss(tb-.20,tb+.02,t)
            germ(img,cam,gx-ux*8*pin,gy-uy*8*pin,gR*(1-.22*pin),t,k+1); c=ss(tb-.60,tb-.50,t)
            if c<1: cell(img,cam,px,py,R,t,k+20,tex,ang,1,1,((ang-32,.22*a,20),(ang+32,.22*a,20)),op=1.)
            if c>0: clawcell(img,cam,px,py,R*1.0,t,k,ang,max(.12,arm*(1-.38*pin)),pin,c)
        if t>=tb-.02:
            e=t-tb; q=np.exp(-e*7)*np.sin(e*34)*.13; o=ss(tb-.02,tb+.06,t); px,py=gx-ux*R*.42*np.exp(-e*4),gy-uy*R*.42*np.exp(-e*4)
            cell(img,cam,px,py,R*(1.10+.0*e),t,k+20,tex,ang,1+q+.05,1-q,(),.05,o)
            fade=(1-ss(tb+.10,tb+.75,t))*o # swallowed germs dissolve inside
            if fade>0:
                tmp=img.copy(); germ(tmp,cam,px+4,py+4,gR*lerp(.86,.55,ss(tb,tb+.75,t)),t,k+1,1.,1.,0); m=.62*fade; img[:]=img*(1-m)+tmp*m
    motes(img,cam,t); return finish(img,i)
DEAD=[(-160,-78),(20,-122),(70,-88),(165,-66),(236,-12),(205,46),(30,126),(-72,118),(-165,84),(-232,10),(-128,52),(-40,72),(115,-40),(150,118)]
def pus(img,cam,x,y,w,t,op=1.,amp=.045,film=False,rot=8.):
    o=sprite(A['pus'],cam,x,y,w,rot,1,1.04,jelly(t,77,amp)); 
    if o is None: return
    s,x0,y0=o; s=s.copy(); s[...,:3]=s[...,:3]*np.array([1.05,1.0,.92],np.float32)*1.12+s[...,3:]*np.array([.17,.14,.075],np.float32); s*=op
    if film: 
        h,wd=s.shape[:2]; yy,xx=np.mgrid[0:h,0:wd].astype(np.float32); n=np.sin(xx*.021+1)*np.sin(yy*.027+t*.6)+.5*np.sin(xx*.05+yy*.03); s*=(.20+.22*n).clip(.03,.55)[...,None]
    else: shadow(img,s[...,3],x0,y0,.7,18,(4,12)); 
    over(img,s,x0,y0)
def deadcells(img,cam,t,cx,cy,sc,grow,upto=99,layer=0):
    for k,(dx,dy) in enumerate(DEAD[:upto]):
        if (k%3==0)!=(layer==0): continue
        t0=14.62+k*.12; 
        if t<t0: continue
        u=ss(t0,t0+.75,t); r=np.random.default_rng(k+200); a0=r.uniform(-1,1)*220; sx,sy=cx+dx*1.0+a0,cy+260+r.uniform(0,90) if dy>0 else cy-40+r.uniform(-20,60)
        if dy<=0: sx=cx+(1 if dx>0 else -1)*r.uniform(380,520); sy=cy+r.uniform(60,190)
        x,y=lerp(sx,cx+dx*sc,u),lerp(sy,cy+dy*sc,u)-30*np.sin(np.pi*u); die=ss(t0+.10,t0+.65,t); R=lerp(74,54+10*hash1(k,3),u)
        if die<1: cell(img,cam,x,y,R,t*(1-.7*die),k+60,'wbc2' if k%2 else 'wbc1',k*47,1,1,(),.04,1.,.5)
        if die>0: cell(img,cam,x,y,R*1.0,16+.1*t,k+60,'dead',k*61,1+.06*die,1-.10*die,(),.05,die,.45,tint=(1.42,1.34,1.14))
def shot6(t,i):
    kn=13.72; dx,dy,r=shake(t,[(kn,1.0)],14); cam=Cam(kf(t,(13.07,1.20),(14.0,1.27),(14.63,1.15),(17.3,1.19)),540,kf(t,(13.07,1150),(17.3,1130)),r,dx,dy); dim=kf(t,(14.3,1.),(15.6,.80)); jolt=decay(t,kn,9,9)*5
    img,*_=tissue(cam,t,1.,kf(t,(14.6,90),(17.3,104)),0); vessel(img,cam,t,ves_h(t),flow(t)); g=ss(14.62,16.9,t)
    if g>0: pus(img,cam,540,1100,lerp(120,640,g**.75),t,min(1,g*7)); deadcells(img,cam,t,540,1100,.62+.42*g,g,layer=0)
    if g>0: img*=np.array([dim,dim*.99,dim*.99],np.float32)
    splint(img,cam,SPL_A[0]+jolt,SPL_A[1]-jolt,ANG+jolt*.12)
    if t<14.75:
        sx,sy=352,1330; tx,ty=478,1160; a=-54.
        if t<kn: u=ss(13.36,kn,t)**1.4; wind=-22*ss(13.12,13.36,t)*(1-u); px,py=lerp(sx,tx,u)+wind*.6,lerp(sy,ty,u)-wind; arm=ss(13.40,13.66,t)
        elif t<13.98: e=t-kn; px,py=tx+5*np.sin(e*70),ty+4*np.cos(e*60)+20*e; arm=1.
        else: u=1-(1-min((t-13.98)/.42,1))**2.4; px,py=lerp(tx,262,u),lerp(ty,1318,u)-70*np.sin(np.pi*u); arm=1-ss(13.98,14.10,t)
        c=ss(13.38,13.46,t)*(1-ss(14.02,14.12,t)); q=.18*decay(t,14.02,6,6)
        if c<1: cell(img,cam,px,py,104,t,40,'wbc1',a*(t<14)+(t>=14)*-300*min(1,(t-13.98)/.42)*(1-0),1+q,1-q,((a,.18*ss(13.3,13.4,t)*(t<14),30),))
        if c>0: clawcell(img,cam,px,py,104,t,4,a,max(.12,arm)*(1.12 if kn<t<13.98 else 1),.15+.25*ss(kn,13.9,t),c)
    else: # the exhausted cell goes cloudy and sinks to the pocket
        u=ss(14.75,15.7,t); x,y=lerp(262,402,u),lerp(1318,1205,u); cell(img,cam,x,y,lerp(104,66,u),t,40,'wbc1',60,op=1-u); cell(img,cam,x,y,lerp(104,66,u),16,40,'dead',30,op=u,sh=.4)
    if g>0: pus(img,cam,548,1108,lerp(120,600,g**.75),t+9,min(1,g*4)*.95,film=True); deadcells(img,cam,t,540,1100,.62+.42*g,g,layer=1)
    motes(img,cam,t,a=.22); return finish(img,i,1.0)
def shot7(t,i):
    if t<19.0:
        s=ss(17.3,18.95,t); tr=s*s; j=tr*5; q=np.random.default_rng(i); dx,dy,r=shake(t,[],0); dx+=q.normal()*j; dy+=q.normal()*j; cam=Cam(1.12+.10*s,540,1080,r+q.normal()*j*.05,dx,dy); y=lerp(1100,958,s**1.2); bump=lerp(104,162,s); sg=lerp(225,250,s); an=lerp(ANG,20,s); b=beat(t)
        img,X,Y,Yi=tissue(cam,t,1.,bump,b,sg,pink=ss(17.35,18.3,t)); vessel(img,cam,t,ves_h(t),flow(t)); base=img.copy()
        w=lerp(640,665,s); pus(img,cam,540,y,w,t,1.,.045+.02*s); deadcells(img,cam,99,540,y,1.04,1.,layer=0); splint(img,cam,538,y-20+10*(1-s)*0,an); pus(img,cam,548,y+8,w*.95,t+9,.95,film=True); deadcells(img,cam,99,540,y,1.04,1.,layer=1)
        # skin stretched thin over the pocket: translucent, shiny
        sk=ss(884,902,Yi)*(1-ss(960+20*s,1075,Yi)); air=1-ss(872,900,Yi); al=np.maximum(sk*lerp(.80,.46,s),air); img=img*(1-al[...,None])+base*al[...,None]
        g=np.exp(-((X-540)/190)**2); img+=(np.exp(-((Yi-914)/9)**2)*g*(.10+.55*s)*(.7+.3*np.sin(X*.09)))[...,None]*np.array([1,.86,.72],np.float32); img*=1+(sk*g*s*.30)[...,None]
        motes(img,cam,t,a=.2); return finish(img,i,1.0)
    e=t-19.0; dx,dy,r=shake(t,[(19.0,2.2)],16); cam=Cam(1.12-.10*(1-np.exp(-e*5))+.03*e,540,1080,r,dx,dy); bump=95+60*np.exp(-e*9)*np.cos(e*30)
    img,X,Y,Yi=tissue(cam,t,.80,bump,0,235,pink=.85,back=.62+.25*np.exp(-e*5)); vessel(img,cam,t,ves_h(t),flow(t)); sy=surface_y(540,bump)
    # small clean opening in the skin
    ow=lerp(70,38,ss(0,1.2,e)); d=np.sqrt(((X-540)/ow)**2+((Y-sy-24)/(ow*.62))**2); m=(1-ss(.75,1.05,d))*(Y>sy-6); img*=1-m[...,None]*np.array([.62,.86,.86],np.float32); img+=(np.exp(-((d-1.08)/.10)**2)*(Y>sy-2)*.20)[...,None]*np.array([1,.72,.62],np.float32)
    pu=np.exp(-(((X-540)/95)**2+((Y-sy-95)/70)**2)); img=img*(1-pu[...,None]*.5)+np.array([.80,.66,.42],np.float32)*pu[...,None]*.5*(.7+.3*img.mean(-1,keepdims=True))
    r_=np.random.default_rng(90); n=95; vx=r_.normal(0,230,n); vy=-r_.gamma(3.2,170,n)-90; slow=lambda e:(1-np.exp(-e*6))*.17+e*.42; k=slow(e); px=540+vx*k*1.6+r_.normal(0,16,n); py=sy-10+vy*k*1.55+520*k*k*1.2; rr=r_.gamma(2.2,2.6,n)+2.2; ty=r_.random(n)
    order=np.argsort(rr); 
    def drops(sel):
        for q in order:
            if not sel(q): continue
            a,b=cam.P(px[q],py[q]); droplet(img,a,b,rr[q]*cam.z,(1,.86,.55) if ty[q]<.62 else ((1,.95,.9) if ty[q]<.88 else (1,.52,.45)),min(1,.95)*(1-ss(1.0,1.25,e)*0))
    drops(lambda q:q%2==0)
    # splinter flight with motion blur
    def pose(tt):
        z=tt-19.0; return kf(tt,(19.0,540),(19.12,528),(19.55,640),(20.25,760)), kf(tt,(18.95,840),(19.13,500),(19.60,262),(20.27,-160)), kf(tt,(18.95,24),(19.12,52),(19.60,232),(20.25,392))
    acc=None; K=19 if 18.99<t<19.66 or t>19.8 else 11
    for q in range(K):
        x,y,a=pose(t+(q/(K-1)-.5)*.015); tmp=np.zeros((H,W,4),np.float32); o=sprite(A['splinter'],cam,x,y,SPL_LEN,a); s_,x0,y0=o; a0,b0,a1,b1=max(x0,0),max(y0,0),min(x0+s_.shape[1],W),min(y0+s_.shape[0],H)
        if a1>a0 and b1>b0: tmp[b0:b1,a0:a1]=s_[b0-y0:b1-y0,a0-x0:a1-x0]
        acc=tmp if acc is None else acc+tmp
    acc/=K; al=acc[...,3]; ed=np.clip(al-np.roll(cv2.GaussianBlur(al,(0,0),4),-9,0),0,1); img*=1-acc[...,3:]; img+=acc[...,:3]*np.array([1.18,1.0,.88],np.float32)*1.1+ed[...,None]*np.array([1,.74,.45],np.float32)*.75
    for k_,(x,del_) in enumerate(((540,.0),(345,.06),(735,.09),(150,.16),(930,.2))):
        u=ss(19.05+del_,19.42+del_,t); R=84-6*(k_>2); ys=surface_y(x,bump,235)+34; hop=-16*abs(np.sin((t-19.5)*9+k_))*ss(19.45,19.6,t)*(1-ss(19.9,20.2,t)); cell(img,cam,x,lerp(ys+190,ys,u)+hop,R,t,k_+80,'wbc1' if k_%2 else 'wbc2',0,1,1,((-90,.12*(1-u),30),),.04,ss(19.05+del_,19.16+del_,t))
    drops(lambda q:q%2==1); fl=np.exp(-e*13); img=finish(img,i,.8,bl=.55); return img*(1-min(1,fl*1.0))+np.array([1.,.985,.96],np.float32)*min(1,fl*1.0) if e<.35 else img
# ------------------------------------------------------------------ shot 8
def shot8a(t,i):
    inh=ss(20.25,21.10,t)*(1-ss(21.16,21.28,t)); ex=ss(21.27,21.33,t); dx,dy,r=shake(t,[(21.30,.9)],12); cam=Cam(1.0+.05*ss(20.23,21.2,t)+.05*ex-.0*t,540,960,r,dx,dy+30-24*inh+26*np.exp(-max(t-21.3,0)*7)*ex); img=np.zeros((H,W,3),np.float32); X,Y=cam.inv(); bk=np.exp(-(((X-540)/520)**2+((Y-1330)/420)**2)); img+=(bk*(.035+.06*ex))[...,None]*np.array([.45,.65,1],np.float32)
    def fl(a,b):
        for sx in (-.44,.44): 
            d=np.exp(-(((a-sx)/.36)**2+((b-.38)/.36)**2)); k=1-(.13*inh-.05*ex*np.exp(-max(t-21.3,0)*5))*d; a=(a-sx)*k+sx; b=(b-.38)*k+.38
        return a,b
    part(img,cam,t,False); o=sprite(A['nose'],cam,540,950,820,0,1,1,fl); s,x0,y0=o; over(img,s*np.array([1.05,1,1,1],np.float32),x0,y0); part(img,cam,t,True); return finish(img,i,.7,bl=.6,top=.2)
_pr=np.random.default_rng(8); PN=9500; _pa=_pr.normal(0,.36,PN); _pv=_pr.gamma(2.4,430,PN)+80; _pr2=_pr.gamma(1.6,.9,PN)+.8; _ps=_pr.choice([-1,1],PN); _pf=_pr.random(PN); _pd=_pr.random(PN)**1.5*.26; _pj=_pr.normal(0,24,PN)
def part(img,cam,t,front):
    sel=(_pf>.35)==front; x0=540+_ps*172
    if t<21.27: # dust pulled up into the nostrils
        sel=sel&(np.arange(PN)<1700); u=((t-20.23)*(.55+.9*_pf)+_pd*10)%1; q=u**1.7; sx=540+_ps*(120+500*_pr2/6)*1.0+_pa*420; sy=1500+_pf*330; x=lerp(sx,x0+_pa*50,q); y=lerp(sy,1140,q); al=np.sin(np.pi*u)*.8; R=_pr2*.85+.5; x,y,al,R=x[sel],y[sel],al[sel],R[sel]
    else:
        e=np.maximum(t-21.27-_pd,0); k=(1-np.exp(-e*3.6))/3.6+e*.10; a=_pa+_ps*.16; x=x0+_pj*(1+.4*_pr2)+np.sin(a)*_pv*k*1.55+np.sin(e*3+_pf*6)*8*e; y=1135+np.cos(a)*_pv*k*1.35+60*e*e; al=np.minimum(1,e*30)*np.exp(-e*.5)*(.35+.65*_pf)*(.16+.84*ss(.0,.16,e)); R=_pr2*(1.+.25*_pf); sel=sel&(e>0); x,y,al,R=x[sel],y[sel],al[sel],R[sel]
        if not front: # fine mist volume
            f=np.zeros((H//8,W//8),np.float32); c,b=cam.P(x,y); np.add.at(f,(np.clip(b/8,0,H//8-1).astype(int),np.clip(c/8,0,W//8-1).astype(int)),al); f=cv2.resize(cv2.GaussianBlur(f,(0,0),5),(W,H)); img+=(np.clip(f*.75,0,.50))[...,None]*np.array([.74,.86,1],np.float32)
    c,b=cam.P(x,y); lit=.55+.45*np.exp(-((x-540)/420)**2); 
    big=R>4.2; dots(img,c[~big],b[~big],R[~big]*cam.z+.4,[(.80,.90,1)]*int((~big).sum()),(al*lit)[~big]*.95,.8)
    for X_,Y_,R_,a_ in zip(c[big],b[big],R[big],al[big]): droplet(img,X_,Y_,R_*1.15,(.75,.88,1),float(a_)*.9)
def shot8b(t,i):
    pr=22.50; press=ss(pr-.05,pr,t)*(1-ss(22.72,22.84,t)); on=t>=pr+.03; dx,dy,r=shake(t,[(pr,.5)],9); cam=Cam(1.05+.05*ss(22.07,23.97,t),560,1080,r,dx-18,dy+40); X,Y=cam.inv(); bs=0
    for t0,a in ((22.56,1),(22.70,.8),(22.84,.7),(22.98,.55)): bs+=decay(t,t0,11,5)*a
    m=np.exp(-(((X-955)/150)**4+((Y-1010)/200)**4)); X2=X-m*bs*(1175-Y)*.085; cp=A['cap']; k=A['btn'].shape[1]/1080
    capm=cv2.remap(cp,(X*k).astype(np.float32),(Y*k).astype(np.float32),cv2.INTER_LINEAR); Y2=Y-press*15*capm; sm=lambda s:cv2.remap(s,(X2*k).astype(np.float32),(Y2*k).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    img=sm(A['btn_g'] if on else A['btn'])
    if t>=pr: g=np.exp(-(((X-505)/420)**2+((Y-1090)/190)**2))*np.exp(-(t-pr)*7); img+=g[...,None]*np.array([1,.75,.6],np.float32)*.45
    gl=np.exp(-(((X-930)/16)**2+((Y-985)/16)**2))*abs(bs)*1.2; img+=gl[...,None]*np.array([1,.9,.6],np.float32)
    fy=kf(t,(22.07,-560),(22.40,20),(22.46,24),(22.50,118),(22.72,118),(22.86,20),(23.35,-250),(23.97,-330)); a=ss(-400,60,fy); q=ss(20,118,fy); shd=np.exp(-(((X-520)/(150-50*q))**2+((Y-1085)/(60-22*q))**2))*.62*ss(-250,100,fy)*(1-.0); img*=1-shd[...,None]
    o=sprite(A['fing2'],cam,540,935+fy,1120,0,1,1-.012*press,axis=0,pivot=(.5,1.)); 
    if o: s,x0,y0=o; s=s.copy(); s[...,:3]*=np.array([1.08,.96,.88],np.float32); over(img,s,x0,y0)
    return finish(img,i,.8,top=.3)
# ------------------------------------------------------------------ timeline
CUT=[(0,shot1),(2.03,shot2),(4.70,shot3),(7.83,shot4),(10.63,shot5),(13.07,shot6),(17.30,shot7),(20.23,shot8a),(22.07,shot8b),(23.97,None)]
FPS=30; NF=723
def scene(i):
    t=(i+.5)/FPS; t=i/FPS+1e-4; fn=[f for a,f in CUT if t>=a-1/60][-1]; tt=max(t,[a for a,f in CUT if t>=a-1/60][-1]); return (fn,tt)
def frame(i,ui=True):
    fn,t=scene(i)
    if fn is None: img=shot1(t-24.1,i); T=0.
    else: img=fn(t,i); T=t
    if not ui: return img
    hud.bars(img,T) if fn else None
    if fn is None or T<2.03-1/60: hud.badge(img,T); 
    hud.captions(img,T); L=hud.label
    if fn is shot1: L(img,"OUCH!",880,800,t,.30,size=72,rot=-5)
    if fn is shot2: hud.slam(img,"VS",230,548,1228,t,2.30); hud.slam(img,"FIGHT!",170,545,1640,t,3.60,rot=4)
    if fn is shot3: L(img,"HOT",112,842,t,6.30); L(img,"SWOLLEN",836,850,t,6.38)
    if fn is shot4: L(img,"ARMY",540,846,t,9.40,size=66)
    if fn is shot5: L(img,"CHOMP!",540,870,t,11.50,size=70,rot=-3)
    if fn is shot6: L(img,"TOO BIG",560,850,t,13.90,size=66,t1=14.63); L(img,"PUS",540,850,t,14.80,size=66)
    if fn is shot7: hud.slam(img,"K.O.!",250,540,1290,t,19.10)
    if fn is shot8a: L(img,"???",540,1600,t,20.60,size=120)
    return img
