"""Soundtrack: every effect and the music are synthesised here. Writes stems, then mixes with the voice if present."""
import numpy as np, soundfile as sf, os, json
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; DUR=24.1; N=int(SR*DUR); rng=np.random.default_rng(7)
def bp(x,lo,hi,o=2):
    if lo and hi: s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo: s=butter(o,lo,'high',fs=SR,output='sos')
    else: s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x)
T=lambda d: np.arange(int(d*SR))/SR
nz=lambda d: rng.normal(size=int(d*SR))
def env(d,a=.005,r=None,p=3):
    t=T(d); e=np.minimum(1,t/a); return e*np.exp(-p*t/d*1.6)*np.clip((d-t)/.01,0,1)
def norm(x,p=1.): return x/(np.abs(x).max()+1e-9)*p
def ir(d,dec,lp,seed=1):
    r=np.random.default_rng(seed); t=T(d); L=np.stack([bp(r.normal(size=len(t))*np.exp(-t*dec),80,lp) for _ in range(2)],1); return L/np.sqrt((L**2).sum(0))
HALL=ir(1.8,3.6,5000,3); ROOM=ir(.45,14,7000,4); WET=ir(.25,25,2500,5)
class Track:
    def __init__(s): s.b=np.zeros((N+SR*4,2))
    def add(s,x,t,g=1.,pan=0.,rev=None,mix=.25):
        x=np.asarray(x); x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.414 if x.ndim==1 else x
        if rev is not None: 
            w=np.stack([fftconvolve(x[:,c],rev[:,c]) for c in (0,1)],1); w[:len(x)]*=mix; w[len(x):]*=mix; w[:len(x)]+=x; x=w
        i=int(t*SR); x=x[:len(s.b)-i]; s.b[i:i+len(x)]+=x*g
def thump(f0=120,f1=42,d=.35,p=4,click=.0):
    t=T(d); f=f1+(f0-f1)*np.exp(-t*28); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*p/d); 
    return x*np.minimum(1,t/.002)+click*bp(nz(d),1500,6000)*np.exp(-t*160)
def heart(g=1): 
    x=np.zeros(int(.5*SR)); a=thump(75,38,.26,5); b=thump(90,46,.2,5)*.65; x[:len(a)]+=a; i=int(.17*SR); x[i:i+len(b)]+=b; return bp(np.tanh(x*1.6),0,320)*g
def taiko(g=1,big=False):
    d=1.1 if big else .55; t=T(d); x=thump(150 if big else 180,48 if big else 62,d,5,.5)+.5*np.sin(2*np.pi*(97 if big else 128)*t)*np.exp(-t*9)+.35*bp(nz(d),180,900)*np.exp(-t*22); return np.tanh(x*1.5)*g
def whoosh(d,lo,hi,peak=.6):
    n=nz(d); t=T(d)/d; out=np.zeros_like(n); 
    for k in range(10):
        c=lo*(hi/lo)**(k/9); w=np.exp(-((t-peak*(.55+.45*k/9))/.22)**2); out+=bp(n,c*.8,c*1.25)*w
    return norm(out)
def metal(d=1.6):
    t=T(d); x=sum(a*np.sin(2*np.pi*f*t+p)*np.exp(-t*q) for f,a,p,q in zip([187,311,523,742,1130,1687,2411,3320],[1,.8,.7,.6,.45,.35,.25,.18],rng.uniform(0,6,8),[3,3.4,4,5,6,8,10,13])); return norm(x+.8*bp(nz(d),2000,9000)*np.exp(-t*60)+2.2*thump(130,45,d,8))
def creak(d=.7,f0=70,f1=130):
    t=T(d); f=np.interp(t,[0,d*.4,d],[f0,f1,f0*.8])*(1+.12*np.interp(t,np.linspace(0,d,24),rng.normal(size=24))); ph=np.cumsum(f)/SR; pulse=(np.diff(np.floor(ph),prepend=0)>0).astype(float)*rng.uniform(.4,1,len(t))
    x=sum(g*bp(pulse,c*.9,c*1.1) for c,g in ((420,1),(980,1.2),(1750,.8),(2900,.5))); return norm(x*np.sin(np.pi*t/d)**.6)
def wet(d=.22,f0=300,f1=900,g=1):
    t=T(d); f=f0*(f1/f0)**(t/d); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d)**1.5; n=bp(nz(d),500,3500)*np.exp(-((t-d*.3)/(d*.22))**2); return norm(x+.55*n)*g
def gulp():
    x=np.zeros(int(.5*SR)); 
    for dt,a,b,g in ((0,520,190,.8),(.09,170,430,1),(.21,260,120,.7)):
        w=wet(.17,a,b,g); i=int(dt*SR); x[i:i+len(w)]+=w
    k=thump(110,50,.25,5)*.8; x[int(.05*SR):int(.05*SR)+len(k)]+=k; return norm(bp(x,60,4200))
def bubble():
    d=rng.uniform(.07,.2); f=rng.uniform(110,330); return wet(d,f,f*rng.uniform(1.4,2.3))
