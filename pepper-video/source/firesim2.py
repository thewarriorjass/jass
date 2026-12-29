"""Fire simulator, second version: gas is pulled up fast, many small tongues, wraps around sideways (so cards can sit next to each other).
python firesim2.py wall|torch|burst  -> tex/fire2/<clip>/<frame>.png"""
import sys,os,numpy as np,cv2
from scipy.ndimage import gaussian_filter
from scipy import fft as F
cv2.setNumThreads(1); HERE=os.path.dirname(os.path.abspath(__file__))
def run(name,frames=96,sub=3,warm=45):
    r=np.random.default_rng(3); nx,ny=(384,448) if name=='wall' else (288,448) if name=='torch' else (416,416); X,Y=np.meshgrid(np.arange(nx,dtype=np.float32),np.arange(ny,dtype=np.float32),indexing='ij'); Z=lambda:np.zeros((nx,ny),np.float32); u,v,T=Z(),Z(),Z()
    kx=2*np.pi*np.fft.fftfreq(nx)[:,None]; ky=2*np.pi*np.fft.rfftfreq(ny)[None]; lap=(2*np.cos(kx)-2)+(2*np.cos(ky)-2); lap[0,0]=1; bl=np.clip(np.minimum(Y,ny-1-Y)/10,0,1)
    def ad(q,bx,by): P=np.concatenate([q[-24:],q,q[:24]]); return cv2.remap(P,by,bx+24,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
    dx=lambda q:(np.roll(q,-1,0)-np.roll(q,1,0))*.5
    dy=lambda q:np.pad((q[:,2:]-q[:,:-2])*.5,((0,0),(1,1)))
    def nz(sx,sy,k):      # smooth random field that changes with time
        g=np.random.default_rng(k); return None
    NX=r.normal(0,1,(64,nx//10+1)); NX2=r.normal(0,1,(400,nx//22+1)); out=0; os.makedirs(f'{HERE}/tex/fire2/{name}',exist_ok=True); W0=warm if name!='burst' else 0; steps=(frames+W0)*sub; UP={'wall':3.4,'torch':4.2,'burst':.6}[name]
    for k in range(steps):
        t=k/sub/30.; 
        if name=='burst':
            d0=np.hypot(X-nx/2,Y-ny*.40); an=np.arctan2(Y-ny*.40,X-nx/2); on=max(0,1-t/.22); src=np.exp(-(d0/(26+7*np.sin(an*5+1)+5*np.sin(an*9+2)))**2)*(on>0); amt=.8
            jet=1+.42*np.sin(an*7+.6)+.35*np.sin(an*12+2.2)+.25*np.sin(an*19+4.); u+=(X-nx/2)/(d0+3)*np.exp(-(d0/60)**2)*5.2*on*jet; v+=(Y-ny*.40)/(d0+3)*np.exp(-(d0/60)**2)*5.2*on*jet
        else:
            a=(t*9)%len(NX2); i=int(a); f=a-i; f=f*f*(3-2*f); row=(1-f)*NX2[i]+f*NX2[(i+1)%len(NX2)]; row=np.r_[row[:-1],row[0]]; n=np.interp(np.arange(nx)/nx*(len(row)-1),np.arange(len(row)),row)[:,None]; b=(t*17)%len(NX); i=int(b); f=b-i; r2=(1-f)*NX[i]+f*NX[(i+1)%64]; r2=np.r_[r2[:-1],r2[0]]; n2=np.interp(np.arange(nx)/nx*(len(r2)-1),np.arange(len(r2)),r2)[:,None]
            q=np.clip(.55+.55*n+.30*n2,0,1.5); q=q if name=='wall' else q*0+1.*np.exp(-((X-nx/2-10*math_sin(t*11))/(26+8*math_sin(t*17+1)))**2); src=np.exp(-((Y-16)/(13 if name=='wall' else 20))**2)*q; amt=.36
        T=np.minimum(T+(src*amt).astype(np.float32),1.5); v+=T*{'wall':.30,'torch':.30,'burst':.26}[name]
        w=dx(v)-dy(u); g=np.abs(w); gx,gy=dx(g),dy(g); m=np.sqrt(gx*gx+gy*gy)+1e-4; e=.26; u+=e*(gy/m)*w; v-=e*(gx/m)*w
        g=gaussian_filter(r.normal(0,1,(nx//14+2,ny//14+2)),.8); g=cv2.resize(g.astype(np.float32),(ny,nx),interpolation=cv2.INTER_CUBIC); u+=g*1.1*np.clip(T*3,0,1)
        dv=dx(u)+dy(v)-(np.exp(-(np.hypot(X-nx/2,Y-ny*.40)/48)**2)*.24*max(0,1-t/.22) if name=='burst' else 0)
        p=F.irfft2(F.rfft2(dv)/lap,s=dv.shape).astype(np.float32); u-=dx(p); v-=dy(p); u*=.985*bl+.0; v*=.982; k_=np.minimum(1,13/(np.sqrt(u*u+v*v)+1e-6)); u*=k_; v*=k_
        bx,by=X-u,Y-v-UP; bx,by=bx.astype(np.float32),by.astype(np.float32); T=ad(T,bx,by); u,v=ad(u,bx,by),ad(v,bx,by); c={'wall':.0125,'torch':.0105,'burst':.0115}[name]; T=np.maximum(T-c*(1+1.3*np.clip(.55-T,0,1)),0)
        if k%sub==sub-1 and k//sub>=W0:
            q=np.clip(T/1.2,0,1)*np.clip((ny-4-Y)/70,0,1)*(np.clip(np.minimum(X,nx-X)/16,0,1) if name!='wall' else 1)*(np.clip(Y/16,0,1) if name=='burst' else 1); cv2.imwrite(f'{HERE}/tex/fire2/{name}/{out:03d}.png',(q.T[::-1]*255).astype(np.uint8)); out+=1
    print(name,out)
from math import sin as math_sin
if __name__=='__main__': run(sys.argv[1],frames=int(sys.argv[2]) if len(sys.argv)>2 else 96)
