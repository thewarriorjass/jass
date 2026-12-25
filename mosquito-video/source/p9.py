"""Shot 9: inside the mosquito. A ruby cave, sunlight through the wall, silver air pipes, and cells pouring in from above."""
from cells import *
N=66; LANDT=.62
C0=np.array([0,3.,0]); RAD=np.array([5.4,10.,6.4])
def build(s):
    HZ=(.115,.006,.095); world(HZ,.8); s.view_settings.exposure=.10; r=np.random.default_rng(4)
    # membrane, seen from the inside, lit from behind
    m=D.materials.new('mem'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); n1=t.n('ShaderNodeTexNoise',_Scale=2.2,_Detail=6.,_Distortion=1.2); t.l(tc.outputs['Object'],n1.inputs['Vector']); vo=t.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE',_Scale=5.); ad=t.n('ShaderNodeMix',data_type='RGBA'); ad.inputs[0].default_value=.12; t.l(tc.outputs['Object'],ad.inputs[6]); t.l(n1.outputs[1],ad.inputs[7]); t.l(ad.outputs[2],vo.inputs['Vector']); c=t.ramp(n1.outputs[0],[(.32,(.075,.001,.030)),(.52,(.30,.004,.040)),(.70,(.66,.040,.07))]).outputs[0]; t.l(c,I['Base Color']); I['Roughness'].default_value=.26; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.06; at=t.n('ShaderNodeAttribute',attribute_name='sun'); ce=t.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); ce.inputs[0].default_value=1; t.l(t.ramp(n1.outputs[0],[(.30,(.50,.015,.03)),(.55,(1.,.17,.03)),(.75,(1.,.55,.14))]).outputs[0],ce.inputs[6]); t.l(t.ramp(vo.outputs[0],[(0,(.25,)*3),(.10,(1,)*3)]).outputs[0],ce.inputs[7]); t.l(ce.outputs[2],I['Emission Color']); t.l(at.outputs['Fac'],I['Emission Strength']); h=t.math('ADD',t.math('MULTIPLY',n1.outputs[0],1.),t.math('MULTIPLY',t.ramp(vo.outputs[0],[(0,(0,)*3),(.16,(1,)*3)]).outputs[0],.35)); b=t.n('ShaderNodeBump',_Strength=.8,_Distance=.12); t.l(h,b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(b.outputs[0],I['Coat Normal']); t.l(p.outputs[0],t.out.inputs[0]); haze(m,(.20,.012,.16),7,24,.62)
    me=ico('cave',m,7); V0=np.array([v.co for v in me.vertices]); V0=nrm(V0); SUN=nrm(np.array([.55,.35,.75])); fattr(me,(.015+1.35*np.clip(V0@SUN,0,1)**3.4+.05*np.clip(V0[:,1],0,1)),'sun'); inst(me,'cave'); base=1+.05*fbm(V0*2.,4)
    def cave(t): y=V0[:,1]*RAD[1]; rib=np.abs(np.sin(y*.62+.7))**.5; puls=1+.035*math.sin(t*7.5); q=(base*(1-.13*np.exp(-(rib/.35)**2)))[:,None]; q=np.where(V0[:,1:2]<-.55,1.,q); me.vertices.foreach_set('co',(C0+V0*RAD*q*puls).astype(np.float32).ravel()); me.update()
    cave(0.)
    # air pipes: silver branches that hug the wall (real mosquitoes have them on the gut)
    C=[];R=[]
    def grow(d0,dirn,L,w,k):
        n=16; pts=[]; d=nrm(d0); g=nrm(dirn-(dirn@d)*d)
        for i in range(n): rb=abs(math.sin(d[1]*RAD[1]*.62+.7))**.5; pts.append(C0+d*RAD*.935*(1+.05*fbm(d[None]*2.,4)[0])*(1-.13*math.exp(-(rb/.35)**2))); g=nrm(g+r.normal(0,.16,3)); d=nrm(d+g*L/n); g=nrm(g-(g@d)*d)
        uu=np.linspace(0,1,n); u4=np.linspace(0,1,48); pts=np.array(pts); pts=np.stack([np.interp(u4,uu,pts[:,q_]) for q_ in range(3)],1); kk=np.array([.06,.24,.40,.24,.06]); sm=np.stack([np.convolve(np.pad(pts[:,q_],2,mode='edge'),kk,'valid') for q_ in range(3)],1); sm[0]=pts[0]; sm[-1]=pts[-1]
        if k==0: sm=C0+(sm-C0)*(1+.20*np.exp(-(np.arange(48)/9.)**2))[:,None]      # the thick end comes out of the wall
        C.append(sm); R.append(w*np.linspace(1,.55,48))
        if k<4:
            for sg in (-1,1): a=sg*r.uniform(.35,.75); x=np.cross(d,g); grow(d,g*math.cos(a)+x*math.sin(a),L*r.uniform(.6,.85),w*.56,k+1)
    for d0,g in (((-.75,.1,-.15),(.1,.5,1.)),((.80,.35,-.25),(-.1,.5,1.)),((-.4,.85,-.2),(.4,0,1.)),((.25,.9,-.35),(-.2,0,1.)),((-.85,-.2,.1),(.1,.8,.6)),((.75,-.1,.35),(0,1.,.5))): grow(np.array(d0),np.array(g,float),.62,.20,0)
    tm=haze(princ('trac',(.50,.82,.92),.16,coat=1,metallic=.45,bump=.8,bscale=26,emis=(.25,.85,1.),es=.16),(.20,.012,.16),10,26,.40); strands('trac',np.array(C),np.array(R),tm,nseg=10)
    # the lake
    nx=190; gx=np.linspace(-1,1,nx); X,Y=np.meshgrid(gx*5.6,gx*10.5+3,indexing='ij'); i=np.arange(nx-1)[:,None]; j=np.arange(nx-1)[None]; a=i*nx+j; F=np.stack([a,a+nx,a+nx+1,a+1],-1).reshape(-1,4); F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); lk_=D.meshes.new('lake'); fast_mesh(lk_,np.stack([X,Y,0*X],-1).reshape(-1,3),F); lm=princ('lakem',(.40,.002,.006),.06,coat=1,col2=(.72,.012,.012),nscale=.8,emis=(1,.02,.02),es=.05,bump=.25,bscale=3); lk_.materials.append(lm); link(D.objects.new('lake',lk_)); ZL=-3.1; FP=np.array([.35,4.6])
    def wave(x,y,t): d=np.hypot(x-FP[0],y-FP[1]); w=ZL+.10*np.sin(x*1.3+t*4)+.09*np.sin(y*1.1-t*5+x*.6)+.26*np.exp(-d*.32)*np.sin(d*3.1-t*15)+.45*np.exp(-(d/.9)**2)*(1+.4*np.sin(t*21)); q=max(t-LANDT,0); e=np.hypot(x-HL[0],y-HL[1]); return w+(t>LANDT)*(.55*np.exp(-e*.8-q*2.2)*np.sin(e*4.5-q*17)-.5*np.exp(-(e/.8)**2-q*7))
    HL=np.array([-.25,1.0]); n=150; cr=Crowd(n,seed=6,size=(.34,.42)); s0=r.uniform(0,1.5,n); fx=r.normal(0,.50,(n,2)); fl=r.random(n)<.52; fpos=np.stack([r.uniform(-4.2,4.2,n),r.uniform(-1.5,9.5,n)],1); top=np.array([.1,5.2,5.4])
    k=520; d0=r.uniform(0,1.1,k); ds=r.normal(0,.42,(k,2)); dr=np.exp(r.normal(-3.3,.5,k)).clip(.012,.12); dm=princ('drp',(.60,.004,.006),.06,coat=1,emis=(1,.06,.03),es=.12); k2=260; d2=nrm(r.normal(0,1,(k2,3))+[0,0,1.5])*r.uniform(1.5,6.5,(k2,1)); r2=np.exp(r.normal(-3.2,.5,k2)).clip(.012,.12)
    gu=princ('gush',(.46,.002,.006),.05,coat=1,col2=(.70,.012,.012),nscale=1.5,emis=(1,.03,.02),es=.06,bump=.3,bscale=4)
    he=You(light_=9); c=cam(15,2.6); light('POINT',(2.6,5.8,3.4),560,(1,.60,.24),1.4); light('POINT',(-3.9,2.2,.6),420,(.05,.75,1.),1.); light('POINT',(-1.2,.9,.4),46,(1,.72,.62),.4,parent=c); light('POINT',(0,9.5,1.),260,(.55,.15,1.),1.5)
    def hero(t):
        if t<LANDT: u=t/LANDT; return np.array([lerp(.25,HL[0],u),lerp(2.6,HL[1],u**.8),4.3+1.2*t-(4.3+1.2*LANDT-ZL)*(t/LANDT)**2])
        q=t-LANDT; return np.array([HL[0]+.12*math.sin(q*3),HL[1]-.25*q,ZL+.26-1.0*math.exp(-q*5)*math.cos(q*11)+.10*math.sin(t*4)])
    for f in range(-1,N+2):
        t=f/FPS; hp=hero(t); he.put(f,hp,.62,eul=((1.2+t*5.5) if t<LANDT else 1.2+LANDT*5.5+(.95-(1.2+LANDT*5.5)%6.283+6.283)*float(ss(LANDT,LANDT+.4,t))+.15*math.sin(t*5),.35*math.sin(t*4),t*1.2),cam=(0,-3.2,0)); P=np.zeros((n,3)); u=((s0+t*1.05)%1.5)/1.0; fa=np.clip(u,0,1); P[:]=top[None]*(1-fa)[:,None]+np.array([*FP,ZL])[None]*fa[:,None]; P[:,2]=top[2]-(top[2]-ZL+.4)*fa**1.7; P[:,:2]+=fx*(.35+1.1*fa)[:,None]; P[fl,0]=fpos[fl,0]+.15*np.sin(t*2+s0[fl]*9); P[fl,1]=fpos[fl,1]; P[fl,2]=wave(P[fl,0],P[fl,1],t)+.06; Q=None; cr.put(f,t,P,1.)
        g=float(ss(0,LANDT,t)); hit=math.exp(-max(t-LANDT,0)*6)*(t>=LANDT); cp=np.array([lerp(.9,-.55,float(ss(0,2.2,t))),lerp(-4.2,-3.9,g)+.2*t,lerp(2.6,-1.55,g)+.25*max(t-LANDT,0)]); lk=np.array([.1,lerp(3.0,3.6,g),lerp(2.6,-.55,g)+.30*max(t-LANDT,0)]); sh=shk(t,.03+.20*hit,12); key(c,f,cp+sh,lk+sh*.4,roll=lerp(-.25,.06,g),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,max(1.5,float(np.linalg.norm(cp-hp))))
    def upd(f):
        t=f/FPS; cave(t); lk_.vertices.foreach_set('co',np.stack([X,Y,wave(X,Y,t)],-1).astype(np.float32).ravel()); lk_.update(); q=max(t-LANDT,0); w=np.linspace(0,1,60); GC=[]; GR=[]
        for j in range(9): a=j*.698+w*3.2-t*5; rr=(.06+.10*(j%3))*(1+.8*w)+.05*np.sin(w*9-t*19+j*2); GC.append(np.stack([top[0]*(1-w)+FP[0]*w+rr*np.cos(a),top[1]*(1-w)+FP[1]*w+rr*np.sin(a),top[2]-(top[2]-ZL+.3)*w**1.35],1)); GR.append(.13*(1+.45*np.sin(w*(17+j)-t*23+j*1.7))*(1.15-.35*w))
        strands('gush',np.array(GC),np.array(GR),gu,nseg=12)
        he.shape(t,.08+.12*math.exp(-q*4)*(t>=LANDT),cup=-.3*(t<LANDT)+.2*math.sin(t*6)); u=((d0+t*1.0)%1.1)/1.1; P=np.stack([top[0]*(1-u)+FP[0]*u+ds[:,0]*(.3+1.3*u),top[1]*(1-u)+FP[1]*u+ds[:,1]*(.3+1.3*u),top[2]-(top[2]-ZL)*u**1.7],1); points('drp',P,dr,dm,vel=np.stack([0*u,0*u,-(top[2]-ZL)*1.7*u**.7/1.1/FPS],1)); on=t>LANDT; P=np.array([*HL,ZL])+d2*q+np.array([0,0,-5.5])*q*q; points('spl',P if on else P*0-[0,0,9],r2,dm,vel=(d2+np.array([0,0,-11.])*q)/FPS*on)
    return upd
if __name__=='__main__': run('p9',build)
