"""The elevator, all sections on one timeline (offsets in SEC). Four suspects, one fart.
lift: doors open, four quick looks | full: squeezed in, clench | breath: it comes out of the mouth | hold: close-ups, shaking | pip: dead still, one tiny toot
boom | after: hair up, glasses crooked, the sign falls | who: every head turns to Grandma | fact: everybody does it"""
from lift import *
E_=lambda k,d: float(os.environ.get(k,d)); L_=lambda k,d: [float(x) for x in os.environ.get(k,d).split(',')]
SEC=dict(lift=0,full=200,breath=310,hold=400,pip=530,boom=660,after=760,who=880,fact=1020); N=1200; NM=list(SEC); OF=np.array([SEC[n] for n in NM])
OPN=E_('OPN','.35'); PU=L_('PUSH','1.5,1.95,2.4,2.85,3.4'); CLN=E_('CLN','1.9'); PUF=E_('PUF','.7'); HC=L_('HCUT','.85,1.7,2.55'); PIP=E_('PIP','.55'); BL=E_('BLAST','.20'); FALL=E_('FALL','1.1'); LOOK=E_('LOOK','.9'); OOPS=E_('OOPS','2.3'); TT=L_('TOOTS','.4,.8,1.2,1.6,3.2'); SHUT_=E_('DSHUT','3.7')
P0={n:(np.array(SPOT[n][0],float),SPOT[n][1]) for n in ORDER}
def fpos(n): l,sc=P0[n]; return l+sc*np.array([0,-.6,1.1])
def sec(f): k=max(0,int(np.searchsorted(OF,f,'right'))-1); return NM[k],(f-OF[k])/FPS
G_AT=dict(teen=(.12,0,1.12),boss=(.50,0,.62),curl=(.62,0,-.12),gran=(0,0,0))           # everybody looks at Grandma
def pose(n,m,t):
    l,sc=P0[n]; l=l.copy(); i=ORDER.index(n); br=.10*math.sin(t*2.1+i*1.7); d=dict(loc=l+np.array([0,0,br]),scale=sc,head=[.03*math.sin(t*1.3+i),.02*math.sin(t*1.1+i*2),.05*math.sin(t*.9+i*2.2)]); side=-1 if l[0]<0 else 1; H=d['head']; pop=lambda a,w=9,k=26: math.exp(-max(a,0)*w)*math.cos(max(a,0)*k)*(a>=0)
    if m=='lift':
        a=t-PU[i]; on=float(ss(-.05,.12,a)*ss(.62,.40,a)); q=max(a,0)
        if n=='teen': H[2]+=.16*math.sin(q*24)*math.exp(-q*3.4)*(a>0); d['frown']=.6*on
        if n=='boss': H[1]+=.16*on; H[0]-=.10*on; d['frown']=.5
        if n=='curl': H[0]-=.16*on; H[2]-=.20*on
        if n=='gran': d['smile']=.25+.75*float(ss(0,.18,a)); H[1]-=.14*on; H[0]+=.05*on
        H[2]-=.10*side*(1-float(ss(0,.5,t-OPN)))
    elif m=='full':
        s_=float(ss(0,CLN,t)); q=t-CLN; c=float(ss(-.02,.07,q)); l2=l+np.array([-side*1.0*s_,0,br+1.9*c*(1+.35*pop(q,8,24))*(n!='gran')+.7*c*(n=='gran')]); j=.10*c*np.array([math.sin(t*61+i),0,math.cos(t*53+i*2)]); d['loc']=l2+j*(n!='gran'); d['puff']=.95*c*(n!='gran'); d['flush']=(.10*s_+.55*c)*(n!='gran'); H[0]-=.14*c*(1 if n!='gran' else 0); H[2]+=-side*.10*s_+.03*c*math.sin(t*57+i); d['sweat']=q>0 and n!='gran'; d['smile']=.5*(n=='gran')
    elif m=='breath':
        q=t-PUF; hold=float(ss(-.05,.10,-q)) if q<0 else math.exp(-q*3.); d['puff']=(1.05+.05*math.sin(t*50))*hold*(n=='boss')+.9*(n in('teen','curl')); d['flush']=.65*(n!='gran'); d['sweat']=n!='gran'; H[0]+=(-.10+.02*math.sin(t*43))*(q<0) if n=='boss' else 0; H[0]+=.09*(1-math.exp(-max(q,0)*4))*(n=='boss'); H[2]+=.04*math.sin(t*47)*(q<0)*(n=='boss')
    elif m=='hold':
        g=min(1,t/HC[-1]); a=(.05+.12*g)*(n!='gran'); d['loc']=l+np.array([a*math.sin(t*71+i*2),0,1.9+a*math.cos(t*59+i)]) if n!='gran' else l+np.array([0,0,br]); d['puff']=(1.+.12*math.sin(t*9+i))*(n!='gran'); d['flush']=(.55+.45*g)*(n!='gran'); d['sweat']=n!='gran'; H[0]-=.12*(n!='gran'); H[2]+=.07*math.sin(t*37+i)*(n!='gran')*(.4+g); H[1]+=.05*math.sin(t*41+i)*(n!='gran'); d['smile']=.35*(n=='gran'); d['frown']=.7*(n!='gran')
        if n=='gran': H[2]+=-.10+.12*math.sin(t*1.5)
    elif m=='pip':
        q=t-PIP; still=1-float(ss(PIP+.5,PIP+.8,t)); d['loc']=l+np.array([0,0,1.9*(n!='gran')-.10*pop(q,9,30)*(n=='gran')]); d['head']=H=[-.10*(n!='gran'),0,0]; d['puff']=(n!='gran')*(1.-.55*float(ss(.02,.3,q))); d['flush']=(n!='gran')*(.85-.45*float(ss(0,.6,q))); d['sweat']=n!='gran'
        T1=dict(boss=.75,curl=1.05,teen=1.4,gran=9)[n]; u=float(ss(T1,T1+.35,q)); H[2]+=u*dict(boss=.75,curl=-.75,teen=.55,gran=0)[n]; H[0]+=u*.10; d['smile']=.55*(n=='gran')
    elif m=='boom':
        q=t-BL; e=math.exp(-max(q,0)*1.1) if q>0 else 0; dr=dict(teen=(-.10,.42,-.55),boss=(-.42,.30,-.30),curl=(-.45,-.30,.35),gran=(-.20,0,0))[n]; k=1-math.exp(-max(q,0)*16); d['loc']=l+np.array([(-1.6 if l[0]<0 else 1.5)*k*(n!='gran')+.28*e*math.sin(t*67+i),1.5*k*(n!='gran'),(1.9*(q<0)+1.2*k)*(n!='gran')+(3.2*math.sin(min(max(q,0)*2.2,3.14))*(n=='gran'))+.24*e*math.cos(t*73+i)]); d['head']=[dr[0]*k+.07*e*math.sin(t*63+i),dr[1]*k+.06*e*math.cos(t*57),dr[2]*k+.10*e*math.sin(t*49+i)]; d['state']='open' if q>0 else 'shut'; d['blown']=q>.03 and n!='gran'; d['puff']=1.*(q<=0)*(n!='gran'); d['flush']=.7*(q<=0)*(n!='gran'); d['green']=.55*float(ss(.1,1.2,q)); w=min(max(q-.03,0)*3,1); d['gl']=(0,(-.38,.34,-.30,.12)[i]*w,0); d['glo']=(0,-.45*w,(.5,-.6,.7,.15)[i]*w)
    elif m in('after','who','fact'):
        gw=dict(after=.62,who=.48,fact=.25)[m]*(n!='gran'); d['blown']=n!='gran'; d['green']=gw; d['gl']=(0,(-.38,.34,-.30,.12)[i],0); d['glo']=(0,-.45,(.5,-.6,.7,.15)[i]); d['frown']=.9*(n!='gran')
        if m=='after': d['head']=[.02,(.10,-.12,.10,0)[i],0]; c_=t-.55-.35*i; 
        if m=='after' and n!='gran': H=d['head']; cq=max(0,t-(1.9+.22*i)); H[0]+=.13*math.exp(-cq*7)*math.sin(cq*30)*(cq>0)
        if m=='who':
            T1=LOOK+dict(teen=.52,boss=.0,curl=.26,gran=9)[n]; u=float(ss(T1,T1+.20,t)); o=pop(t-T1-.20,8,22)*.10; g=G_AT[n]; d['head']=[a_*(1-u)+b_*(u+o) for a_,b_ in zip(H,g)]
            if n=='gran': q=t-OOPS; H[2]+=-.55*float(ss(LOOK+.75,LOOK+1.0,t))*(1-float(ss(-.25,-.05,q))); H[0]+=.10*math.exp(-max(q,0)*4)*(q>0); H[1]+=.16*float(ss(-.08,.10,q)); d['smile']=.2+1.0*float(ss(-.10,.08,q)); d['loc']=l+np.array([0,0,br+.9*pop(q,6,18)*(q>0)]); d['head']=H
        if m=='fact':
            d['frown']=0.; d['smile']=.55 if n!='gran' else .9; w=float(ss(0,.4,t)); d['head']=[H[0],H[1]+(.10,-.12,.10,0)[i]*(1-w),H[2]]
            for j,tt in enumerate(TT):
                if (n==('teen','curl','boss','gran','gran')[j%5]): q=t-tt; big=1+1.3*(j==4); d['loc']=d['loc']+np.array([0,0,1.7*big*math.sin(min(max(q,0)*(9 if j<4 else 5.5),math.pi))]); d['head'][2]+=(.22 if l[0]<0 else -.22)*math.exp(-max(q,0)*5)*(q>0)
    return d
