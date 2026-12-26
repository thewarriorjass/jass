"""flash check of a stretch of the film straight from the compositor: fltest.py <first> <last>"""
import sys,os,subprocess,numpy as np,cv2,comp6 as c,imageio_ffmpeg
a,b=int(sys.argv[1]),int(sys.argv[2]); p=f'out/fl_{a}.mp4'; F=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','216x384','-r','30','-i','-','-crf','12',p],stdin=subprocess.PIPE)
for i in range(a,b): F.stdin.write(cv2.resize((np.clip(c.frame(i),0,1)*255).astype(np.uint8),(216,384),interpolation=cv2.INTER_AREA).tobytes())
F.stdin.close(); F.wait(); print('start',a/30); subprocess.run([sys.executable,'flash.py',p])
