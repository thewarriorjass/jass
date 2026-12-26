"""Shot 2: the straw sucks you up. Camera flies with you: slush, straw mouth, a wild ride through the striped tube, light at the end."""
from ice import *
N=96; GO=float(os.environ.get('GO','.30'))
R=1.55
AX=Path([(0,0,-7),(0,0,-3),(0,0,0),(.1,.1,4),(.5,.6,9),(1.6,1.0,15),(3.4,.4,21),(5.6,-1.0,27),(8.6,-1.6,32),(12.6,-.6,36),(17.,1.2,39),(22,2.4,41.5),(28,2.6,43.5),(36,2.,46)],1600)
S0=float(np.interp(0,AX.P[:200,2],AX.S[:200])) if False else float(AX.S[np.argmin(np.abs(AX.P[:,2])+1e3*(np.arange(1600)>600))])
def mat_straw_in(name='swi'):
    """candy stripes seen from inside: sunlight glows through the plastic"""
    m=D.materials.new(name); t=NT(m); tc=t.n('ShaderNodeTexCoord'); sx=t.n('ShaderNodeSeparateXYZ'); t.l(tc.outputs['UV'],sx.inputs[0]); ph=t.n('ShaderNodeValue'); ph.name='phase'; u=t.math('FRACT',t.math('ADD',t.math('ADD',t.math('MULTIPLY',sx.outputs[0],1.),t.math('MULTIPLY',sx.outputs[1],1.)),ph.outputs[0])); st=t.ramp(u,[(0,(1,)*3),(.02,(0,)*3),(.48,(0,)*3),(.52,(1,)*3)]).outputs[0]; mx=t.n('ShaderNodeMix',data_type='RGBA'); t.l(st,mx.inputs[0]); mx.inputs[6].default_value=(1.,.012,.045,1); mx.inputs[7].default_value=(1.,.86,.70,1)
    n=t.n('ShaderNodeTexNoise',_Scale=.35,_Detail=2.); t.l(tc.outputs['Object'],n.inputs['Vector']); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; t.l(mx.outputs[2],I['Base Color']); I['Roughness'].default_value=.12; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.02; t.l(mx.outputs[2],I['Emission Color']); t.l(t.math('ADD',.22,t.math('MULTIPLY',t.ramp(n.outputs[0],[(.36,(0,)*3),(.62,(1,)*3)]).outputs[0],.55)),I['Emission Strength']); b=t.n('ShaderNodeTexNoise',_Scale=2.2,_Detail=3.); t.l(tc.outputs['Object'],b.inputs['Vector']); bp=t.n('ShaderNodeBump',_Strength=.16,_Distance=.1); t.l(b.outputs[0],bp.inputs['Height']); t.l(bp.outputs[0],I['Coat Normal']); t.l(p.outputs[0],t.out.inputs[0]); return m
