"""Shot 13: where the sound comes from. A fat yellow party balloon lets go: its loose rubber neck flaps open and shut in slow motion (FHZ times a second), just like the exit does."""
from gut import *
E_=lambda k,d: float(os.environ.get(k,d)); N=130; FH=E_('FHZ','3.6'); GO_=E_('FGO','.25')
def build(s):
    world((.01,.09,.13),1.); s.view_settings.exposure=.0; s.cycles.max_bounces=6
    # profile of the skin: (distance along the axis, radius, how loose 0..1); outside, round the bead, back inside
    a=np.linspace(math.pi*.999,.46,90); R0=5.2; X=[-R0*1.08+R0*1.08*math.cos(q) if False else R0*1.10*math.cos(q) for q in a]; Y=[R0*math.sin(q) for q in a]; X=np.array(X); Y=np.array(Y); x0,y0=X[-1],Y[-1]
    u=np.linspace(0,1,70)[1:]; nx=x0+u*6.6; ny=.74+(y0-.74)*(1-u)**2.8*np.exp(-u*.6)+.22*u**6; X=np.r_[X,nx]; Y=np.r_[Y,ny]; b=np.linspace(-.5*math.pi,1.0*math.pi,18); xe,ye=X[-1],Y[-1]; X=np.r_[X,xe+.17*np.cos(b)*1.+.02]; Y=np.r_[Y,ye+.13+.19*np.sin(b)*1.+.05]; X=np.r_[X,np.linspace(xe-.15,xe-5.,30)]; Y=np.r_[Y,np.interp(np.linspace(xe-.15,xe-5.,30),nx,ny)-.10]
    ns=len(X); nt_=180; th=np.linspace(0,2*np.pi,nt_,endpoint=False); S,T=np.meshgrid(np.arange(ns),th,indexing='ij'); i=np.arange(ns*nt_).reshape(ns,nt_); p,q=i[:-1],i[1:]; F=np.stack([p,np.roll(p,-1,1),np.roll(q,-1,1),q],-1).reshape(-1,4); lo=ss(x0+1.6,xe,X)
    m=princ('latex',(1.,.50,.012),.12,coat=1,sss=.30,sss_r=(1.,.55,.15),rim=(1.,.80,.30),rim_s=.45,emis=(1.,.42,.01),es=.16); me=D.meshes.new('balloon'); fast_mesh(me,np.zeros((ns*nt_,3)),np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])); me.materials.append(m); o=link(D.objects.new('balloon',me)); rid=np.cos(22*T+.8*np.sin(3*T))*.5+np.cos(13*T+1)*.3
    # stage: teal curtain of light, floor of soft colour, green gas inside the neck
    bk=D.materials.new('back'); t_=NT(bk); e=t_.n('ShaderNodeEmission'); tc=t_.n('ShaderNodeTexCoord'); gr=t_.n('ShaderNodeTexGradient',gradient_type='SPHERICAL'); mp=t_.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.036,.036,.036); t_.l(tc.outputs['Object'],mp.inputs['Vector']); t_.l(mp.outputs[0],gr.inputs['Vector']); rp=t_.ramp(gr.outputs[0],[(0.,(.10,.0,.26)),(.40,(.42,.02,.62)),(.80,(1.,.10,.62)),(1.,(1.,.42,.70))]); rp.color_ramp.interpolation='EASE'; t_.l(rp.outputs[0],e.inputs[0]); e.inputs[1].default_value=.85; t_.l(e.outputs[0],t_.out.inputs[0]); w=60; mesh_=D.meshes.new('bk'); mesh_.from_pydata([(-w,0,-w),(w,0,-w),(w,0,w),(-w,0,w)],[],[(0,1,2,3)]); mesh_.materials.append(bk); bo=link(D.objects.new('bk',mesh_)); bo.location=(-4,26,1)
    gi=glow('POINT',(0,0,0),260,(.35,1.,.10),.5); c=cam(35,2.); light('AREA',(-9,-9,11),2300,(1,.95,.88),5,look=(0,0,0)); light('AREA',(11,-3,4),1100,(1.,.80,.55),4,look=(0,0,0)); light('AREA',(-3,9,8),1300,(1,.45,.8),5,look=(0,0,0)); glow('AREA',(4,-12,-7),420,(1.,.75,.35),6,look=(0,0,0))
    Ax=nrm(np.array([[.50,-.42,-.72]]))[0]; Bx=nrm(np.cross(Ax,[0,0,1.])[None])[0]; Cx=np.cross(Bx,Ax); O_=np.array([-1.6,2.5,3.6]); u_=ss(x0+.8,xe,X)
    def state(t):
        q=max(t-GO_,0); on=float(ss(0,.12,q)); ph=2*math.pi*FH*q; return q,on,ph
    global RIM
    def rim(t):
        q,on,ph=state(t); L=xe; k=1.; sway=np.array([.9*math.sin(ph*.5-1.),.55*math.sin(ph*.37)])*on; return O_+Ax*L+Bx*sway[0]+Cx*sway[1]
    RIM=rim
    for f in range(-1,N+2):
        t=f/FPS; q,on,ph=state(t); lk=O_+Ax*(xe-5.2); a_=kf(t,(0,.10),(GO_+.5,-.08),(N/FPS,-.42)); d_=kf(t,(0,36.),(GO_,29.),(GO_+.12,31.),(N/FPS,24.5)); v=np.array([.42+a_*1.2,-1.,.02]); v=v/np.linalg.norm(v); cp=lk+v*d_+np.array([0,0,.6]); sh=shk(t,.02+.30*math.exp(-q*6)*(q>0)+.035*on,13); key(c,f,cp+sh,lk*.88+rim(t)*.12+sh*.4,roll=kf(t,(0,.22),(GO_+.3,-.08),(N/FPS,.10)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,float(np.linalg.norm(cp-rim(t)))); keyv(c.data,'lens',f,kf(t,(0,42),(GO_,46),(GO_+.12,40),(N/FPS,50))); gi.location=tuple(O_+Ax*(xe-2.)); gi.keyframe_insert('location',frame=f); keyv(gi.data,'energy',f,300*(.35+.65*on))
    def upd(f):
        t=f/FPS; q,on,ph=state(t); W_=X-xe; lag=ph+W_*1.15; op=.5+.5*np.sin(lag); hh=1-lo*(1-(.045+1.10*op**1.3))*(on*.985+(1-on)*1.)                 # height of the opening: nearly shut .. wide open
        if on<1: hh=hh*on+(1-on)*(1-lo*.955)
        ww=1+lo*(.62-.42*op*on); wav=lo[:,None]*(.13*np.sin(3*T+lag[:,None]*1.7)+.08*np.sin(5*T-lag[:,None]*2.3))*on*(.3+op[:,None]); br=1-.10*float(ss(0,3.5,q))*ss(x0+2.4,x0-1.5,X); RR=Y[:,None]*br[:,None]+.030*rid*u_[:,None]*(1.4-op[:,None])*np.sin(np.pi*np.clip(u_,.0,1.))[:,None]**.5*1.2+.02*rid*lo[:,None]
        y=np.cos(T)*RR*ww[:,None]; z=np.sin(T)*RR*hh[:,None]+wav*np.sign(np.sin(T))*np.abs(np.sin(T))**.5*.4; sw=u_**2; bx=sw*.9*np.sin(ph*.5+W_*.35-1.)*on; cz=sw*(.55*np.sin(ph*.37+W_*.3)*on); jig=1+.012*np.sin(T*2+t*20)*(X[:,None]<x0)*on
        P=O_+X[:,None,None]*Ax+(y*jig+bx[:,None])[...,None]*Bx+(z*jig+cz[:,None])[...,None]*Cx; me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.update()
    return upd
if __name__=='__main__': run('g8',build)
