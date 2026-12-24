"""Shot 15: hands off, patch on. A clear gel patch slaps down and drinks the gunk."""
from w2 import *
N=108; HIT=24
RP=2.15
def grow(t): return .98 if t<0 else .30+.68*math.exp(-t*2.1)*(1-.25*math.exp(-t*7)*0)
def build(s):
    outside(rot=2.2,w=.52,ex=-.03,warm=.85,c1=(1,.86,.66),c2=(.62,1.,.90),c3=(.30,.75,1)); sk=Skin(tone=(.76,.39,.26)); sk.fuzz(free=2.7); c=cam(26,2.8); H=Head(hero=False); r=np.random.default_rng(3)
    n,nt=90,160; rr=np.linspace(0,1,n)**.8*RP; th=np.linspace(0,2*np.pi,nt,endpoint=False); RR,TT=np.meshgrid(rr,th,indexing='ij'); PX,PY=RR*np.cos(TT),RR*np.sin(TT); id_=np.arange(n*nt).reshape(n,nt); a,b=id_[:-1],id_[1:]; Fq=np.stack([a,b,np.roll(b,-1,1),np.roll(a,-1,1)],-1).reshape(-1,4); O=n*nt; e=id_[-1]; W=np.stack([e,e+O,np.roll(e,-1)+O,np.roll(e,-1)],-1); Fq=np.concatenate([Fq,Fq[:,::-1]+O,W]); Fq=np.concatenate([Fq[:,[0,1,2]],Fq[:,[0,2,3]]])
    m=D.materials.new('patch'); t=NT(m); gl=t.n('ShaderNodeBsdfGlass',_Roughness=.06,_IOR=1.22); gl.inputs[0].default_value=(.97,1.,.985,1); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; I['Base Color'].default_value=(.50,.48,.40,1); I['Roughness'].default_value=.25; I['Coat Weight'].default_value=.35; I['Coat Roughness'].default_value=.05; I['Subsurface Weight'].default_value=.5; I['Subsurface Radius'].default_value=(1,.9,.7); I['Subsurface Scale'].default_value=.2; I['Emission Color'].default_value=(1,.97,.86,1); I['Emission Strength'].default_value=0; at=t.n('ShaderNodeAttribute',attribute_name='wh'); mx=t.n('ShaderNodeMixShader'); t.l(at.outputs['Fac'],mx.inputs[0]); t.l(gl.outputs[0],mx.inputs[1]); t.l(p.outputs[0],mx.inputs[2]); lp=t.n('ShaderNodeLightPath'); tr=t.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.96,1,.985,1); m2=t.n('ShaderNodeMixShader'); t.l(lp.outputs['Is Shadow Ray'],m2.inputs[0]); t.l(mx.outputs[0],m2.inputs[1]); t.l(tr.outputs[0],m2.inputs[2]); t.l(m2.outputs[0],t.out.inputs[0]); nz=t.n('ShaderNodeTexNoise',_Scale=16.,_Detail=2.); tc=t.n('ShaderNodeTexCoord'); t.l(tc.outputs['Object'],nz.inputs['Vector']); bm=t.n('ShaderNodeBump',_Strength=.10,_Distance=.03); t.l(nz.outputs[0],bm.inputs['Height']); t.l(bm.outputs[0],p.inputs['Normal']); t.l(bm.outputs[0],gl.inputs['Normal'])
    me=D.meshes.new('patch'); me.materials.append(m); link(D.objects.new('patch',me)); fast_mesh(me,np.zeros((2*O,3))+np.r_[0,0,0],Fq); wa=me.attributes.new('wh','FLOAT','POINT'); nw=.35*fbm(np.stack([PX*1.6,PY*1.6,0*PX],-1),3)
    # gunk streaming upwards into the gel
    k=130; an=r.uniform(0,6.28,k); q0=np.sqrt(r.uniform(0,1,k))*.62; bs=r.uniform(0,1,k); br=r.uniform(.018,.055,k); pm=H.pus; he=Hero()
    def top(t): g=grow(t); up=kf(t,(0,1.),(1.6,.35)); return ztop(g)-.27+.70*max(g,.25)*up
    def sheet(t):
        g=grow(t); tp=top(max(t,0)); R=np.hypot(PX,PY); drape=(tp+.05)*np.exp(-(R/(1.28+.14*g))**3.2)+.10+.05*np.exp(-R*R*.8); 
        if t>=0: z=drape+.13*np.exp(-t*5.5)*np.cos(np.sqrt(R*R+.09)*5-t*34)*np.exp(-R*R*.12)+.0; ex=1+.07*math.exp(-t*7)*math.cos(t*38)
        else: u=-t*FPS/HIT; fl=.55*u*np.sin(R*1.3+t*20)+.45*u*(PX/RP); z=drape*(1-ss(0,.5,u))+ss(0,.5,u)*(tp*.6)+u**1.1*6.2+fl; ex=1.
        T=.085*np.sqrt(np.clip(1-(R/RP)**10,0,1))+.004; return np.concatenate([np.stack([PX*ex,PY*ex,z+T],-1).reshape(-1,3),np.stack([PX*ex,PY*ex,z-T*.3],-1).reshape(-1,3)])
    for f in range(-1,N+2):
        t=(f-HIT)/FPS; h=max(t,0); sh=shk(t+2,.02+.20*math.exp(-h*6)*(t>=0),12); a=kf(t,(-.8,-.85),(0,-.35),(2.9,.55)); D_=kf(t,(-.8,5.0),(0,5.9),(.12,5.2),(1.2,4.4),(2.9,3.5)); cp=np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(-.8,2.1),(0,2.6),(2.9,2.4))]); lk=np.array([0,0,kf(t,(-.8,1.25),(0,.95),(2.9,.62))]); key(c,f,cp+sh,lk+sh*.5,roll=kf(t,(-.8,-.22),(0,.05),(2.9,-.10)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-lk))-.7); g=grow(t); up=kf(t,(0,1.),(1.6,.35)); H.put(f,max(t,0),ztop(g)-.0,max(g,.25),.02*math.sin(t*50)*math.exp(-h*4)*(t>0),up=up*(1-.25*math.exp(-h*9)*(t>=0)),sx=1.,sy=1.)
        b=abs(math.cos(h*7))*math.exp(-h*2.4)*.9 if t>=0 else 0; he.put(f,np.array([1.55,-2.15,.38+b]),.36)
    def upd(f):
        t=(f-HIT)/FPS; h=max(t,0); me.vertices.foreach_set('co',sheet(t).astype(np.float32).ravel()); me.update(); R=np.hypot(PX,PY)+nw; rad=1.45*float(ss(.25,2.6,t)); w=.94*ss(rad+.10,rad-.22,R)*(rad>.02)+.03; me.attributes['wh'].data.foreach_set('value',np.tile(w.ravel(),2).astype(np.float32)); sk.set(g=grow(t),head=.25,hr=.72,ripple=.55*math.exp(-h*5)*(t>=0),rt=h); sk.colour(red=1.-.55*float(ss(.3,2.6,t)),head=.9*(1-.6*float(ss(.3,2.4,t))),hr=.66); u=(bs+t*1.1)%1.; zt=ztop(grow(t))-.35; H_=top(h)+.02-zt; q=q0*(1+.5*u); points('up',np.stack([q*np.cos(an+t),q*np.sin(an+t),zt+H_*u],1),br*np.sin(np.pi*u)*(t>.15)*(1-float(ss(1.8,2.6,t))),pm,vel=np.tile([0,0,H_*1.1/FPS],(k,1))); he.shape(t+1,.06+.16*math.exp(-h*2)*(t>0),st=1+.12*math.sin(h*14)*math.exp(-h*2))
    return upd
if __name__=='__main__': run('p15b',build)
