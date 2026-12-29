"""A real-looking flat hand (palm down, fingers towards -y) for the slap"""
from mosq import *
from w2 import mat_finger
from nose import smax
def hand_sdf(P):
    f=np.full(P.shape[:-1],9.)
    pal=np.linalg.norm((P-np.array([0,1.6,0]))/np.array([2.15,2.3,.62]),axis=-1)-1.; f=pal*.62
    for x,l,yw,rr,sp in ((-1.55,2.5,.0,.50,-.20),(-.52,3.05,-.25,.54,-.06),(.52,2.85,-.2,.53,.07),(1.50,2.15,.15,.46,.22)):
        a=np.array([x,.1+yw,.05]); d=nrm(np.array([sp,-1,.02])); b=a+d*l*.5; e=a+d*l; g=smin(sdf_capsule(P,a,b,rr*1.04,rr*.97),sdf_capsule(P,b,e,rr*.97,rr*.80),.08)
        for q in (.02,.50,.80): pp=a+d*l*q; s=(P-pp)@d; g=g+.035*np.exp(-(s/.05)**2)*(P[...,2]<.1)
        f=smin(f,g,.22)
    a=np.array([-1.7,2.4,-.05]); b=np.array([-2.95,1.1,-.15]); e=np.array([-3.35,-.15,-.12]); g=smin(sdf_capsule(P,a,b,.66,.56),sdf_capsule(P,b,e,.55,.44),.1); f=smin(f,g,.3); f=smin(f,sdf_capsule(P,np.array([0,3,0.]),np.array([.1,9,.6]),1.35,1.6),.7)
    f=f+.05*np.exp(-((P[...,1]-1.0+.35*P[...,0]+.12*P[...,0]**2)/.06)**2)*(P[...,2]<-.2)+.05*np.exp(-((P[...,1]-1.7-.15*P[...,0])/.06)**2)*(P[...,2]<-.2); return f
def hand(res=.075,scale=1.):
    import os
    fn=f'{HERE}/tex/hand2_{res}.npz'
    if not os.path.exists(fn): V,F=polygonize(hand_sdf,(-4.4,-4.1,-1.4),(2.9,8.6,2.2),res); np.savez(fn+f'.{os.getpid()}.npz',V=V,F=F); os.replace(fn+f'.{os.getpid()}.npz',fn)
    z=np.load(fn); V,F=z['V'],z['F']; me=D.meshes.new('hand'); fast_mesh(me,V,F); m=mat_finger(); me.materials.append(m); n=fbm(V*1.6,3); tip=np.exp(-((V[:,1]+2.6)/.7)**2); C=np.array([.70,.36,.25])*(1+.10*n)[:,None]; under=ss(.1,-.35,V[:,2]); C=lerp(C,np.array([.84,.40,.32])*(1+.12*n)[:,None],under[:,None]); C=C*(1-tip[:,None]*np.array([.0,.22,.18])); colattr(me,C); fattr(me,np.hypot(V[:,0]*1.0,V[:,1]*.6)*1.1+.2*noise(V*1.1),'rid'); fattr(me,.8*under,'ridk'); o=link(D.objects.new('hand',me)); o.scale=(scale,)*3; return o
