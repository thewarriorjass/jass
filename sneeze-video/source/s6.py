"""Shot 6: racing down the throat; the vocal cords slam shut in the camera's face."""
from w import *
N=46; HIT=17
from nose import smax,ell
def sdf(P,op,jig):
    x,y,z=P[...,0],P[...,1],P[...,2]; ax=np.abs(x); d=1e3
    th=np.clip((z+1.45)/2.9,0,1); w=op*.98*th**.8*(1.02-ss(.86,1.,th))+jig*np.sin(z*6)*.05*(1-op); R=np.sqrt(x*x+z*z)
    fold=smax(w-ax+.10*np.clip(-(y-.0)*1.0,-.4,.6),np.abs(y+.12)-.26-.10*np.clip(ax-.2,0,1),.20); d=fold
    fal=smax(.62+.55*op*th+.12*np.sin(z*2.2)-ax,np.abs(y-.82)-.27,.30); d=smin(d,fal,.12)
    X=P.copy(); X[...,0]=ax; ar=ell(X,(.42+.42*op,.62,1.28),(.42,.55,.36)); d=smin(d,ar,.25); ep=ell(P,(0,1.75,-1.75),(1.05,.85,.30)); d=smin(d,ep,.3)
    wall=1.95+.10*np.sin(3*np.arctan2(z,x)+y*1.7)+.12*np.sin(y*3.1)-R; d=smin(d,wall,.35); return d+.022*fbm(P*3.,3)
def build(s):
    world((.02,.0,.01),1); s.view_settings.exposure=.12; m=D.materials.new('cord'); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; at=t.n('ShaderNodeAttribute',attribute_name='edge'); tc=t.n('ShaderNodeTexCoord'); nz=t.n('ShaderNodeTexNoise',_Scale=2.2,_Detail=3.,_Distortion=.6); t.l(tc.outputs['Object'],nz.inputs['Vector']); red=t.ramp(nz.outputs[0],[(.32,(.52,.03,.05)),(.52,(.86,.17,.17)),(.72,(1,.42,.36))]).outputs[0]
    vn=t.math('ABSOLUTE',t.math('SUBTRACT',nz.outputs[0],.5)); vv=t.ramp(vn,[(0,(1,1,1)),(.018,(0,0,0))]).outputs[0]; mv=t.n('ShaderNodeMix',data_type='RGBA'); t.l(t.math('MULTIPLY',vv,.5),mv.inputs[0]); t.l(red,mv.inputs[6]); mv.inputs[7].default_value=(.38,.0,.05,1); mx=t.n('ShaderNodeMix',data_type='RGBA'); t.l(at.outputs['Fac'],mx.inputs[0]); t.l(mv.outputs[2],mx.inputs[6]); mx.inputs[7].default_value=(1,.87,.74,1); t.l(mx.outputs[2],I['Base Color']); I['Roughness'].default_value=.24; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.04; I['Subsurface Weight'].default_value=0.; I['Subsurface Radius'].default_value=(1,.3,.25); I['Subsurface Scale'].default_value=.15; n2=t.n('ShaderNodeTexNoise',_Scale=13.,_Detail=2.); t.l(tc.outputs['Object'],n2.inputs['Vector']); b=t.n('ShaderNodeBump',_Strength=.45,_Distance=.035); t.l(n2.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(p.outputs[0],t.out.inputs[0])
    me=D.meshes.new('cords'); me.materials.append(m); link(D.objects.new('cords',me)); tunnel(Path([(0,7.5,0),(0,4.5,0),(0,2.,0)]),lambda S,T:1.95+.10*np.sin(3*T+S)+.12*np.sin(S*3.1)+.12*np.cos(S*1.3),tissue('thr',tint=(1,.72,.74),glow=.1),ns=160,nt=160,uv=(2,.12),disp=lambda V,S,T:.16*fbm(V*1.2,3)); tunnel(Path([(0,-1.2,0),(.1,-6,0),(.6,-14,0)]),lambda S,T:1.6+.14*np.cos(S*6.5),tissue('low',tint=(1,.5,.5),glow=.35),ns=220,nt=120,uv=(2,.12))
    c=cam(15); light('POINT',(.3,.35,0),50,(1,.88,.78),.25,parent=c); light('POINT',(-.7,-.5,-1.2),10,(.45,.72,1),.25,parent=c); G=light('POINT',(0,-2.4,.3),260,(1,.12,.04),.5); r=np.random.default_rng(3); u=np.linspace(0,1,8); C=[];R=[]
    for i in range(420): a,q=r.uniform(0,6.28),math.sqrt(r.uniform(.14,1))*1.5; y0=r.uniform(-6,12); L=r.uniform(.4,1.6); C.append(np.stack([np.full(8,q*math.cos(a)),y0+u*L,np.full(8,q*math.sin(a))],1)); R.append(.0045*np.sin(np.pi*np.clip(u,.03,.97)))
    wo=strands('wind',np.array(C),np.array(R),emit('air',(.5,.9,1),4.),nseg=4)
    for f in range(-1,N+2):
        t=(f-HIT)/FPS; h=max(t,0); sh=shk(t+2,.02+.22*math.exp(-h*5.5)*(t>=0),12); key(c,f,np.array([.12*math.sin(t*3),kf(t,(-.57,7.2),(0,2.75),(.12,2.35),(.3,3.0),(1,2.75)),-.25])+sh,look=(sh[0]*.3,0,.15),roll=kf(t,(-.57,-.8),(0,0),(1,.12))+sh[2]*.4,up=(0,0,1)); key(wo,f,(0,-(t+.6)*16 if t<0 else -9.6-h*1.0,0)); keyv(G.data,'energy',f,260+(700*ss(.1,.9,t)*(.8+.2*math.sin(t*40)) if t>0 else 0))
    def upd(f):
        t=(f-HIT)/FPS; op=1. if t<-.13 else max(0.,-t/.13)**.7 if t<0 else .10*abs(math.sin(t*22))*math.exp(-t*9); V,F=polygonize(lambda P:sdf(P,op,math.sin(t*50)*math.exp(-h_(t)*3)),(-2.3,-1.0,-2.3),(2.3,2.9,2.3),.055); V=np.asarray(V); fast_mesh(me,V,F); th=np.clip((V[:,2]+1.45)/2.9,0,1); w=op*.98*th**.8; e=np.exp(-((np.abs(V[:,0])-w)/.40)**2)*np.exp(-((V[:,1]-.06)/.36)**2)*ss(1.35,.95,np.abs(V[:,2])); a=me.attributes.get('edge') or me.attributes.new('edge','FLOAT','POINT'); a.data.foreach_set('value',np.clip(e*1.5,0,1).astype(np.float32))
        if t>0:
            k=170; q=np.random.default_rng(5); v=np.stack([q.normal(0,1.6,k),q.uniform(2,9,k),q.normal(0,1.6,k)],1); P=np.stack([q.normal(0,.12,k),np.full(k,.35),q.uniform(-1.2,1.1,k)],1)+v*(1-math.exp(-t*3))/3; points('spit',P,q.uniform(.008,.030,k)*(np.linalg.norm(P-[0,2.8,-.2],axis=1)>.9),DROP[0],vel=v*math.exp(-t*3)/FPS)
    DROP.append(glassy('drop',(1,.95,.9),body=.2,mixc=(1,.85,.75))); return upd
DROP=[]
def h_(t): return max(t,0)
if __name__=='__main__': run('s6',build)
