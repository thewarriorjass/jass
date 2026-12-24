"""Shot 3: the pollen slams into a wall of thick, glossy snot. Crown splash simulated with blobs."""
from w import *
N=48; HIT=9
r=np.random.default_rng(4); nb=34; A=r.uniform(0,6.28,nb); SP=r.uniform(2.2,5.2,nb); UP=r.uniform(3.2,8.5,nb); RR=r.uniform(.07,.22,nb); DL=r.uniform(0,.05,nb)
def height(X,Z,t):
    b=.24*fbm(np.stack([X*.55,Z*.55,np.full_like(X,t*.35)],-1),3)+.05*noise(np.stack([X*2,Z*2,np.full_like(X,t*.6)],-1)); d=np.hypot(X,Z)
    if t>0: q=np.exp(-t*2.6); b+=(-1.05*np.exp(-(d/.95)**2)*ss(0,.09,t)*(1-.55*ss(.5,1.6,t)) + .62*np.exp(-((d-(.95+2.8*t**.8))/.33)**2)*q*ss(0,.08,t) + .22*np.cos(d*5-t*17)*np.exp(-d*.45)*np.exp(-t*2.1)*ss(0,.15,t))
    return b
def gel(t):
    c=[];
    for a,s,u,rr,dl in zip(A,SP,UP,RR,DL):
        q=t-dl
        if q<=0: continue
        R=.85+s*q*np.exp(-q*.9); y=u*q-8.5*q*q; c.append((R*np.cos(a),y,R*np.sin(a),rr,a,q))
    def f(P):
        d=(P[...,1]-height(P[...,0],P[...,2],t))*.72
        for x,y,z,rr,a,q in c:
            if y<-.5: continue
            d=smin(d,np.linalg.norm(P-np.array([x,y,z]),axis=-1)-rr,.22)
            if q<.42: base=np.array([(.85+q*2)*np.cos(a),0.15,(.85+q*2)*np.sin(a)]); d=smin(d,sdf_capsule(P,base,(x,y,z),max(.17-.36*q,.012),max(rr*.42-.10*q,.012)),.20)
        return d
    return f
def build(s):
    world((.16,.012,.05),1.); s.view_settings.exposure=-.12; s.cycles.transmission_bounces=4
    m=D.materials.new('snot'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); nz=t.n('ShaderNodeTexNoise',_Scale=1.1,_Detail=3.,_Distortion=1.1); t.l(tc.outputs['Object'],nz.inputs['Vector']); t.l(t.ramp(nz.outputs[0],[(.32,(.10,.42,.012)),(.52,(.36,.72,.03)),(.72,(.80,.92,.16))]).outputs[0],I['Base Color']); I['Roughness'].default_value=.10; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.02; I['Subsurface Weight'].default_value=.35; I['Subsurface Radius'].default_value=(.7,1.,.12); I['Subsurface Scale'].default_value=.35; I['Transmission Weight'].default_value=0.; I['IOR'].default_value=1.38
    bm=tissue('wall',tint=(1,.6,.7),glow=.25,veins=.5); bp=Path([(0,-9,-3),(0,0,-3.4),(0,9,-3)]); tunnel(bp,lambda S,T:9.5+.6*np.sin(3*T+S*.6)+.4*np.cos(S*1.1),bm,ns=120,nt=160,uv=(5,.09),disp=lambda V,S,T:.6*fbm(V*.35,3))
    nb_=t.n('ShaderNodeTexNoise',_Scale=5.,_Detail=1.5); t.l(tc.outputs['Object'],nb_.inputs['Vector']); b=t.n('ShaderNodeBump',_Strength=.25,_Distance=.06); t.l(nb_.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); I['Emission Color'].default_value=(.25,.6,.02,1); I['Emission Strength'].default_value=.10; t.l(p.outputs[0],t.out.inputs[0])
    me=D.meshes.new('gel'); me.materials.append(m); link(D.objects.new('gel',me))
    # bubbles trapped in and on the slime
    q=np.random.default_rng(9); n=260; X,Z=q.uniform(-5,5,n),q.uniform(-7,7,n); BR=q.uniform(.03,.17,n)**1.0; bub=glassy('bub',(.92,1,.75),ior=1.15,body=.12,mixc=(.8,1,.4))
    po=inst(pollen(mat_pollen()),'pollen'); c=cam(20)
    light('AREA',(-4,5,6),900,(1,.93,.72),2.2,look=(0,0,0)); light('AREA',(5,3.5,-3),700,(.30,.85,1),2.,look=(0,0,0)); light('POINT',(0,-1.6,0),120,(.6,1,.05),.6); light('AREA',(2,6,3),380,(1,.45,.75),1.2,look=(0,0,0))
    for f in range(-1,N+2):
        t=(f-HIT)/FPS; amp=.34*math.exp(-max(t,0)*6) if t>0 else 0; sh=shk(t+3,amp,11); wob=.10*math.exp(-max(t,0)*3)*math.sin(t*26) if t>0 else 0
        cp=np.array([kf(t,(-.3,.6),(1.4,-1.1)),kf(t,(-.3,7.4),(0,4.7),(.12,4.1),(1.4,3.5)),kf(t,(-.3,-1.6),(0,-2.6),(1.4,-3.3))]); key(c,f,cp+sh,look=(0+sh[0]*.4,kf(t,(-.3,2.2),(0,.25),(1.4,.05)),.25),roll=kf(t,(-.3,-.25),(0,.05),(1.4,.22))+sh[2]*.3)
        y=6.9*(-t/.3)+.35 if t<0 else -.28+.63*math.exp(-t*30)+wob; k=max(0,-t/.3); key(po,f,(k*1.5,y,k*-2.6),eul=(t*(9 if t<0 else .35),t*(5 if t<0 else .2),1),scale=.92)
    def upd(f):
        t=(f-HIT)/FPS; V,F=polygonize(gel(t),(-5.2,-1.6,-6.2),(5.2,3.6,6.4),.075 if t>0 else .10); fast_mesh(me,V,F); points('bubbles',np.stack([X,height(X,Z,t)+BR*.25,Z],1),BR,bub)
        if t>0:
            rr=np.random.default_rng(7); k=150; a=rr.uniform(0,6.28,k); v=np.stack([np.cos(a)*rr.uniform(1,7,k),rr.uniform(3,13,k),np.sin(a)*rr.uniform(1,7,k)],1)*1.0; P=v*t*math.exp(-t*.6); P[:,1]-=6*t*t; points('spray',P+[0,.2,0],rr.uniform(.015,.075,k)*np.clip(t*20,0,1),m,vel=(v-np.array([0,12*t,0]))/FPS)
    return upd
if __name__=='__main__': run('s3',build)
