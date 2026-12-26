"""Voice + ducked music + effects -> aud/mix.wav at -14 LUFS, true peak about -1.5 dB."""
import os,sys,json,numpy as np,soundfile as sf,pyloudnorm as pyln
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly,fftconvolve
from scipy.ndimage import maximum_filter1d,uniform_filter1d
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); os.chdir(HERE)
from tl import DUR,ST
SR=48000; N=int(round(DUR*SR)); m=pyln.Meter(SR); VO=json.load(open('vo.json'))
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
f=lambda x,a,b,g:x+(10**(g/20)-1)*bp(x,a,b,1)
r=np.random.default_rng(4)
def imp(d,dec,lo,hi): t=np.arange(int(d*SR))/SR; w=np.stack([bp(r.normal(size=len(t))*np.exp(-t*dec),lo,hi) for _ in (0,1)]); return w/np.sqrt((w**2).sum(1,keepdims=True))
ROOM=imp(.18,34,250,5000); HALL=imp(1.9,3.4,250,6500)
def tidy(v):
    v=sosfilt(butter(2,70,'high',fs=SR,output='sos'),v); v=f(v,110,220,1.5); v=f(v,280,520,-2.); v=f(v,2300,5200,3.); v=f(v,7000,12000,1.5)
    e=np.sqrt(uniform_filter1d(v**2,int(.02*SR))+1e-10); e=maximum_filter1d(e,int(.03*SR)); e=uniform_filter1d(e,int(.03*SR)); return np.tanh(v*np.minimum(1,(e/.09)**(1/3.-1))*1.35/.9)*.9
V=np.zeros((N,2)); act=np.zeros(N); parts=[]
for o in VO:
    x,s=sf.read('vox/'+o['file']); x=x*np.minimum(1,np.arange(len(x))/200)*np.minimum(1,np.arange(len(x))[::-1]/900); x=x*.1/np.sqrt((x[np.abs(x)>.012*np.abs(x).max()/.3]**2).mean()); y=tidy(x)*10**(o.get('db',0)/20)
    if o.get('mega'): z=np.tanh(bp(y,350,3800)*6)*.18; y=y*.8+z*.8
    pan=o.get('pan',0.); y2=np.stack([y*(1-max(0,pan)),y*(1+min(0,pan))]); hall=o.get('hall',0.); L=len(y)+(int(1.9*SR) if hall else int(.18*SR)); w=np.zeros((2,L)); w[:,:len(y)]=y2
    for c in (0,1): q=fftconvolve(y,ROOM[c])[:L]*.07; w[c,:len(q)]+=q
    if hall:
        for c in (0,1): q=fftconvolve(y,HALL[c])[:L]*hall; w[c,:len(q)]+=q
    i=int(o['t']*SR); a=max(0,-i); i=max(0,i); w=w[:,a:a+N-i]; V[i:i+w.shape[1]]+=w.T; k=min(N-i,len(y)); act[i:i+k]=np.maximum(act[i:i+k],(np.abs(y[:k])>.012).astype(float)); parts.append((o['id'],i,i+k))
for n_,i_,j_ in parts:          # the last word of line d (mouth) trails off: lift it a little
    if n_[0]=='d': k_=j_-int(.56*SR); g_=np.ones(N); g_[k_:j_+int(.1*SR)]=10**(4.5/20); g_=uniform_filter1d(g_,int(.05*SR)); V*=g_[:,None]
fx=sf.read('aud/fx.wav')[0][:N]; mu=sf.read('aud/mu.wav')[0][:N]
a=uniform_filter1d(maximum_filter1d(act,int(.22*SR)),int(.10*SR))
def presence(x,db): b=sosfiltfilt(butter(2,[900,4500],'band',fs=SR,output='sos'),x,axis=0); return x-b*(a*(1-10**(db/20)))[:,None]
V*=10**((-15.5-m.integrated_loudness(V))/20)
MU=presence(mu,-7)*(10**((-5.*a)/20))[:,None]*.62; FX=presence(fx,-9)*(10**((-6.5*a)/20))[:,None]*.62
x=V+MU+FX
def tp(y): return np.abs(resample_poly(y,4,1,axis=0)).max()
def limit(y,c):
    p=np.maximum(np.abs(y).max(1),np.abs(resample_poly(y,4,1,axis=0)).max(1).reshape(-1,4).max(1)); g=np.minimum(1,c/(p+1e-9)); L=int(.004*SR); g=-maximum_filter1d(-g,2*L+1); k=np.hanning(2*L+1); k/=k.sum(); g=np.convolve(np.pad(g,L,'edge'),k,'valid'); return y*g[:,None]
for _ in range(6): x=x*10**((-14-m.integrated_loudness(x))/20); x=limit(x,10**(-1.6/20))
fo=np.ones(N); fo[-480:]=np.linspace(1,0,480); fo[:96]=np.linspace(0,1,96); x*=fo[:,None]
sf.write('aud/mix.wav',x,SR,subtype='PCM_24'); sf.write('aud/voice_only.wav',V,SR); sf.write('aud/bed.wav',MU+FX,SR)
print('LUFS',round(m.integrated_loudness(x),2),'true peak dB',round(20*np.log10(tp(x)),2),'dur',len(x)/SR)
k=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9); B=sosfilt(butter(2,[300,4000],'band',fs=SR,output='sos'),np.stack([V.mean(1),(MU+FX).mean(1)]),axis=1)
for n,i,j in parts: print(f'{n:6s} {i/SR:6.2f}-{j/SR:6.2f} voice {k(V[i:j]):6.1f} bed {k((MU+FX)[i:j]):6.1f} speech-band margin {k(B[0,i:j])-k(B[1,i:j]):5.1f} dB')
j=[(n,round(20*np.log10(np.sqrt((x[int(t*SR):int(t*SR)+int(.4*SR)]**2).mean())+1e-9),1)) for n,t in ST.items()]; print('loudness after each cut',j)
