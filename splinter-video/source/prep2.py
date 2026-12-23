"""Second prep pass: clean finger, nose, pressing finger, button states, pus without 'eyes'."""
from prep import *
from PIL import Image,ImageDraw,ImageFont
import os
def cells(n,src):
    s=src; L=s.max(-1); solid=(cv2.GaussianBlur(L,(0,0),1.5)>.07).astype(np.uint8); solid=cv2.morphologyEx(solid,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); ff=np.pad(solid,1); fl=ff.copy(); cv2.floodFill(fl,np.zeros((fl.shape[0]+2,fl.shape[1]+2),np.uint8),(0,0),2); solid=(fl!=2)[1:-1,1:-1].astype(np.uint8)
    core=cv2.morphologyEx(solid,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(45,45))); core=cv2.erode(core,np.ones((5,5),np.uint8)); c=cv2.GaussianBlur(core.astype(np.float32),(0,0),2.2); near=cv2.GaussianBlur(cv2.dilate(solid,np.ones((9,9),np.uint8)).astype(np.float32),(0,0),2)
    a=np.maximum(c,np.clip((L-.05)/.35,0,1)*near); o=np.dstack([s*np.maximum(near,c)[...,None],a]); save(n,crop(o))
def mid(p,w): im=rd(p); c=im.shape[1]//2; return im[:,c-w//2:c+w//2]
def main():
    cells('wbc1',rd('src/wbc1.png')); cells('wbc2',mid('img/wbc2.png',1660)); cells('dead',mid('img/dead.png',1660)); cells('claw',mid('img/claw.png',1660))
    # pus: cloud over the dark centres so nothing reads as an eye
    p=np.load('src/pus.npy').astype(np.float32); rgb=p[...,:3].copy()
    for ks in (25,41,61):
        K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(ks,ks)); cl=cv2.GaussianBlur(cv2.morphologyEx(rgb,cv2.MORPH_CLOSE,K),(0,0),3); w=cv2.GaussianBlur(ss_v(.03,.10,(cl-rgb)[...,1]).astype(np.float32),(0,0),2.5)[...,None]*ss_v(.9,1.,p[...,3:]); rgb=rgb*(1-w*.88)+cl*.95*w*.88
    q=rgb.astype(np.float32); save('pus',np.dstack([q,p[...,3]]))
    # finger without the small sliver
    f=cv2.imread('src/finger.png'); h,w=f.shape[:2]; k=w/540; m=np.zeros((h,w),np.uint8); cv2.line(m,(int(192*k),int(655*k)),(int(343*k),int(545*k)),255,int(26*k)); cv2.circle(m,(int(283*k),int(612*k)),int(24*k),255,-1)
    s=cv2.resize(f,(w//3,h//3),interpolation=cv2.INTER_AREA); ms=cv2.dilate(cv2.resize(m,(w//3,h//3)),np.ones((5,5),np.uint8)); fi=cv2.inpaint(s,(ms>40).astype(np.uint8)*255,11,cv2.INPAINT_TELEA); fi=cv2.GaussianBlur(fi,(0,0),3); fi=cv2.resize(fi,(w,h),interpolation=cv2.INTER_CUBIC).astype(np.float32); don=np.roll(f,(int(95*k),int(0*k)),(0,1)).astype(np.float32); det=don-cv2.GaussianBlur(don,(0,0),14); a=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9),np.uint8)).astype(np.float32)/255,(0,0),6)[...,None]; cv2.imwrite('src/finger_clean.png',(f*(1-a)+(fi+det*.8)*a).clip(0,255).astype(np.uint8))
    # nose without its static droplets
    n=rd('src/nose.png'); L=n.max(-1); m=(cv2.GaussianBlur(L,(0,0),5)>.045).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(91,91))); H_,W_=m.shape; k=W_/540
    pts=np.array([[62,540],[72,580],[90,605],[120,629],[148,646],[164,648],[182,638],[205,625],[230,612],[255,604],[275,602],[300,605],[325,615],[350,625],[372,640],[388,648],[402,643],[430,628],[455,603],[472,575],[484,540],[500,400],[470,270],[70,270],[40,400]],np.float32)*k
    pm=np.zeros((H_,W_),np.uint8); cv2.fillPoly(pm,[pts.astype(np.int32)],1); a=cv2.GaussianBlur(pm.astype(np.float32),(0,0),3.2*k/2); a=cv2.GaussianBlur(cv2.erode(pm,np.ones((5,5),np.uint8)).astype(np.float32),(0,0),6)
    med=cv2.medianBlur((n*255).astype(np.uint8),13).astype(np.float32)/255; dot=cv2.GaussianBlur(ss_v(.05,.12,(n-med).max(-1)).astype(np.float32),(0,0),1.2)*ss_v(520*k,560*k,np.arange(H_,dtype=np.float32))[:,None]; n2=n*(1-dot[...,None])+med*dot[...,None]
    lum=ss_v(.012,.05,cv2.GaussianBlur(n2.max(-1),(0,0),4)); hole=np.exp(-((np.arange(W_)[None]-190*k)/(75*k))**4-((np.arange(H_)[:,None]-530*k)/(60*k))**4)+np.exp(-((np.arange(W_)[None]-350*k)/(75*k))**4-((np.arange(H_)[:,None]-530*k)/(60*k))**4); ins=cv2.GaussianBlur(cv2.erode(pm,np.ones((61,61),np.uint8)).astype(np.float32),(0,0),12); al=a*np.maximum(lum,np.maximum(ins,np.clip(hole,0,1))); s=np.dstack([n2*a[...,None],al]).astype(np.float32); print('nose',s.shape); save('nose',crop(s))
    # pressing finger = photo minus clean plate
    b=rd('src/button.png'); c=mid('img/cleanbutton.png',944); c=cv2.resize(c,(b.shape[1],b.shape[0]),interpolation=cv2.INTER_CUBIC); k=b.shape[1]/540; d=np.abs(b-c).max(-1); m=(cv2.GaussianBlur(d,(0,0),2)>.13).astype(np.uint8); m[:, :int(165*k)]=0; m[:,int(355*k):]=0; m[int(478*k):]=0; m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61))); fl=np.pad(m,1); fl[0]=0; f2=fl.copy(); cv2.floodFill(f2,np.zeros((f2.shape[0]+2,f2.shape[1]+2),np.uint8),(0,f2.shape[0]-1),2); m=(f2!=2)[1:-1,1:-1].astype(np.uint8); nm,lab,st,_=cv2.connectedComponentsWithStats(m); m=(lab==1+np.argmax(st[1:,4])).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41))); a=cv2.GaussianBlur(cv2.erode(m,np.ones((7,7),np.uint8)).astype(np.float32),(0,0),2.2); a[:12]=a[12]; x0,x1=int(165*k),int(355*k); y1=np.where(a.max(1)>.4)[0].max()+4; s=np.dstack([b*a[...,None],a])[:y1,x0:x1]; save('fing2',s); print('finger box',x0/k,x1/k,y1/k)
    # button states with printed text
    plate=cv2.GaussianBlur(c,(0,0),.6); H_,W_=plate.shape[:2]; S=W_/1080; cp=np.array([(327,987),(673,987),(735,1000),(780,1024),(806,1060),(813,1090),(811,1130),(790,1172),(735,1203),(271,1203),(215,1175),(196,1130),(194,1069),(210,1030),(250,1002)],np.float32)*S; cap=np.zeros((H_,W_),np.uint8); cv2.fillPoly(cap,[cp.astype(np.int32)],1); cap=cv2.GaussianBlur(cap.astype(np.float32),(0,0),5*S); cap=ss_v(.35,.65,cap).astype(np.float32); cap=cv2.GaussianBlur(cap,(0,0),1.5)
    calm=np.exp(-((np.arange(W_)[None]/S-503)/265)**6-((np.arange(H_)[:,None]/S-1092)/62)**4).astype(np.float32)[...,None]; plate=plate*(1-calm*.9)+cv2.GaussianBlur(cv2.medianBlur((plate*255).clip(0,255).astype(np.uint8),101).astype(np.float32)/255,(0,0),9)*calm*.9
    cv2.imwrite('src/cap.png',(cap.clip(0,1)*255).astype(np.uint8))
    def txt(img,s,size,col):
        f=ImageFont.truetype('Anton.ttf',int(size*S)); t=Image.new('L',(W_,H_)); d=ImageDraw.Draw(t); d.text((503*S,1098*S/.80),s,font=f,fill=255,anchor='mm') if False else d.text((503*S,1092*S),s,font=f,fill=255,anchor='mm'); t=np.asarray(t,np.float32)/255; M=np.float32([[1,0,0],[0,.84,1092*S*(1-.84)]]); t=cv2.warpAffine(t,M,(W_,H_),flags=cv2.INTER_AREA); e=cv2.GaussianBlur(np.roll(t,3,0),(0,0),2.5); img=img*(1-.45*(e*(1-t))[...,None]); lit=(.80+.40*cv2.GaussianBlur(img.max(-1),(0,0),30)[...,None]).clip(0,1.02); return img*(1-t[...,None]*.985)+np.array(col,np.float32)*lit*t[...,None]*.985
    g=plate.mean(-1,keepdims=True)*np.array([1.02,1.04,1.08],np.float32)*1.05+.03; gray=plate*(1-cap[...,None])+g*cap[...,None]; w=lambda n,im: cv2.imwrite(n,(im.clip(0,1)*255).astype(np.uint8)[...,::-1]); w('src/btn.png',txt(plate,'SUBSCRIBE',116,(1,.98,.96))); w('src/btn_gray.png',txt(gray,'SUBSCRIBED',108,(1,1,1)))
def ss_v(a,b,x): u=np.clip((x-a)/(b-a),0,1); return u*u*(3-2*u)
def ss_(a,b,h,w): return None
if __name__=='__main__': main()
