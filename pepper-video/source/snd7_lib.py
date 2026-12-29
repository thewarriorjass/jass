"""Extra instruments for episode 7: farts of every size, elevator music, gurgles, elevator bits (all synthesised, nothing sampled)"""
import numpy as np
def make(SR,rng,bp,nz,norm,T):
    def lips(d,f,flut=(22,30),wet=.35,tight=.5,rough=.10,q=(260,620,1150)):
        """a loose ring of muscle buzzing in an air stream. f: list of (time 0..1, Hz)"""
        n=int(d*SR); t=np.arange(n)/SR; F=np.interp(t/d,[a for a,_ in f],[b for _,b in f]); j=np.interp(t,np.arange(0,d+.02,.011),rng.normal(1,rough,len(np.arange(0,d+.02,.011)))); F=F*np.clip(j,.6,1.5); ph=np.cumsum(F)/SR; p=ph%1; duty=.16+.22*(1-tight); pulse=np.where(p<duty,np.clip(np.sin(np.pi*p/duty),0,1),-.18*np.sin(np.pi*(p-duty)/(1-duty))); fl=np.interp(t,np.linspace(0,d,12),rng.uniform(*flut,12)); fp=np.cumsum(fl)/SR; am=.62+.38*np.sign(np.sin(2*np.pi*fp)+.25); am=np.convolve(am,np.ones(int(.004*SR))/int(.004*SR),'same'); x=pulse*am; nn=nz(d)*(pulse>0)*am; y=.40*bp(x,45,300)+1.15*bp(x,300,950)+1.10*bp(x,950,2700)
        for k,c in enumerate(q): c_=c*rng.uniform(.9,1.1); y=y+(.7,1.1,.8)[k]*bp(x,c_*.75,c_*1.3)
        y=norm(y)+wet*norm(bp(nn,900,6000))*.35; e=np.minimum(1,t/.008)*np.minimum(1,(d-t)/.03); return norm(np.tanh(y*2.6)*e)
    def pip(d=.13,f=310): return lips(d,[(0,f),(.6,f*1.25),(1,f*1.6)],(38,46),.10,.9,.05,(700,1300,2100))
    def small(d=.42): return lips(d,[(0,105),(.4,150),(.8,125),(1,170)],(26,34),.3,.6)
    def braap(d=2.0):
        """the big one: rips open, roars, wobbles, squeaks, sputters out"""
        a=lips(d,[(0,150),(.05,88),(.35,74),(.55,96),(.70,82),(.86,120),(1,95)],(17,24),.5,.35,.14,(210,480,950)); b=lips(d,[(0,220),(.08,132),(.4,111),(.6,150),(.8,118),(1,190)],(21,29),.35,.5,.12,(320,760,1500)); t=T(d); n=min(len(a),len(b),len(t)); t=t[:n]; sp=np.where(t>d*.74,.35+.65*(np.sin(2*np.pi*np.cumsum(np.interp(t,[d*.74,d],[15,7]))/SR)>-.1),1.); sp=np.convolve(sp,np.ones(240)/240,'same'); sub=np.sin(2*np.pi*np.cumsum(np.interp(t,[0,d],[62,38]))/SR)*np.exp(-t*1.2); return norm(np.tanh(1.5*(a[:n]+.8*b[:n])*sp)*(1.05-.30*t/d)+.45*sub)
    def flap(d,f=9.):
        """slow motion: every flap of the exit heard one by one"""
        n=int(d*SR); x=np.zeros(n); t0=.02
        while t0<d-.12:
            k=int(.10*SR); t=np.arange(k)/SR; h=np.sin(2*np.pi*(120-420*t)*t)*np.exp(-t*34)+.35*bp(rng.normal(size=k),300,2400)*np.exp(-t*46); i=int(t0*SR); m=min(k,n-i); x[i:i+m]+=h[:m]*rng.uniform(.75,1.05); t0+=1/f*rng.uniform(.9,1.12)
        return norm(x)
    def gurgle(d=.6):
        """tummy rumble"""
        n=int(d*SR); t=np.arange(n)/SR; x=np.zeros(n)
        for _ in range(int(14*d)+3):
            i=int(rng.uniform(0,max(d-.1,.01))*SR); k=int(rng.uniform(.05,.16)*SR); k=min(k,n-i); u=np.arange(k)/SR; f0=rng.uniform(70,240); x[i:i+k]+=np.sin(2*np.pi*(f0*u+rng.uniform(300,1200)*u*u))*np.sin(np.pi*np.arange(k)/k)**2*rng.uniform(.4,1)
        return norm(bp(x,50,1100)+.25*bp(nz(d),80,400)[:n]*np.sin(np.pi*t/d))
    def note(f,d,a=.004,k=5.,h=(1,.30,.10,.05),trem=0.,vib=0.):
        t=T(d); F=f*(1+vib*np.sin(2*np.pi*5.4*t)*np.minimum(1,t*4)); ph=2*np.pi*np.cumsum(F)/SR; x=sum(g*np.sin(ph*(i+1)) for i,g in enumerate(h)); return x*np.minimum(1,t/a)*np.exp(-t*k)*np.minimum(1,(d-t)/.02)*(1-trem*.5*(1+np.sin(2*np.pi*5.*t)))
    def muzak(d,t0=0.,bpm=126.):
        """own little lift tune: soft bossa with electric piano, bass, shaker and a cheesy flute. Runs on one clock so that every return to the elevator carries on where it was"""
        B=60/bpm; L=int((d+2)*SR); st=np.zeros((L,2)); mid=lambda m:440*2**((m-69)/12)
        CH=[(48,(64,67,71,74)),(45,(64,67,71,72)),(50,(65,69,72,76)),(43,(65,69,71,76)),(52,(67,71,74,79)),(45,(67,70,73,76)),(50,(65,69,72,77)),(43,(65,68,71,74))]
        MEL=[(0,79,1.5),(1.5,76,.5),(2,74,1),(3,76,1),(4,72,2.5),(7,74,.5),(7.5,76,.5),(8,77,1.5),(9.5,76,.5),(10,74,1),(11,72,1),(12,74,2.5),(15,76,1),(16,79,1),(17,83,1),(18,81,.5),(18.5,79,1.5),(20,76,1.5),(21.5,73,.5),(22,76,2),(24,77,1),(25,81,1),(26,79,.5),(26.5,77,1.5),(28,74,1.5),(29.5,71,.5),(30,74,2)]
        def put(x,t,g,p):
            i=int((t-t0)*SR)
            if i>=L or i+len(x)<=0: return
            a=max(0,-i); i=max(0,i); m=min(len(x)-a,L-i); s=x[a:a+m]*g; st[i:i+m,0]+=s*min(1,1-p); st[i:i+m,1]+=s*min(1,1+p)
        b0=int(t0/B)-6; b1=int((t0+d)/B)+2
        for b in range(max(0,b0),b1):
            c=CH[(b//4)%8]; k=b%4
            if k==0: put(note(mid(c[0]),B*1.6,.006,3.,(1,.4,.15)),b*B,.30,0)
            if k==1: put(note(mid(c[0]+7),B*.5,.006,5.,(1,.4,.15)),(b+.5)*B,.20,0)
            if k==2: put(note(mid(c[0]+7),B*1.6,.006,3.,(1,.4,.15)),b*B,.26,0)
            if k==3: put(note(mid(c[0]+12),B*.5,.006,5.,(1,.4,.15)),(b+.5)*B,.18,0)
            for o in ((0,1.5,3.) if b%8<4 else (.5,2,3.5)):
                if k==0:
                    for j,m in enumerate(c[1]): put(note(mid(m),B*1.1,.003,4.5,(1,.10,.22,.03),.25),(b+o)*B+.004*j,.085,(-.5,-.2,.2,.5)[j])
            for h in range(2): n=int(.05*SR); s=bp(rng.normal(size=n),6000,13000)*np.exp(-np.arange(n)/SR*(60 if (k*2+h)%3 else 38)); put(s/np.abs(s).max(),(b+h*.5)*B,.030 if (k*2+h)%3 else .055,.35)
            for (mb,m,l) in MEL:
                if b%32==int(mb): put(note(mid(m),l*B*.95,.03,.6,(1,.18,.08,.02),0,.006)+.10*bp(rng.normal(size=len(T(l*B*.95))),1500,5000)*.12,(b+mb-int(mb))*B,.115,-.1)
        x=st[:int(d*SR)]; return x/max(1e-9,np.abs(x).max())
    return dict(lips=lips,pip=pip,small=small,braap=braap,flap=flap,gurgle=gurgle,muzak=muzak,note=note)