def camera(m,t):
    """position, look, roll, lens, focus distance, shake"""
    W=np.array([0,-64,3.]); LK=np.array([0,0,-.6])
    if m=='lift':
        K=[(0,W+[0,-3,0],LK,37,0.)]; a0=PU[0]-.16; K.append((max(a0,.3),W+[0,8,0],LK+[0,0,.4],37,.02))
        for i,n in enumerate(ORDER): F=fpos(n); s_=-1 if F[0]<0 else 1; c0=F+np.array([-s_*5.5,-29,1.5]); r_=(-.10,.10)[i%2]; K+=[(PU[i]-.02,c0,F,40,r_),(PU[i+1]-.16,c0+(F-c0)*.10,F,43,r_*.6)]
        K+=[(PU[4]+.06,W+[0,4,0],LK,37,0.),(6.7,W+[0,14,0],LK,38,.0)]; T=[k[0] for k in K]; g=lambda j: np.array([np.interp(t,T,[k[j][x] for k in K]) for x in range(3)]); cp,lk=g(1),g(2); le=np.interp(t,T,[k[3] for k in K]); rl=np.interp(t,T,[k[4] for k in K]); return cp,lk,rl,le,float(np.linalg.norm(cp-lk))-3,.05+.5*math.exp(-max(t-OPN-.5,0)*8)*(t>OPN+.5)
    if m=='full': q=t-CLN; u=float(ss(0,CLN,t)); c=float(ss(-.03,.06,q)); return W+np.array([1.5*math.sin(t*.8),14*u+9*c,2-1.*u]),LK+[0,0,1.6*c],.05-.10*u,37,50-14*u-9*c,.05+1.2*math.exp(-max(q,0)*6)*(q>0)+.12*c
    if m=='breath': F=P0['boss'][0]+P0['boss'][1]*np.array([0,-.4,-1.35]); a=.62-.20*t; d_=kf(t,(0,15.5),(PUF,13.),(3.,10.5)); return F+np.array([math.sin(a)*d_,-math.cos(a)*d_,.8-.5*t]),F+np.array([.35,0,.10]),.06+.03*t,38,d_-.4,.03
    if m=='hold':
        c=np.searchsorted(HC,t); T0=([0]+HC)[c]; u=t-T0
        if c<3: n=('teen','curl','boss')[c]; F=P0[n][0]+np.array([0,-.6,1.9+P0[n][1]*.7]); s_=(1,-1,1)[c]; d_=(27,24,21)[c]-u*4.; return F+np.array([s_*4.5,-d_,(-2,2,-1.)[c]]),F,(.12,-.14,.10)[c]*(1+.6*u),(38,38,38)[c],d_-1,.10+.10*c
        return W+np.array([0,22+5*u,-1.5]),LK+[0,0,.6],.03*math.sin(t*3),37,40-5*u,.22+.10*u
    if m=='pip': return W+np.array([0,20.+1.2*t,-1.5]),LK+[0,0,.6],0.,37,42-1.2*t,0.
    if m=='boom': q=t-BL; return W+np.array([0,24-16*(1-math.exp(-max(q,0)*7))*(q>0),-2.]),LK+[0,0,.6],.16*math.exp(-max(q,0)*1.5)*math.sin(t*21)*(q>0),37-7*math.exp(-max(q,0)*2.2)*(q>0),45,(.05+1.7*math.exp(-max(q,0)*1.6))*(q>0)+.10
    if m=='after': return W+np.array([0,11+2.2*t,-.5]),LK+[0,0,.8],0.,37,52-2.2*t,0.
    if m=='who':
        F=fpos('gran'); u=float(ss(OOPS-.42,OOPS-.12,t)); a=W+np.array([0,14+1.*t,0]); b=F+np.array([-4.,-27+1.5*max(t-OOPS,0),1.5]); return a*(1-u)+b*u,(LK+[0,0,.5])*(1-u)+F*u,-.07*u,lerp(37,41,u),lerp(50,25,u),.03+.35*math.exp(-abs(t-OOPS)*7)*(t>OOPS)
    u=float(ss(TT[4]-.30,TT[4]-.05,t)); F=fpos('gran'); a=W+np.array([0,10+1.*t,0]); b=np.array([3.4,-46,-6.]); w=float(ss(TT[4]+.55,TT[4]+.8,t)); u=u*(1-w); return a*(1-u)+b*u-np.array([0,8*w,0]),(LK)*(1-u)+(F*.7+LK*.3)*u,.05*u,37,lerp(50,40,u),.03+.5*math.exp(-max(t-TT[4],0)*7)*(t>TT[4])
