"""Only needed to make NEW references (needs the Kokoro model and vo1.py, which the installer does not fetch). Reference performances in the Splinter narrator's own voice (Kokoro, 60% am_onyx + 40% am_adam: synthetic, not a real person), acted with more pitch movement."""
import sys; sys.path.insert(0,'.'); sys.argv=['x','1']
from vo1 import k,sf,np
import parselmouth; from parselmouth.praat import call
g=k.get_voice_style; V=g('am_onyx')*.6+g('am_adam')*.4
P=["Whoa, hold on tight!","This is about to get WILD!","You are NOT going to believe what happens next!","Ready? Here we GO!","Three! Two! One! BOOM!","Oh man, that was INSANE!"]
def act(x,sr,lift,wide,sp=1.):
    s=parselmouth.Sound(x.astype(float),sr); m=call(s,'To Manipulation',.01,60,320); p=call(m,'Extract pitch tier'); md=call(s.to_pitch(None,60,320),'Get quantile',0,0,.5,'Hertz')
    n=call(p,'Get number of points'); T=[(call(p,'Get time from index',i),call(p,'Get value at index',i)) for i in range(1,n+1)]; call(p,'Remove points between',0,s.duration)
    for t,f in T: call(p,'Add point',t,md*2**(lift/12)*(f/md)**wide)
    call([p,m],'Replace pitch tier'); y=call(m,'Get resynthesis (overlap-add)').values[0]; return y
gap=np.zeros(int(.16*24000))
for n,lift,wide,sp in (('plain',0,1.,1.08),('act1',2.,1.9,1.10),('act2',3.5,2.3,1.12)):
    o=[]
    for l in P:
        x,sr=k.create(l,voice=V,speed=sp,lang='en-us'); e=np.where(np.abs(x)>.01)[0]; x=x[max(0,e[0]-200):e[-1]+600]; o+=[act(x,sr,lift,wide) if wide!=1 else x,gap]
    y=np.concatenate(o); y=y/np.abs(y).max()*.89; sf.write(f'pz/ref_{n}.wav',y,sr); print(n,round(len(y)/sr,2))
