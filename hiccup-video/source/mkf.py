"""sculpts every face of this episode once (kept as files): shut, scream, puffed cheeks, and the steps of the yawn"""
import sys,os
from w import *
import nose,head2
B=((-5.4,-2.0,-7.6),(5.4,5.6,6.6));
J=dict(face0_v4=dict(res=.055),face_scream_v7=dict(flare=1.0,open_=2.0,puff=.1,flush=.18,res=.06),puffA=dict(puff=1.5,res=.055),puffD=dict(puff=1.85,res=.055),yw1=dict(open_=.55,flare=.35,res=.06),yw2=dict(open_=1.1,flare=.6,res=.06),yw3=dict(open_=1.6,flare=.8,res=.06),yw4=dict(open_=2.6,flare=1.1,res=.06))
BX=dict(puffD=((-7.2,-3.4,-7.6),(7.2,5.6,6.6)))
if __name__=="__main__":
  for k in (sys.argv[1:] or J): nose.make(box=BX.get(k,B),cache=f'{HERE}/tex/{k}.npz',hairs=False,name=k,**J[k]); print(k,flush=True)