def build(s):
    L=Lift(); C=crew(res=E_('FRES','.07')); s.cycles.max_bounces=5; c=cam(37,2.8); B=glow('POINT',(3,6,-20),0,(.35,1.,.12),4.); B2=glow('POINT',(0,-8,-24),0,(.45,1.,.15),4.); L.sign.rotation_mode='XYZ'; me=L.sign.data; V=np.array([v.co for v in me.vertices]); piv=V[3].copy(); me.vertices.foreach_set('co',(V-piv).astype(np.float32).ravel()); me.update()
    for f in range(-1,N+2):
        m,t=sec(max(f,0)); cp,lk,rl,le,fo,sh=camera(m,t); a=shk(t,sh,12,3); key(c,f,cp+a,lk+a*.35,roll=rl,up=(0,0,1)); keyv(c.data,'lens',f,float(le)); keyv(c.data.dof,'focus_distance',f,float(max(fo,3))); keyv(c.data.dof,'aperture_fstop',f,{'lift':1.6,'hold':1.2,'breath':1.0,'who':1.6}.get(m,2.2))
        o=1.
        if m=='lift': o=float(ss(OPN,OPN+.55,t))+.04*math.exp(-max(t-OPN-.55,0)*8)*math.sin(max(t-OPN-.55,0)*30)*(t>OPN+.55)
        if m=='fact': o=1-float(ss(SHUT_,SHUT_+.55,t))
        L.doors(f,min(o,1.03)); [setattr(x,'hide_render',(j==1)!=(m!='lift')) or x.keyframe_insert('hide_render',frame=f) for j,x in enumerate(L.led)]
        q=max(t-BL,0) if m=='boom' and t>BL else 0; g=(1-math.exp(-q*18))*math.exp(-q*.9) if q else 0; keyv(B.data,'energy',f,42000*g); keyv(B2.data,'energy',f,16000*g+(700 if m=='after' else 0))
        r=0.; dz=0.
        if m=='boom' and q: r=.25*math.sin(q*30)*math.exp(-q*2)
        if m=='after': u=t-FALL; r=.30*math.sin(t*5)*math.exp(-t*2.) if u<0 else 0; r=r if u<-.35 else -1.15*(1-math.exp(-(u+.35)*9)*math.cos((u+.35)*13)); dz=0 if u<.25 else -17*(u-.25)**2*2.4
        if m in('who','fact'): dz=-60.
        key(L.sign,f,tuple(piv+np.array([0,-.4*(m=='after'),dz])),eul=(0,r,0))
        for n,p in C.items(): p.put(f,**{k_:(v if not isinstance(v,(list,np.ndarray)) else tuple(float(x) for x in v)) for k_,v in pose(n,m,t).items()})
    return lambda f: None
if __name__=='__main__': run('g2',build)