def drone(d,notes,lp=420,vib=.15):
    t=T(d); x=np.zeros((len(t),2))
    for f in notes:
        for c in (0,1):
            for det in (-.35,0,.4): x[:,c]+=2*((t*(f+det+.1*c)+rng.random())%1)-1
    x=np.stack([bp(x[:,c],30,lp) for c in (0,1)],1)*(1-vib+vib*np.sin(2*np.pi*.9*t))[:,None]; return norm(x)
def seg(x,a=.05,r=.05):
    n=len(x); e=np.minimum(1,np.arange(n)/(a*SR))*np.minimum(1,(n-np.arange(n))/(r*SR)); return x*(e[:,None] if x.ndim==2 else e)

fx,mu=Track(),Track()
# ---- shot 1
fx.add(norm(bp(nz(.5),2500,9000)*np.exp(-T(.5)*16)+.8*sum(np.sin(2*np.pi*f*T(.5))*np.exp(-T(.5)*9) for f in (1870,1982,2793))),0,.20,rev=HALL,mix=.5)
fx.add(taiko(1,True),0,.55,rev=HALL,mix=.3)
fx.add(creak(.75),.28,.17,-.2,ROOM)
for t in (.45,1.25): fx.add(heart(),t,.75)
# ---- shot 2
fx.add(whoosh(.55,180,2600,.75),1.80,.34,rev=ROOM); fx.add(metal(),2.30,.36,rev=HALL,mix=.4)
fx.add(whoosh(.3,400,4000,.8),3.34,.22); fx.add(taiko(1,True),3.60,.75,rev=HALL,mix=.4); fx.add(metal(.9),3.60,.13)
# ---- shot 3: rushing liquid, faster heartbeat, stretching skin
d=5.9; t=T(d); n=nz(d); gur=np.interp(t,np.linspace(0,d,int(d*14)),rng.uniform(.45,1,int(d*14)))
rush=(bp(n,150,700)*1.0+bp(n,700,2200)*.35)*gur*np.interp(t,[0,.8,2.6,3.2,5.9],[.25,1,.85,.35,.2]); fx.add(seg(norm(rush),.08,.4),4.70,.20,rev=ROOM)
fx.add(whoosh(.4,200,1500,.7),4.45,.22)
for t0 in np.arange(4.85,7.8,.46): fx.add(heart(),t0,.62)
fx.add(creak(.9,38,75),4.95,.10,.2,WET); fx.add(creak(.7,45,60),6.25,.07,-.2,WET)
# ---- shot 4: march with soft wet steps
for i,t0 in enumerate(np.arange(7.9,10.6,.2333)): fx.add(wet(.11,rng.uniform(160,260),rng.uniform(280,420)),t0,.15,rng.uniform(-.7,.7),WET)
fx.add(taiko(1,True),10.02,.55,rev=HALL,mix=.3)
# ---- shot 5: three gulps
for t0,p in ((11.50,.3),(12.20,-.4),(12.90,.45)): fx.add(gulp(),t0-.06,.62,p,WET); fx.add(whoosh(.28,250,1200,.7),t0-.32,.08,p)
# ---- shot 6: lunge, knock, silence, bubbling
fx.add(whoosh(.35,200,1800,.8),13.36,.22); t=T(.4)
knock=norm(sum(g*np.sin(2*np.pi*f*t)*np.exp(-t*q) for f,g,q in ((172,1,22),(410,.8,30),(905,.4,48)))+.3*bp(nz(.4),800,4000)*np.exp(-t*140))
fx.add(knock,13.72,.8,rev=ROOM,mix=.3); fx.add(knock*.4,13.86,.8); fx.add(wet(.28,700,180),13.98,.32,-.3,WET)
for t0 in np.sort(rng.uniform(14.65,17.3,46)): fx.add(bubble(),t0,rng.uniform(.10,.30),rng.uniform(-.7,.7),WET)
d=2.7; fx.add(seg(norm(bp(nz(d),60,260)),.6,.3),14.6,.09)
# ---- shot 7: strain, hold, pop, impact, cheer
d=1.7; t=T(d); st=creak(d,34,150)*np.linspace(.2,1,len(t)); fx.add(st,17.3,.22,rev=WET)
ris=sum(np.sin(2*np.pi*np.cumsum(f*(1+1.2*(t/d)**2))/SR+p) for f,p in ((110,0),(165.4,1),(220.9,2)))*(t/d)**2; fx.add(seg(norm(ris),.1,.012),17.28,.11)
fx.add(seg(norm(bp(nz(d),900,7000)*(t/d)**3),.1,.012),17.28,.13)
for t0 in (17.45,17.9,18.25,18.55,18.78): fx.add(heart(),t0,.6)
pop=norm(wet(.13,240,1300)+1.1*bp(nz(.13),900,5000)*np.exp(-T(.13)*45)); fx.add(pop,18.99,.75,rev=ROOM)
fx.add(taiko(1,True),19.0,1.0,rev=HALL,mix=.5); fx.add(metal(1.4),19.10,.20,rev=HALL); fx.add(whoosh(.9,300,3500,.3),19.02,.26)
for k in range(24): fx.add(wet(.05,rng.uniform(600,1300),rng.uniform(1500,2600)),19.05+rng.exponential(.25),.05,rng.uniform(-.9,.9),ROOM)
d=1.15; t=T(d); ch=np.zeros((len(t),2))   # small crowd: many detuned formant voices
for v in range(34):
    f0=rng.uniform(150,420); vib=1+.02*np.sin(2*np.pi*rng.uniform(4,7)*t+rng.random()*6)+.10*np.sin(np.pi*t/d); ph=np.cumsum(f0*vib)/SR; s=2*(ph%1)-1+.25*nz(d)
    s=sum(g*bp(s,c*.88,c*1.12) for c,g in ((rng.uniform(600,820),1),(rng.uniform(1050,1300),.8),(2600,.25))); o=int(rng.uniform(0,.1)*SR); s=np.roll(s,o); s[:o]=0; p=rng.uniform(0,1); ch[:,0]+=s*(1-p); ch[:,1]+=s*p
