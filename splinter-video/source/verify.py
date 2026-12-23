import subprocess,sys,numpy as np,cv2,json,soundfile as sf,pyloudnorm as pyln,imageio_ffmpeg
from scipy.signal import resample_poly
V='out/splinter_vs_your_body_realistic.mp4'; FF=imageio_ffmpeg.get_ffmpeg_exe(); mode=sys.argv[1]
if mode=='info':
    r=subprocess.run([FF,'-i',V],capture_output=True,text=True).stderr; print('\n'.join(l.strip() for l in r.splitlines() if 'Duration' in l or 'Stream' in l))
if mode=='video':
    raw=subprocess.Popen([FF,'-loglevel','error','-i',V,'-vf','scale=180:320,format=gray','-f','rawvideo','-'],stdout=subprocess.PIPE).stdout.read(); F=np.frombuffer(raw,np.uint8).reshape(-1,320,180).astype(np.float32); d=np.r_[0,np.abs(np.diff(F,axis=0)).mean((1,2))]
    print('frames',len(F),'=',round(len(F)/30,3),'s')
    for c in (2.03,4.70,7.83,10.63,13.07,17.30,20.23,22.07): 
        i=max(range(round(c*30)-4,round(c*30)+5),key=lambda j:d[j]); print(f'cut wanted {c:5.2f} found {i/30:5.2f}', 'OK' if abs(i/30-c)<.034 else 'OFF')
if mode=='audio':
    subprocess.run([FF,'-y','-loglevel','error','-i',V,'-ar','48000','aud/final.wav']); x,sr=sf.read('aud/final.wav'); print('audio',len(x)/sr,'s LUFS',round(pyln.Meter(sr).integrated_loudness(x),2),'true peak',round(20*np.log10(np.abs(resample_poly(x,4,1,axis=0)).max()),2),'dB')
