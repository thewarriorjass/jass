"""Voice + ducked music + effects -> aud/mix.wav at -14 LUFS, peaks under -1 dBTP."""
import numpy as np, soundfile as sf, pyloudnorm as pyln, re
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly, fftconvolve
from scipy.ndimage import maximum_filter1d, uniform_filter1d
SR=48000; N=int(24.1*SR); m=pyln.Meter(SR)
P=re.findall(r'\("(\w+)","(.*?)",([\d.]+),([\d.]+),',open('vo2.py').read())
f=lambda x,a,b,g: x+(10**(g/20)-1)*sosfilt(butter(1,[a,b],'band',fs=SR,output='sos'),x)
v=np.zeros(N); PRE=__import__('json').load(open('vo/pre.json'))
for n,l,a,b in P:
    x,s=sf.read(f'vo/{n}.wav'); x=resample_poly(x,2,1); x=x*np.minimum(1,np.arange(len(x))/240)*np.minimum(1,np.arange(len(x))[::-1]/960); x*=.1/np.sqrt((x[np.abs(x)>.01]**2).mean()); i=max(0,int((float(a)-PRE[n])*SR)); x=x[:N-i]; v[i:i+len(x)]+=x
v=sosfilt(butter(2,65,'high',fs=SR,output='sos'),v); v=f(v,90,190,2.0); v=f(v,280,520,-2.0); v=f(v,2300,5200,3.0); v=f(v,7000,12000,1.5)
e=np.sqrt(uniform_filter1d(v**2,int(.02*SR))+1e-10); e=maximum_filter1d(e,int(.03*SR)); e=uniform_filter1d(e,int(.03*SR)); th=.09; g=np.minimum(1,(e/th)**(1/3.-1)); v=np.tanh(v*g*1.35/ .9)*.9
r=np.random.default_rng(4); t=np.arange(int(.18*SR))/SR; w=sosfilt(butter(2,[250,5000],'band',fs=SR,output='sos'),r.normal(size=(2,len(t)))*np.exp(-t*34)); w/=np.sqrt((w**2).sum(1,keepdims=True)); V=np.stack([v+.07*fftconvolve(v,w[c])[:N] for c in (0,1)],1)
fx=sf.read('aud/fx.wav')[0][:N]; mu=sf.read('aud/mu.wav')[0][:N]
a=uniform_filter1d(maximum_filter1d((np.abs(v)>.012).astype(float),int(.22*SR)),int(.10*SR))   # voice activity, smoothed
def presence(x,db): # carve 900-4500 Hz while the voice speaks
    b=sosfiltfilt(butter(2,[900,4500],'band',fs=SR,output='sos'),x,axis=0); return x-b*(a*(1-10**(db/20)))[:,None]
V*=10**((-15.5-m.integrated_loudness(V))/20)
MU=presence(mu,-7)*(10**((-4.5*a)/20))[:,None]*GM if (GM:=.85) else 0
FX=presence(fx,-9)*(10**((-6.5*a)/20))[:,None]*(GF:=.80)
x=V+MU+FX
def tp(y): return np.abs(resample_poly(y,4,1,axis=0)).max()
def limit(y,c):
    p=np.abs(y).max(1); p=np.maximum(p,np.abs(resample_poly(y,4,1,axis=0)).max(1).reshape(-1,4).max(1)); g=np.minimum(1,c/(p+1e-9)); L=int(.004*SR); g=-maximum_filter1d(-g,2*L+1); 
    k=np.hanning(2*L+1); k/=k.sum(); g=np.convolve(np.pad(g,L,'edge'),k,'valid'); return y*g[:,None]
for _ in range(6): x=x*10**((-14-m.integrated_loudness(x))/20); x=limit(x,10**(-1.6/20))
fo=np.ones(N); fo[-480:]=np.linspace(1,0,480); fo[:96]=np.linspace(0,1,96); x*=fo[:,None]
sf.write('aud/mix.wav',x,SR,subtype='PCM_24')
sf.write('aud/voice_only.wav',V,SR); sf.write('aud/bed.wav',MU+FX,SR)
if __name__=='__main__':
    print('LUFS',round(m.integrated_loudness(x),2),'true peak dB',round(20*np.log10(tp(x)),2))
    k=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9); B=sosfilt(butter(2,[300,4000],'band',fs=SR,output='sos'),np.stack([V.mean(1),(MU+FX).mean(1)]),axis=1)
    for n,l,p,q in P:
        i,j=int(float(p)*SR),int(float(p)*SR)+int(sf.info(f'vo/{n}.wav').duration*SR); print(f'{n:3s} voice {k(V[i:j]):6.1f}  bed {k((MU+FX)[i:j]):6.1f}  speech-band margin {k(B[0,i:j])-k(B[1,i:j]):5.1f} dB  {l}')
