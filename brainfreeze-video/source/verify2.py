import subprocess,sys,numpy as np,soundfile as sf,pyloudnorm as pyln,imageio_ffmpeg,tl
from scipy.signal import resample_poly
V=sys.argv[1]; FF=imageio_ffmpeg.get_ffmpeg_exe()
r=subprocess.run([FF,'-i',V],capture_output=True,text=True).stderr; print('\n'.join(l.strip() for l in r.splitlines() if 'Duration' in l or 'Stream' in l))
raw=subprocess.run([FF,'-loglevel','error','-i',V,'-vf','scale=180:320,format=gray','-f','rawvideo','-'],stdout=subprocess.PIPE).stdout; F=np.frombuffer(raw,np.uint8).reshape(-1,320,180).astype(np.float32); d=np.r_[0,np.abs(np.diff(F,axis=0)).mean((1,2))]
print('frames',len(F),'=',round(len(F)/30,3),'s; average movement per frame',d.mean().round(2),'; near-still frames',np.where(d[1:]<.35)[0].tolist(),'; near-white',np.where(F.mean((1,2))>235)[0].tolist(),'; near-black',np.where(F.mean((1,2))<8)[0].tolist())
for k,c in tl.ST.items():
    if c<=0: continue
    i=max(range(round(c*30)-4,round(c*30)+5),key=lambda j:d[j]); print(f'{k} {c:.2f}->{i/30:.2f}','OK' if abs(i/30-c)<.05 else 'soft',end='; ')
print(); print('loop: last vs first frame difference',np.abs(F[-1]-F[0]).mean().round(1))
subprocess.run([FF,'-y','-loglevel','error','-i',V,'-ar','48000','aud/final_check.wav']); x,sr=sf.read('aud/final_check.wav'); print('audio',len(x)/sr,'s LUFS',round(pyln.Meter(sr).integrated_loudness(x),2),'true peak',round(20*np.log10(np.abs(resample_poly(x,4,1,axis=0)).max()),2),'dB')
