"""Count strong brightness and red flashes per second in a video (WCAG style: 10% swings, more than 3 per second is risky)."""
import sys,subprocess,numpy as np,imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe(); raw=subprocess.run([FF,'-loglevel','error','-i',sys.argv[1],'-vf','scale=36:64:flags=area,format=rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE).stdout; F=np.frombuffer(raw,np.uint8).reshape(-1,64,36,3)/255.; L=np.where(F<=.04045,F/12.92,((F+.055)/1.055)**2.4); Y=L@[.2126,.7152,.0722]; R=np.clip(L[...,0]-L[...,1]-L[...,2],0,1)*320/255
def flashes(S,th,dark=None):
    """per pixel-block opposing transitions, needs 25% of the area moving together"""
    n=len(S); ext=S[0].copy(); d=np.zeros(S[0].shape); ev=[]
    for i in range(1,n):
        up=(S[i]-ext>=th)&((ext<.8) if dark else True); dn=(ext-S[i]>=th)&((S[i]<.8) if dark else True)
        flipu=up&(d<=0); flipd=dn&(d>=0)
        if flipu.mean()>.25: ev.append((i,1))
        if flipd.mean()>.25: ev.append((i,-1))
        d=np.where(flipu,1,np.where(flipd,-1,d)); ext=np.where(up|dn,S[i],np.where(d>0,np.maximum(ext,S[i]),np.where(d<0,np.minimum(ext,S[i]),ext)))
    return ev
for n,S,th,dk in (('brightness',Y,.10,True),('red',R,.20,None)):
    ev=flashes(S,th,dk); c=np.zeros(len(S)); 
    for i,_ in ev: c[i]+=1
    w=np.convolve(c,np.ones(30),'same')/2; print(n,'worst flashes in one second',w.max(),'at',round(float(w.argmax())/30,1),'s; seconds over 3:',sorted(set(np.round(np.where(w>3)[0]/30,0).astype(int).tolist())),'events at',[round(i/30,2) for i,_ in ev])