def travel(t): q=max(t-GO,0); return -1.35+.22*max(0,min(t/GO,1))**3+ (4.2*q+10.8*q*q if q<1.05 else 4.2*1.05+10.8*1.05**2+(4.2+21.6*1.05)*(q-1.05))
def build(s):
    env('sunset',1.0,rot=4.7,sat=1.55,ex=.06); s.cycles.transmission_bounces=4; s.cycles.max_bounces=6; m=mat_straw_in(); L=AX.L; tunnel(AX,lambda S,T:R+0*S,m,s0=S0,s1=L-.5,ns=900,nt=96,uv=(3,.42)); mo=mat_straw_out(k=.55); tb=tube('out',mo,r=R+.13,wall=.13,L=9.); tb.location=(0,0,0)
    r=np.random.default_rng(3); h=Ice(light_=7.,mat=mat_ice('youm',tint=(.72,.94,1.),body=.14,mixc=(.30,.78,1.),es=.16,rs=1.2,crack=.7)); sm=mat_slush(body=.5,es=.22); n=2600; k0=np.arange(n)<1900; bs=np.where(k0,r.uniform(-9.,.2,n),0); ba=r.uniform(0,6.283,n); bq=np.where(k0,np.sqrt(r.random(n))*6.,0); sz=np.exp(r.normal(-2.0,.42,n)).clip(.05,.30); sl=Slush(n,sm,seed=5); rs=r.uniform(-7.5,30,n); rq=np.sqrt(r.uniform(.18,.86,n))*R; rv=r.uniform(.82,1.12,n); w=r.uniform(2,9,n)
    nd=900; ds=r.uniform(-6,34,nd); da=r.uniform(0,6.283,nd); dq=np.sqrt(r.uniform(.3,.9,nd))*R; dr=np.exp(r.normal(-3.35,.45,nd)).clip(.012,.10); dm=glassy('dw',(.55,.85,1),body=.2,mixc=(.15,.55,1))
    a=np.linspace(0,1,60); wm=mat_syrup('st2',c=(.0,.20,1.),es=.5); ns=12; sa=r.uniform(0,6.283,ns); so=r.uniform(-5,16,ns)
    gl=light('AREA',(0,0,0),1,(1,.90,.70),2.4); L1=glow('POINT',(0,0,0),30,(1,.85,.75),.4); L2=glow('POINT',(0,0,0),30,(.35,.75,1),.4); c=cam(17,2.4); en=glow('POINT',tuple(AX.at(L-2.)),900,(1,.72,.42),1.)
    light('AREA',(-6,-6,4),700,(1,.84,.64),1.6,look=(0,0,-2)); light('AREA',(7,3,2),700,(.45,.78,1),1.6,look=(0,0,-2)); dk=inst(ico('end',emit('endm',(1,.62,.42),5.),4)); dk.location=tuple(AX.at(L-.6)); dk.scale=(1.55,)*3
    def cen(t): x=S0+travel(t); p,T,N_,B=AX.frame(min(x,L-3.)); wv=.30*ss(0,.6,t-GO); return p+N_*wv*math.sin(t*9.)+B*wv*math.cos(t*7.3),T,N_,B,x
    def camx(t): return S0+travel(t)-kf(t,(0,2.75),(GO,2.6),(GO+.35,2.75),(GO+.8,2.1),(N/FPS,1.75))
    PH=m.node_tree.nodes['phase'].outputs[0]      # the stripes swirl along with the camera (1.5 turns a second): racing past it they would flicker 10 times a second
    for f in range(-1,N+2):
        t=f/FPS; qf=max(t-GO,0); PH.default_value=100.-.42*(camx(max(t,GO))-camx(GO))+1.5*qf*min(1,qf/.3+.4); PH.keyframe_insert('default_value',frame=f); p,T,N_,B,x=cen(t); tw=2.6*max(t-GO,0)**1.2; key(h.o,f)
        cs=camx(t); cp,cT,cN,cB=AX.frame(cs); a0=float(ss(GO+.20,GO-.15,t)); cp=cp+a0*np.array([.95,-1.55,.10]); lk=AX.at(min(x+1.5,L-1.)); lk=lerp(lk,p+[0,0,.75],a0); sh=shk(t,.012+.05*float(ss(GO,GO+.4,t)),13); key(c,f,cp+sh*(1-.4*a0),lk+sh*.5,roll=.75*max(t-GO,0)**1.15,up=(0,1,0) if a0<.0 else (.25,1,.0)); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-p))-.25); keyv(c.data,'lens',f,kf(t,(0,21),(GO,19),(GO+.6,14),(N/FPS,12.5)))
        h.put(f,p,.46,eul=(.4+tw*2.2,.5+tw*1.4,.3+tw*1.8),cam=cp); key(L1,f,AX.at(min(x+5.,L-1.5))); key(L2,f,AX.at(max(cs-1.2,.5)))
    def upd(f):
        t=f/FPS; tv=travel(t); q=max(t-GO,0); e=1/FPS/4
        def P_(t):
            tv=travel(t); pull=max(t-GO+.12,0)
            zb=bs; rad=bq*np.exp(-pull*1.6*np.exp(-(bq/2.6)**2)*2.); lift=np.where(rad<R*.85,1,0)*np.clip((R*.85-rad)/.5,0,1)*tv*.9*(pull>0); A=np.stack([rad*np.cos(ba),rad*np.sin(ba),-1.5+zb*.42+lift-.25*np.exp(-(rad/2.)**2)*0],1)
            S=S0+(tv+rs*1.)*1.; S=np.where(rs>-1.0,rs+S0+tv*rv,S); S=(S-S0+1.2)%(L-S0-1.)+S0-1.2; w_=ba+t*2.2; B_=AX.pos(np.clip(S,.1,L-1),rq*np.cos(w_),rq*np.sin(w_)); ok=(S<camx(t)-.3)|(S>camx(t)+.75)
            return np.where(k0[:,None],A,B_),np.where(k0,1.,ok*(q>.0))
        A,on=P_(t); A2,_=P_(t+e); cam_=np.array(AX.at(camx(t))); s.frame_set(f); cam_=np.array(D.objects['cam'].location); near=np.linalg.norm(A-cam_,axis=1); d=np.linalg.norm(A-cen(t)[0],axis=1); hx=cen(t)[0]-cam_; hl=np.linalg.norm(hx); al=np.clip((A-cam_)@hx/hl/hl,0,1.05); cone=np.linalg.norm(A-cam_-al[:,None]*hx,axis=1)+(al>=1.04)*9; v=np.clip((A2-A)/4/e/FPS*1.,-1.2,1.2)*0; sl.set(A,sz*np.where(k0,1.,.80)*on*np.clip((near-.95)/.5,0,1)*(d>.60)*(cone>.30)+1e-4,spin=w*(t+q))
        S=(ds+tv*1.05*1.0)%(L-S0-1.)+S0; a_=da+t*2.6; Pd=AX.pos(S,dq*np.cos(a_),dq*np.sin(a_)); Td=AX.at(S,AX.T); sp=(travel(t+.02)-travel(t))/.02; points('drops',Pd,dr*(np.linalg.norm(Pd-cam_,axis=1)>.35)*(q>0)+1e-5,dm,vel=Td*sp*1.05/FPS*(q>0))
        C=[];Q=[]
        for i in range(ns): S=S0+(so[i]+tv*.96)%(L-S0-8.)+a*4.; an=sa[i]+a*2.1+t*3.; rr=R*(.93-.05*np.sin(a*9+i)); C.append(AX.pos(np.clip(S,.1,L-1),rr*np.cos(an),rr*np.sin(an))); Q.append((.012+.045*np.sin(a*np.pi)**2*(.6+.4*np.sin(a*14+t*20+i)))*(q>.1)+1e-4)
        strands('streaks',np.array(C),np.array(Q),wm,nseg=8)
    return upd
if __name__=='__main__': run('q2',build)
