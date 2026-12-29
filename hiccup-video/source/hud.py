"""Everything that is text: captions, small labels, health bars, VS / FIGHT / K.O. Drawn in Anton at 2x and cached."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache
W,H=1080,1920; FONT=__file__.rsplit('/',1)[0]+'/Anton.ttf'
WHITE=(255,255,255); YEL=(255,214,10)
CAPS=[(0.00,2.03,["YOU NEVER PULLED OUT","THAT *SPLINTER*"]),(2.03,3.57,["SO YOUR BODY GOES TO","*WAR*"]),(3.57,4.70,["LET'S *WATCH*"]),
(4.70,6.20,["FIRST, BLOOD *RUSHES IN*"]),(6.20,7.83,["THAT'S THE *RED, PUFFY*","PART"]),(7.83,9.27,["THEN THE *ARMY* ARRIVES"]),(9.27,10.63,["*WHITE BLOOD CELLS!*"]),
(10.63,13.07,["THEY *EAT* EVERY GERM","THAT CAME IN WITH IT"]),(13.07,14.63,["BUT WOOD? *TOO BIG* TO","EAT"]),(14.63,17.30,["FALLEN SOLDIERS PILE","UP: *PUS*"]),
(17.30,19.00,["PUS AND NEW SKIN PUSH","IT *UP...*"]),(19.00,20.23,["AND *OUT!*"]),(20.23,22.07,["NEXT TRIP: INSIDE A","*SNEEZE*"]),(22.07,23.97,["*SUBSCRIBE* SO YOU DON'T","MISS IT"])]
def tokens(line):
    out=[];y=False
    for k,p in enumerate(line.split('*')):
        if p: out.append((p,k%2==1))
    return out
@lru_cache(None)
def text(lines,size,stroke=.12,shadow=.09,fill=None,lead=1.22,track=0.0):
    """-> premultiplied RGBA float32 at 1x"""
    S=2; f=ImageFont.truetype(FONT,size*S); st=int(size*stroke*S); pad=st*3+int(size*S*.3)
    ws=[sum(f.getlength(p) for p,_ in tokens(l)) for l in lines]; w=int(max(ws))+2*pad; h=int(size*lead*S*len(lines))+2*pad
    im=Image.new('RGBA',(w,h)); out=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(im); o=ImageDraw.Draw(out)
    for i,l in enumerate(lines):
        x=(w-ws[i])/2; y=pad+i*size*lead*S
        for p,hl in tokens(l):
            o.text((x,y),p,font=f,fill=(8,6,8,255),stroke_width=st,stroke_fill=(8,6,8,255)); d.text((x,y),p,font=f,fill=(YEL if hl else (fill or WHITE))+(255,)); x+=f.getlength(p)
    sh=Image.new('RGBA',(w,h)); sh.paste(out,(0,int(size*shadow*S)),out); a=np.asarray(sh.filter(ImageFilter.GaussianBlur(size*.05*S)),np.float32)/255; a[...,:3]=0; a[...,3]*=.75
    def ov(b,t): t=np.asarray(t,np.float32)/255; t=t.copy(); t[...,:3]*=t[...,3:]; return t+b*(1-t[...,3:])
    # soft vertical shading so the letters read as lit, not flat
    fi=np.asarray(im,np.float32).copy(); g=np.zeros(h,np.float32)
    for i in range(len(lines)):
        y0=pad+i*size*lead*S+size*S*.28; yy=(np.arange(h)-y0)/(size*S*.92); m=(yy>=-.2)&(yy<=1.2); g[m]=np.clip(yy[m],0,1)
    fi[...,:3]*=(1-.16*g)[:,None,None]
    r=ov(ov(a,out),fi.clip(0,255).astype(np.uint8)); return cv2.resize(r,(w//S,h//S),interpolation=cv2.INTER_AREA)
def paste(img,rgba,cx,cy,sc=1.,op=1.,rot=0.):
    h,w=rgba.shape[:2]
    if sc!=1. or rot:
        M=cv2.getRotationMatrix2D((w/2,h/2),rot,sc); nw,nh=int(w*sc*1.15)+4,int(h*sc*1.15+w*abs(np.sin(np.radians(rot))))+4; M[0,2]+=nw/2-w/2; M[1,2]+=nh/2-h/2; rgba=cv2.warpAffine(rgba,M,(nw,nh),flags=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR); h,w=nh,nw
    x,y=int(round(cx-w/2)),int(round(cy-h/2)); x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,img.shape[1]),min(y+h,img.shape[0])
    if x1<=x0 or y1<=y0: return
    s=rgba[y0-y:y1-y,x0-x:x1-x]*op; r=img[y0:y1,x0:x1]; r*=1-s[...,3:]; r+=s[...,:3]
def pop(t,d=.16,over=.18):
    if t<0: return 0
    u=min(t/d,1); return 1+over*np.sin(u*np.pi)*(1-u)*1.6-(1-u)**2*.35
CAP_Y=430
def captions(img,t):
    for a,b,lines in CAPS:
        if a<=t<b-1e-6:
            r=text(tuple(lines),92); y0=CAP_Y+(56 if len(lines)>1 else 0)
            paste(img,r,W/2,y0,pop(t-a) if a>0 else 1.0)
def badge(img,t):
    r=text(("BODY TRIP #10",),50,stroke=.0,shadow=.0); h,w=r.shape[:2]; bw,bh=362,82; x,y=int(W/2-bw/2),236-bh//2
    S=2; m=Image.new('L',(bw*S,bh*S)); ImageDraw.Draw(m).rounded_rectangle([0,0,bw*S-1,bh*S-1],18*S,fill=255); m=np.asarray(m.resize((bw,bh),Image.LANCZOS),np.float32)/255
    sh=cv2.GaussianBlur(np.pad(m,30),(0,0),9)*.7; yy=y-30+8; img[yy:yy+sh.shape[0],x-30:x-30+sh.shape[1]]*=(1-sh)[...,None]
    g=np.linspace(1.12,.78,bh)[:,None,None]; c=np.array([.80,.07,.10],np.float32)*g; c[:3]=np.array([1,.45,.45]); R=img[y:y+bh,x:x+bw]; R[:]=R*(1-m[...,None])+c*m[...,None]; paste(img,r,W/2,236)
def label(img,s,cx,cy,t,t0,size=58,t1=99,rot=0):
    if t0<=t<t1: paste(img,text((s,),size,stroke=.13),cx,cy,pop(t-t0,.14,.3),min(1,(t1-t)/.1),rot)
def interp(t,k): return float(np.interp(t,[a for a,_ in k],[b for _,b in k]))
SPL=[(2.15,0),(2.65,1),(10.6,1),(11.5,1),(11.62,.89),(12.2,.89),(12.32,.78),(12.9,.78),(13.0,.67),(14.6,.65),(17.3,.62),(18.6,.12),(18.98,.08),(19.03,0)]
BOD=[(2.15,0),(2.65,1),(13.6,1),(14.2,.97),(14.8,.95),(16.9,.88),(19.0,.88),(19.6,.93),(20.2,.96)]
def bar(img,x,y,w,h,v,col,ghost):
    S=3; m=Image.new('L',(w*S,h*S)); ImageDraw.Draw(m).rounded_rectangle([0,0,w*S-1,h*S-1],h*S//2,fill=255); m=np.asarray(m.resize((w,h),Image.LANCZOS),np.float32)/255
    P=26; sh=cv2.GaussianBlur(np.pad(m,P),(0,0),8)*.65; img[y-P+5:y+h+P+5,x-P:x+w+P]*=(1-sh)[...,None]
    e=3; mo=Image.new('L',((w+2*e)*S,(h+2*e)*S)); ImageDraw.Draw(mo).rounded_rectangle([0,0,(w+2*e)*S-1,(h+2*e)*S-1],(h+2*e)*S//2,fill=255); mo=np.asarray(mo.resize((w+2*e,h+2*e),Image.LANCZOS),np.float32)[...,None]/255
    r=img[y-e:y+h+e,x-e:x+w+e]; r[:]=r*(1-mo)+np.array([.03,.02,.025])*mo
    xs=np.arange(w,dtype=np.float32); yy=np.linspace(0,1,h)[:,None]; fm=np.clip(v*w-xs,0,1)[None]*m; gm=np.clip(ghost*w-xs,0,1)[None]*m*(1-fm)
    sh_=(1.10-.55*yy)+.55*np.exp(-((yy-.22)/.10)**2); c=np.asarray(col,np.float32)*sh_[...,None]; r=img[y:y+h,x:x+w]; trk=np.array([.15,.03,.04],np.float32)*(.6+.6*yy)[...,None]
    r[:]=r*(1-m[...,None])+trk*m[...,None]; r[:]=r*(1-gm[...,None])+np.array([.95,.25,.18])*gm[...,None]; r[:]=r*(1-fm[...,None])+np.clip(c,0,1)*fm[...,None]
def bars(img,t):
    if not 2.1<=t<20.23: return
    y=662; h=26; w=470; s=interp(t,SPL); b=interp(t,BOD); gs=max(s,interp(t-.28,SPL)) if 3<t<19 else s; gb=max(b,interp(t-.28,BOD)) if t>3 and t<19 else b
    red=s<.2 and t>4; bar(img,46,y,w,h,s,(.93,.16,.12) if red else (1.0,.76,.08),gs); bar(img,W-46-w,y,w,h,b,(.20,.80,.36),gb)
    paste(img,text(("SPLINTER",),34,stroke=.14),162,y+62); paste(img,text(("YOUR BODY",),34,stroke=.14),W-166,y+62)
@lru_cache(None)
def metal(s,size,tint=(1,1,1)):
    """Brushed steel lettering with bevel for VS / FIGHT! / K.O.!"""
    S=2; f=ImageFont.truetype(FONT,size*S); w=int(f.getlength(s))+size*S; h=int(size*S*1.9); m=Image.new('L',(w,h)); ImageDraw.Draw(m).text((w/2,h/2),s,font=f,fill=255,anchor='mm'); a=np.asarray(m,np.float32)/255
    dist=cv2.distanceTransform((a>.5).astype(np.uint8),cv2.DIST_L2,5); bev=size*S*.045; hgt=np.minimum(dist/bev,1); hgt=cv2.GaussianBlur(hgt,(0,0),size*S*.008); gx=cv2.Sobel(hgt,cv2.CV_32F,1,0)*bev*.12; gy=cv2.Sobel(hgt,cv2.CV_32F,0,1)*bev*.12
    n=np.stack([-gx,-gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); r=np.random.default_rng(2); br=cv2.GaussianBlur(r.normal(size=(h,w)).astype(np.float32),(0,0),sigmaX=size*S*.25,sigmaY=.7); br/=br.std()
    yy=np.linspace(-1,1,h)[:,None]; refl=.42+.30*np.sin(yy*9+n[...,0]*3+n[...,1]*5)+.05*br; L=np.clip(n@np.array([-.5,-.65,.57]),0,1); c=refl*.75+.5*L+.9*L**24; c=np.clip(c,0,1.2)[...,None]*np.asarray(tint,np.float32)
    o=cv2.GaussianBlur(cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(size*S*.16)|1,)*2)),(0,0),1.2); sh=cv2.GaussianBlur(np.roll(o,int(size*S*.07),0),(0,0),size*S*.06)*.8
    out=np.zeros((h,w,4),np.float32); out[...,3]=sh; ob=o[...,None]; out[...,:3]=out[...,:3]*(1-ob)+.02*ob; out[...,3]=out[...,3]*(1-o)+o; A=a[...,None]; out[...,:3]=out[...,:3]*(1-A)+np.clip(c,0,1)*A; out[...,3]=out[...,3]*(1-a)+a
    return cv2.resize(out,(w//S,h//S),interpolation=cv2.INTER_AREA)
def slam(img,s,size,cx,cy,t,t0,t1=99,rot=0,tint=(1,1,1)):
    if t0<=t<t1: u=min((t-t0)/.12,1); paste(img,metal(s,size,tint),cx,cy,1+1.3*(1-u)**2,min(1,.3+u)*min(1,(t1-t)/.08),rot)
if __name__=='__main__':
    c=np.zeros((H,W*3,3),np.float32)+np.array([.25,.07,.05]); 
    for k,t in enumerate((1.0,3.8,18.6)):
        v=c[:,k*W:(k+1)*W].copy(); captions(v,t); bars(v,t); 
        if k==0: badge(v,t); label(v,"OUCH!",850,900,t,.3)
        if k==1: slam(v,"VS",190,560,1225,t,2.3); slam(v,"FIGHT!",140,600,1620,t,3.6,rot=4)
        if k==2: slam(v,"K.O.!",210,540,1240,t,18.1); label(v,"PUS",540,900,t,17)
        c[:,k*W:(k+1)*W]=v
    cv2.imwrite('hud.png',cv2.resize((c.clip(0,1)*255).astype(np.uint8)[...,::-1],None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA))