ch=norm(ch)*(np.minimum(1,t/.12)*np.minimum(1,(d-t)/.55))[:,None]; fx.add(ch,19.12,.24,rev=HALL,mix=.5)
# ---- shot 8: inhale, sneeze mist, click, bell
d=.95; t=T(d); inh=(bp(nz(d),900,3800)+.5*bp(nz(d),3800,8000))*(t/d)**1.4*np.minimum(1,(d-t)/.03); fx.add(norm(inh),20.27,.17,rev=ROOM)
fx.add(whoosh(.7,500,5000,.25),21.28,.24,rev=ROOM); fx.add(seg(norm(bp(nz(.6),2500,9000)*np.exp(-T(.6)*7)),.005,.05),21.32,.10)
fx.add(whoosh(.35,300,2000,.75),22.12,.12)
c=T(.06); clk=norm(bp(nz(.06),1500,8000)*np.exp(-c*120)+1.3*np.sin(2*np.pi*230*c)*np.exp(-c*70)); fx.add(clk,22.50,.62,rev=ROOM); fx.add(clk[::1]*.5,22.74,.5)
t=T(1.5); bell=norm(sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*q) for f,a,q in ((2093,1,3.2),(4200,.55,4.5),(5652,.4,6),(8340,.2,9))))
for t0,g in ((22.56,1),(22.70,.75),(22.84,.6),(22.98,.45)): fx.add(bell,t0,.17*g,.45,HALL,.3)
fx.add(whoosh(.3,300,3000,.9),23.70,.16)
# ---- music
mu.add(seg(drone(4.75,(36.7,55,73.4)),.02,.3),0,.20)
for t0 in np.arange(0,14.0,.4286/1): 
    mu.add(bp(thump(95,41,.3,6),0,240),t0,.36 if t0>2.03 else .22)
mu.add(seg(drone(3.2,(36.7,55,77.8),520),.05,.1),4.70,.20)
mu.add(seg(drone(6.15,(36.7,55,73.4,87.3),620),.05,.02),7.83,.20)
pat=[(0,1,1),(.2143,0,.45),(.3214,0,.45),(.4286,0,.8),(.6429,0,.5),(.7500,0,.5)]
for bar in np.arange(7.83,13.9,.8571):
    for dt,b,g in pat:
        if bar+dt<13.95: mu.add(taiko(1,bool(b)),bar+dt,.40*g,rng.uniform(-.35,.35),HALL,.22)
        if bar+dt<13.95: mu.add(bp(nz(.09),1800,7000)*np.exp(-T(.09)*45),bar+dt,.045*g,.2,ROOM)
mu.add(seg(drone(2.5,(36.7,38.9),200),1.2,.3),14.75,.13)
b=drone(1.68,(73.4,110,146.8,155.6),2400); b*=(np.linspace(0,1,len(b))**1.6)[:,None]; mu.add(seg(b,.05,.01),17.3,.24)
q=17.3; g=.28
while q<18.92: mu.add(taiko(1),q,g*.42,rng.uniform(-.4,.4),ROOM); q+=max(.06,.24*(1-(q-17.3)/1.9)); g=min(1,g+.05)
mu.add(seg(drone(1.6,(36.7,73.4,110,146.8),1500),.004,1.1),19.0,.30,rev=HALL,mix=.4)
mu.add(seg(drone(3.9,(36.7,55,73.4),480),.3,.12),20.23,.17)
for t0 in np.arange(20.23,24.0,.4286): mu.add(bp(thump(95,41,.3,6),0,240),t0,.30)

if __name__=="__main__":
    os.makedirs('aud',exist_ok=True)
    for n_,tr in (('fx',fx),('mu',mu)): sf.write(f'aud/{n_}.wav',tr.b[:N],SR,subtype='FLOAT'); print(n_,np.abs(tr.b[:N]).max().round(2),np.sqrt((tr.b[:N]**2).mean()).round(3))
