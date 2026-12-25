"""Tileable skin maps made from scratch: height (furrow polygons, fine cross lines, pores, flakes) and colour (mottling, freckles). 1 tile = 3 units"""
import numpy as np,cv2
from scipy.spatial import cKDTree
N=2048; T=3.; r=np.random.default_rng(7); g=(np.arange(N)+.5)/N*T; X,Y=np.meshgrid(g,g)
def tn(freq,o=4,seed=0,gain=.5):
    """tileable fractal noise from random Fourier-smoothed grids"""
    out=np.zeros((N,N),np.float32)
    for k in range(o):
        n=int(freq*2**k*T); q=np.random.default_rng(seed*31+k); a=q.normal(0,1,(n,n)).astype(np.float32); a=np.pad(a,3,mode='wrap'); s=N/n; M=np.float32([[1/s,0,3-.5+.5/s],[0,1/s,3-.5+.5/s]]); out+=cv2.warpAffine(a,M,(N,N),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP)*gain**k
    return out/out.std()
def vor(cell,jit,wx,wy,asp=1.,seed=1):
    q=np.random.default_rng(seed); n=int(round(T/cell)); m=int(round(T/(cell*asp))); P=np.stack(np.meshgrid((np.arange(n)+.5)*T/n,(np.arange(m)+.5)*T/m),-1).reshape(-1,2); P[:,0]+=np.tile(np.arange(m)%2,(n,1)).T.reshape(-1)[:len(P)]*T/n*.5; P=(P+q.normal(0,cell*jit,P.shape))%T; t=cKDTree(P,boxsize=T); d,i=t.query(np.stack([(X+wx)%T,(Y+wy)%T],-1).reshape(-1,2),k=2,workers=2); return d[:,0].reshape(N,N),(d[:,1]-d[:,0]).reshape(N,N),i[:,0].reshape(N,N),len(P)
w1,w2=tn(1.6,3,1)*.035,tn(1.6,3,2)*.035
d1,e1,i1,n1=vor(.27,.22,w1,w2,.80,1); d2,e2,i2,n2=vor(.105,.24,w1*1.6,w2*1.6,.75,2); d3,e3,i3,n3=vor(.034,.26,w1,w2,1.,3)
f1=np.exp(-(e1/.030)**1.5); f2=np.exp(-(e2/.016)**1.5); f3=np.exp(-(e3/.007)**1.4)
puff=np.clip(e1/.16,0,1)**.55*.55+np.clip(e2/.07,0,1)**.6*.28; q=np.random.default_rng(9); lev=q.normal(0,1,n2)[i2]*.05+q.normal(0,1,n3)[i3]*.025
h=puff-.75*f1-.26*f2-.07*f3+lev+.05*tn(9,5,5,.62)+.018*tn(60,3,6)
P=q.uniform(0,T,(70,2)); dp,_=cKDTree(P,boxsize=T).query(np.stack([X,Y],-1).reshape(-1,2),workers=2); dp=dp.reshape(N,N); h-=.85*np.exp(-(dp/.020)**2)-.14*np.exp(-((dp-.045)/.02)**2)
np.save('mz/tex/pores.npy',P); h=(h-np.percentile(h,.1))/(np.percentile(h,99.9)-np.percentile(h,.1)); cv2.imwrite('mz/tex/skin_h.png',(np.clip(h,0,1)*65535).astype(np.uint16))
m=tn(1.,4,11); m2=tn(3.,4,12); red=np.clip(.5+.22*m+.12*m2,0,1); fre=np.clip(tn(4,2,13)-1.9,0,1)
c=np.array([.80,.52,.39])[None,None]*(1+.05*tn(12,4,14))[...,None]; c=c*(1-red[...,None]*np.array([.02,.24,.26])); c*=1-.30*fre[...,None]*np.array([.6,1,1]); c*=1-(.16*f1+.08*f2)[...,None]*np.array([.4,1,1]); c*=1-.35*np.exp(-(dp/.028)**2)[...,None]*np.array([.6,1,1]); cv2.imwrite('mz/tex/skin_c.png',(np.clip(c,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1],[16,3])
cv2.imwrite('z.jpg',np.hstack([cv2.cvtColor((np.clip(h,0,1)*255).astype(np.uint8),cv2.COLOR_GRAY2BGR)[:900,:900],cv2.imread('mz/tex/skin_c.png')[:900,:900]]))
