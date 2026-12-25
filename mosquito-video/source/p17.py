"""Shot 17: an ice cube slams on the bump. Frost, cold mist, relief."""
from p16 import *
N=70; HIT=float(os.environ.get('T17','.42'))
def cube_mesh(mat):
    P0=1.38
    def sdf(P): q=np.abs(P)-np.array([P0-.30,P0-.34,P0-.42]); d=np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-.26; return d+.055*fbm(P*1.1,3)+.018*noise(P*4.5,2)
    V,F=polygonize(sdf,(-1.7,)*3,(1.7,)*3,.05); me=D.meshes.new('cube'); fast_mesh(me,V,F); me.materials.append(mat); return me
def build(s):
    env('sunset',.95,rot=float(os.environ.get('ER17','4.4')),sat=1.4,tint=(.62,.95,1.35),ex=.10); sk=setup_skin(); hr=sk.hairs(k=140,free=2.0,L=(.6,1.5)); c=cam(27,2.4); r=np.random.default_rng(14); light('AREA',(-5,-4,4.5),380,(.75,.90,1),1.3,look=(0,0,1.)); light('AREA',(5,1.5,3.5),520,(.35,.70,1),1.5,look=(0,0,1.2)); light('AREA',(0,6,4),620,(.70,.95,1),1.6,look=(0,0,1.4)); s.cycles.transmission_bounces=6; s.cycles.max_bounces=8; s.cycles.transparent_max_bounces=20
    im=glassy('ice',(.90,.975,1.),rough=.035,ior=1.27); nt=im.node_tree; g=[n for n in nt.nodes if n.type=='BSDF_GLASS'][0]; tc=nt.nodes.new('ShaderNodeTexCoord'); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=5.; nz.inputs['Detail'].default_value=4.; b=nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.25; b.inputs['Distance'].default_value=.04; nt.links.new(tc.outputs['Object'],nz.inputs['Vector']); nt.links.new(nz.outputs[0],b.inputs['Height']); nt.links.new(b.outputs[0],g.inputs['Normal']); cu=inst(cube_mesh(im),'cube')
    # white cracks, a cloudy heart and tiny bubbles inside
    wm=D.materials.new('crk'); t=NT(wm); e=t.n('ShaderNodeBsdfPrincipled'); e.inputs['Base Color'].default_value=(.90,.97,1,1); e.inputs['Emission Color'].default_value=(.65,.90,1,1); e.inputs['Emission Strength'].default_value=.35; tr=t.n('ShaderNodeBsdfTransparent'); mx=t.n('ShaderNodeMixShader'); tc=t.n('ShaderNodeTexCoord'); nz=t.n('ShaderNodeTexNoise',_Scale=3.4,_Detail=6.); t.l(tc.outputs['Object'],nz.inputs['Vector']); t.l(t.ramp(nz.outputs[0],[(.47,(0,)*3),(.66,(.60,)*3)]).outputs[0],mx.inputs[0]); t.l(tr.outputs[0],mx.inputs[1]); t.l(e.outputs[0],mx.inputs[2]); t.l(mx.outputs[0],t.out.inputs[0])
    for j in range(7): k=ico(f'crk{j}',wm,4,disp=lambda p,j=j:1+.25*math.sin(p.x*5+j)*math.cos(p.z*6+j)); o=inst(k,'crk',cu); o.location=r.uniform(-.55,.55,3); o.rotation_euler=r.uniform(0,3.1,3); o.scale=(r.uniform(.4,.95),r.uniform(.3,.7),.012)
    bp=points('ibub',np.concatenate([r.normal(0,.36,(260,3)),r.uniform(-.95,.95,(120,3))*[1,1,.85]]),np.exp(r.normal(-4.1,.45,380)).clip(.006,.05),emit('ibm',(.85,.96,1),1.1)); bp.parent=cu
    # frost crystals creeping over the skin
    k=1500; a=r.uniform(0,6.28,k); rd=np.sqrt(r.uniform(1.0,16.,k)); fx_,fy=rd*np.cos(a),rd*np.sin(a); st=[]; fm=princ('frost',(.86,.96,1.),.12,coat=1,trans=.45,ior=1.3,emis=(.55,.85,1),es=.22); fn=nrm(np.stack([r.normal(0,.7,k),r.normal(0,.7,k),r.uniform(.4,1.2,k)],1)); fl=r.uniform(.06,.24,k); v=np.linspace(0,1,4)
    chn=170; cd=nrm(np.stack([r.normal(0,1,chn),r.normal(-.2,1,chn),r.uniform(.15,1.1,chn)],1)); cs=r.uniform(2,8.5,chn); cz=np.exp(r.normal(-2.9,.5,chn)).clip(.02,.17); chip=ico('ich',glassy('ichm',(.9,.98,1),rough=.02,ior=1.3,body=.12,mixc=(.8,.95,1)),1,disp=lambda p:1+.4*math.sin(p.x*4+p.y*3)); CO_=[inst(chip,'ich') for _ in range(chn)]; cw=r.normal(0,8,(chn,3))
    fog=mat_fog('cold',(.72,.92,1.),.85,.12); nf=70; fa=r.uniform(0,6.28,nf); fs=r.uniform(.8,3.2,nf); fr=r.uniform(.5,1.2,nf)
    for f in range(-1,N+2):
        t=f/FPS; q=max(t-HIT,0); on=t>=HIT; zr=2.02-.42*float(ss(0,.8,q)); z=zr+.10*math.exp(-q*8)*math.sin(q*36) if on else zr+7.5*(HIT-t)**1.2+.0; key(cu,f,(0,0,z),eul=(.10+.5*(HIT-t)*(not on),-.08+.9*(HIT-t)*(not on),.55+1.6*(HIT-t)*(not on)+.03*math.sin(q*30)*math.exp(-q*6)))
        for i,o in enumerate(CO_): p=np.array([0,0,1.1])+nrm(cd[i]*[1,1,.0]+1e-6)*1.35*[1,1,0]+cd[i]*cs[i]*q+np.array([0,0,-6.])*q*q; key(o,f,tuple(np.maximum(p,[-99,-99,.05])) if on else (0,0,-4),eul=tuple(cw[i]*min(q,.9)),scale=cz[i]*(1 if on else .01))
        hit=math.exp(-q*6)*on; a=lerp(-.45,.40,float(ss(0,N/FPS,t))); D_=kf(t,(0,6.4),(HIT,6.1),(HIT+.12,6.9),(2.3,5.2)); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,1.5),(2.3,2.0))]); lk=np.array([0,0,kf(t,(0,1.7),(HIT,1.35),(2.3,1.35))]); sh=shk(t,.015+.25*hit,13); key(c,f,cp+sh,lk+sh*.5,roll=kf(t,(0,.12),(2.3,-.08)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,D_-1.5)
    def upd(f):
        t=f/FPS; q=max(t-HIT,0); on=t>=HIT; ic=float(ss(.05,1.5,q)); g=1.-.55*float(ss(0,1.6,q)); sk.set(lambda X,Y,b: np.minimum(bump(X,Y,b,g),(2.6 if not on else (2.02-.42*float(ss(0,.8,q)))-1.27+.25*np.maximum(np.maximum(np.abs(X),np.abs(Y))-1.0,0)*4))); fz=ss(4.4*float(ss(0,1.0,q))+.05,4.4*float(ss(0,1.0,q))-1.2,np.hypot(sk.X,sk.Y)+.4*sk.base*8)*on; m=redness(sk,g,ic*.85); w=(fz*(.35+.35*np.clip(noise(sk.P*3.,4)*2+.6,0,1)))[...,None]; m=m*(1-w)+np.array([.95,1.45,1.95])*w; sk.colour(m)
        front=4.4*float(ss(0,1.0,q)); gr=ss(front,front-.6,rd)*on; Z=np.interp(rd,[0,1.,2,3,9],[1.0*g,.8*g,.25*g,.02,0]); B0=np.stack([fx_,fy,Z-.02+.03*np.sin(fx_*9)],1); L=(fl*gr)[:,None]*fn; strands('fro',B0[:,None]+L[:,None]*v[None,:,None],np.maximum((.022*gr)[:,None]*(1-.93*v)[None],1e-4),fm,nseg=5)
        e=1-math.exp(-q*1.8); R=1.2+fs*e*1.6; P=np.stack([R*np.cos(fa+.3*q),R*np.sin(fa+.3*q),.35+.35*np.sin(fa*3+q)+.5*q*np.exp(-fs)],1); points('fogp',P if on else P*0-[0,0,30],fr*(.4+.9*e),fog)
    return upd
if __name__=='__main__': run('p17',build)
