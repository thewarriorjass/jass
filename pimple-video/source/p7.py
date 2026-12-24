"""Shot 7: the wall cracks and white blood cells smash through it, straight at the lens."""
from w2 import *
N=60; HIT=20
r=np.random.default_rng(3); NC=19
def build(s):
    world((.006,.03,.09),1.); s.view_settings.exposure=.12; pw=mat_wall(); rr=np.random.default_rng(9)
    # chunks: voronoi columns of the wall, thrown outwards by the hit
    G=np.concatenate([rr.normal(0,1.5,(46,2)),rr.uniform(-9,9,(190,2))*[.75,1.15]]); keep=[]; 
    for i,p in enumerate(G):
        if all(np.hypot(*(p-G[j]))>.62 for j in keep): keep.append(i)
    G=G[keep]; tr=cKDTree(G); n=70; ch=[]
    for k,p in enumerate(G):
        dn=tr.query(p,k=min(9,len(G)))[1][1:]; w=1.9; u=np.linspace(-w,w,n); X,Z=np.meshgrid(u+p[0],u+p[1],indexing='ij'); J=.10*np.stack([noise(np.stack([X*2,Z*2,0*X],-1),1),noise(np.stack([X*2,Z*2,0*X],-1),2)],-1); q=np.stack([X,Z],-1)+J; d0=np.hypot(q[...,0]-p[0],q[...,1]-p[1]); ed=np.min([np.hypot(q[...,0]-G[j][0],q[...,1]-G[j][1])-d0 for j in dn],0)*.5
        Y=np.linspace(-.9,.9,30); top=-.30-.22*ss(0,.25,ed)+.10*fbm(np.stack([X*1.3,Z*1.3,0*X],-1),3); f=np.maximum(-ed[:,None,:]+.012,np.maximum(top[:,None,:]-Y[None,:,None],Y[None,:,None]-.42+.10*noise(np.stack([X*2,Z*2,0*X+5],-1))[:,None,:])).astype(np.float32)
        if f.min()>0: continue
        from skimage.measure import marching_cubes
        V,F,_,_=marching_cubes(f,0.,spacing=(u[1]-u[0],Y[1]-Y[0],u[1]-u[0])); V=V+np.array([p[0]-w,Y[0],p[1]-w]); ce=np.array([p[0],0,p[1]]); me=D.meshes.new(f'ch{k}'); fast_mesh(me,V-ce,F[:,::-1]); me.materials.append(pw); ch.append((inst(me,'ch'),ce,rr.normal(0,1,3),rr.uniform(.7,1.3)))
    # white blood cells: ruffled, soft, faintly see-through, lobed nucleus glowing inside
    cm=D.materials.new('wbc'); t=NT(cm); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; lw=t.n('ShaderNodeLayerWeight',_Blend=.35); t.l(t.ramp(lw.outputs['Facing'],[(0,(.80,.88,1.)),(.6,(.92,.96,1)),(1,(1,1,1))]).outputs[0],I['Base Color']); I['Roughness'].default_value=.28; I['Transmission Weight'].default_value=.14; I['IOR'].default_value=1.12; I['Subsurface Weight'].default_value=.6; I['Subsurface Radius'].default_value=(.4,.7,1.); I['Subsurface Scale'].default_value=.3; I['Coat Weight'].default_value=.8; I['Coat Roughness'].default_value=.08; I['Emission Color'].default_value=(.50,.78,1,1); t.l(t.math('ADD',.16,t.math('MULTIPLY',t.math('POWER',lw.outputs['Facing'],2.),.75)),I['Emission Strength']); tc=t.n('ShaderNodeTexCoord'); nz=t.n('ShaderNodeTexNoise',_Scale=9.,_Detail=3.); t.l(tc.outputs['Object'],nz.inputs['Vector']); b=t.n('ShaderNodeBump',_Strength=.45,_Distance=.05); t.l(nz.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(p.outputs[0],t.out.inputs[0])
    nm=princ('nuc',(.16,.05,.75),.35,coat=.6,emis=(.25,.10,1),es=.7); nu=ico('nuc',nm,3); me=[]
    for k in range(4):
        im=ico(f'w{k}',cm,6); V=np.array([v.co for v in im.vertices]); V/=np.linalg.norm(V,axis=1,keepdims=True); q=1+.13*fbm(V*1.4,2,seed=k)+.17*np.maximum(0,1-np.abs(noise(V*3.6,k+3))/.10)*ss(-.3,.2,noise(V*2,k+7))+.035*noise(V*11,k); im.vertices.foreach_set('co',(V*q[:,None]).astype(np.float32).ravel()); im.update(); me.append(im)
    ce=[]
    for i in range(NC):
        o=inst(me[i%4],'wbc'); a=r.uniform(0,6.28); q=0 if i==0 else .25 if i<4 else r.uniform(.4,1.6); d=np.array([math.cos(a)*q,0,math.sin(a)*q]); sp=9.5 if i==0 else r.uniform(4.5,10); dl={0:0,1:.55,2:.85,3:1.1}.get(i,r.uniform(.02,.95)); dr=np.array([d[0]*1.05+(.35 if i==0 else 0),-1.,d[2]*1.25+(-.5 if i==0 else 0)]); sc=1.25 if i==0 else r.uniform(.75,1.2); ce.append((o,d,dr,sp,dl,sc,r.uniform(-2,2,3)))
        for j in range(4): z=inst(nu,'n',o); z.location=(.30*math.cos(j*1.5+i),.30*math.sin(j*1.5+i),.16*math.sin(j*2.2)); z.scale=(.25,.22,.22)
    he=Hero(); c=cam(17); light('POINT',(.8,.8,.4),120,(1,.58,.42),.3,parent=c); BL=light('AREA',(0,5.,0),0,(.35,.75,1),4.,look=(0,-2,0)); light('AREA',(-5,-6,4),620,(1,.42,.36),2.,look=(0,0,0)); IN=light('POINT',(0,-.9,0),0,(.30,.75,1),.5); sky=inst(ico('sky',emit('sky',(.020,.050,.30),1.),5)); sky.location=(0,16,0); sky.scale=(16,2,22); hl=glow('POINT',(0,0,0),18,(1,.5,.1),.2)
    k=520; cv=np.stack([r.normal(0,3.4,k),-r.uniform(1,17,k),r.normal(0,3.8,k)],1); cr=np.exp(r.normal(-3.2,.6,k)).clip(.01,.11)
    for f in range(-1,N+2):
        t=(f-HIT)/FPS; h=max(t,0); sh=shk(t+2,.04+.10*float(ss(-.4,0,t))*(t<0)+.34*math.exp(-h*4.5)*(t>=0),13); key(c,f,np.array([kf(t,(-.67,.9),(0,.3),(1.7,-.9)),kf(t,(-.67,-6.9),(0,-5.2),(.12,-6.9),(1.7,-6.2)),kf(t,(-.5,.8),(1.7,-.7))])+sh,np.array([0,0,0])+sh*.5,roll=kf(t,(-.5,.25),(0,0),(1.7,-.30))+sh[2]*.2,up=(0,0,1))
        for o,p0,w,q in ch:
            R=math.hypot(p0[0],p0[2]); k_=max(0,1-R/2.9); th=h; pre=-.55*float(ss(-.42,0,t))*math.exp(-(R/1.9)**2)+.03*math.sin(t*60+R)*(t<0)*float(ss(-.4,-.1,t))*k_; L=(1-math.exp(-th*1.6))/1.6; v=np.array([p0[0]*4.2,-17*q*k_**.7,p0[2]*4.2]) if k_>0 else np.zeros(3); wo=.10*math.exp(-th*5)*math.sin(th*40-R*1.6)*(t>0)*math.exp(-R*.12); key(o,f,p0+np.array([0,pre*(1 if t<0 else math.exp(-th*2)),0])+v*L+np.array([0,wo,0]),eul=w*L*4.2*(k_>0))
        for o,d,dr,sp,dl,sc,w in ce: q=t-dl; q_=max(q,0); L=(1-math.exp(-q_*1.1))/1.1; ps=d*.9+np.array([0,2.6 if q<0 else 0,0])+dr*sp*L+np.array([0,2.6*math.exp(-q_*14) if q>=0 else 0,0]); st_=1+.35*math.exp(-q_*3); key(o,f,ps,eul=w*q_*.9+w,scale=(sc/math.sqrt(st_),sc*st_,sc/math.sqrt(st_)))
        hp=np.array([-.9-2.2*(1-math.exp(-h*1.6)),-2.6-1.9*(1-math.exp(-h*2.6)),-1.15-.5*h+.25*math.sin(h*7)*math.exp(-h)]); he.put(f,hp,.50); key(hl,f,hp+[0,-.8,.5]); keyv(BL.data,'energy',f,300 if t<0 else 1500); keyv(IN.data,'energy',f,0 if t<0 else 420*math.exp(-h*1.3)+60)
    crm=pw
    def upd(f):
        t=(f-HIT)/FPS; h=max(t,0); L=(1-math.exp(-h*2.))/2.; points('dust',np.array([0,-.3,0])+cv*L,cr*(t>0),crm,vel=cv*math.exp(-h*2)/FPS); he.shape(t+2,.07+.2*math.exp(-h*2)*(t>0),axis=(-.6,-.7,-.2),st=1+.3*math.exp(-h*3)*(t>0))
    return upd
def mat_wall():
    m=princ('wallc',(.80,.12,.12),.24,coat=1,sss=.35,sss_s=.2,col2=(1.,.40,.30),nscale=1.7,bump=.8,bscale=7); return m
if __name__=='__main__': run('p7',build)
