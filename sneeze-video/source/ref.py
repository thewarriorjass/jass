# reference performances (synthetic voices only) that set the narrator's timbre and energy
import sys; sys.path.insert(0,'.'); sys.argv=['x','1']
from vo1 import k,sf,np
T="Whoa, hold on tight! This is about to get wild! You are not going to believe what happens next. Ready? Here we go! Three, two, one... Boom! That was insane!"
g=k.get_voice_style
for n,st,sp in (('deep',g('am_onyx')*.5+g('am_fenrir')*.5,1.12),('hype',g('am_fenrir')*.6+g('am_puck')*.4,1.15),('mix',g('am_onyx')*.35+g('am_michael')*.3+g('am_puck')*.35,1.15)):
    x,sr=k.create(T,voice=st,speed=sp,lang='en-us'); sf.write(f'sz/ref_{n}.wav',x,sr); print(n,len(x)/sr)
