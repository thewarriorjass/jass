"""Shot 12: her face. The light goes, a giant hand comes down behind her."""
from cells import *
from hand import hand
N=66; E=N/FPS
def build(s):
    env('forest',.95,rot=.95,sat=1.35,tint=(.90,1.,1.05),ex=.05); W=s.world.node_tree; bg=[n for n in W.nodes if n.type=='BACKGROUND'][0]; sk=Skin2(n=560,ext=13.,pw=1.7); sk.hairs(k=110,free=1.4); m=Mosq(eye=4); B=m.B; m.dirn=nrm(np.array([0,-.32,-1.])); m.mouth(.75); m.fill(1.0); h=hand(scale=1.25); c=cam(33,2.0); HX,HY,HA,HB,HZR=[float(x) for x in os.environ.get('H12','2.6,4.2,.55,0,-.75').split(',')]
    L=[light('AREA',(-4,-5,4.5),330,(1,.84,.62),1.3,look=(0,-.5,1.2)),light('AREA',(4.5,-2,3.5),330,(.75,.90,1),1.5,look=(0,-.5,1.2)),light('AREA',(0,6,4),560,(1,.78,.46),1.6,look=(0,0,1.4))]; L0=[l.data.energy for l in L]; RB=glow('POINT',(0,1.6,1.5),14,(1,.06,.03),.4)
    for f in range(-1,N+2):
        t=f/FPS; d=float(ss(.35,1.25,t)); u=t/E; look=float(ss(.50,.72,t)); key(B,f,(0,.2,1.66+.03*math.sin(t*11)-.10*look+.02*look*math.sin(t*61)),eul=(.04+.30*look,.03*math.sin(t*7),.20*look*math.sin(max(t-.6,0)*8))); m.wing(f,.16+.5*float(ss(1.5,2.1,t)),.10+.45*float(ss(1.5,2.1,t))*math.sin(f*2.4)); keyv(bg,'inputs[1].default_value',f,1) if False else None
        bg.inputs[1].default_value=.95*(1-.72*d); bg.inputs[1].keyframe_insert('default_value',frame=f)
        for l,e in zip(L,L0): keyv(l.data,'energy',f,e*(1-(.80 if l is not L[2] else .55)*d))
        a=lerp(.55,-.12,float(ss(0,1,u))); D_=kf(t,(0,3.5),(.6,3.2),(E,2.5)); fc=np.array([0,-.55,1.52]); cp=fc+np.array([math.sin(a)*D_,-math.cos(a)*D_,kf(t,(0,.10),(E,-.42))]); lk=fc+np.array([.02,.2,kf(t,(0,.0),(1.2,.42),(E,.36))]); sh=shk(t,.012+.035*float(ss(.8,E,t)),12); key(c,f,cp+sh,lk+sh*.5,roll=kf(t,(0,.12),(E,-.05)),up=(0,0,1)); keyv(c.data.dof,'focus_distance',f,D_-.25+kf(t,(0,0),(E,.05))); hz=kf(t,(0,15.),(.35,13.5),(1.35,7.6),(E,5.0)); key(h,f,(HX,HY,hz),eul=(HA-.10*float(ss(.4,E,t)),.05*math.sin(t*3)+HB,HZR),scale=1.25)
    ft=FEET+np.array([0,.2,0.])
    def upd(f): s.frame_set(f); m.legs(ft)
    return upd
if __name__=='__main__': run('p12',build)
