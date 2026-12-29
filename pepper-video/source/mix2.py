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
def tidy(v,ratio=1.7):
    # warm and close, only lightly squeezed: soft words stay soft, shouts stay shouts
    v=sosfilt(butter(2,70,'high',fs=SR,output='sos'),v); v=f(v,110,240,2.2); v=f(v,300,560,-1.8); v=f(v,2400,4800,2.2); v=f(v,5600,8200,-1.2); v=f(v,9000,13000,1.8)
    e=np.sqrt(uniform_filter1d(v**2,int(.025*SR))+1e-10); e=maximum_filter1d(e,int(.04*SR)); e=uniform_filter1d(e,int(.05*SR)); return np.tanh(v*np.minimum(1,(e/.10)**(1/ratio-1))*1.15/.95)*.95
V=np.zeros((N,2)); act=np.zeros(N); parts=[]
for o in VO:
    x,s=sf.read('vox/'+o['file']); x=x*np.minimum(1,np.arange(len(x))/200)*np.minimum(1,np.arange(len(x))[::-1]/900); x=x*.1/np.sqrt((x[np.abs(x)>.012*np.abs(x).max()/.3]**2).mean()); y=tidy(x)*10**(o.get('db',0)/20)
    if o.get('fx')=='lift': y=np.tanh(bp(y,380,3400)*3.)*.42; y=y+.30*np.r_[np.zeros(int(.045*SR)),y[:-int(.045*SR)]]      # little loudspeaker in the ceiling
    if o.get('fx')=='guard': y=y+.16*np.tanh(bp(y,300,3000)*6)
    pan=o.get('pan',0.); y2=np.stack([y*(1-max(0,pan)),y*(1+min(0,pan))]); hall=o.get('hall',0.); L=len(y)+(int(1.9*SR) if hall else int(.18*SR)); w=np.zeros((2,L)); w[:,:len(y)]=y2
    for c in (0,1): q=fftconvolve(y,ROOM[c])[:L]*.07; w[c,:len(q)]+=q
    if hall:
        for c in (0,1): q=fftconvolve(y,HALL[c])[:L]*hall; w[c,:len(q)]+=q
    i=int(o['t']*SR); a=max(0,-i); i=max(0,i); w=w[:,a:a+N-i]; V[i:i+w.shape[1]]+=w.T; k=min(N-i,len(y)); act[i:i+k]=np.maximum(act[i:i+k],(np.abs(y[:k])>.012).astype(float)); parts.append((o['id'],i,i+k))
fx,mu=[np.pad(q,((0,max(0,N-len(q))),(0,0)))[:N] for q in (sf.read("aud/fx.wav")[0],sf.read("aud/mu.wav")[0])]
a=uniform_filter1d(maximum_filter1d(act,int(.22*SR)),int(.10*SR))
def presence(x,db): b=sosfiltfilt(butter(2,[900,4500],'band',fs=SR,output='sos'),x,axis=0); return x-b*(a*(1-10**(db/20)))[:,None]
V*=10**((-15.5-m.integrated_loudness(V))/20)
for l,w,db in json.load(open('lift.json')) if os.path.exists('lift.json') else []:      # single words that got lost: [line, word, dB]
    for _,a_,b_ in [q for n,W in json.load(open('words.json')) if n==l for q in W if q[0].lower().strip('.,!?')==w]: t_=np.arange(N)/SR; V*=(1+(10**(db/20)-1)*np.clip(np.minimum((t_-a_+.05)/.05,(b_+.12-t_)/.10),0,1))[:,None]
MU=presence(mu,-7)*(10**((-4.5*a)/20))[:,None]*.66; FX=presence(fx,-9)*(10**((-6.*a)/20))[:,None]*.62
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
