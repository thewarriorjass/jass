"""Trim, speed up and place the chosen takes; derive captions and picture cues from the spoken words.
run from S: venv/bin/python bz/pickvo.py  (choices in bz/choice.json)"""
import json,os,sys,subprocess,numpy as np,soundfile as sf,imageio_ffmpeg
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0,HERE)
from scipy.signal import resample_poly
import tl; ST=tl.ST; SC=json.load(open('scores2.json')); CH=json.load(open('choice.json')); FF=imageio_ffmpeg.get_ffmpeg_exe(); os.makedirs('vox',exist_ok=True)
vo=[];caps=[];words=[]
for c in CH:
    n=c['take']; x,sr=sf.read(f'takes/{n}.wav'); x=resample_poly(x,2,1); sr*=2; h=int(.005*sr); e=np.sqrt(np.convolve(x**2,np.ones(2*h)/(2*h),'same')); th=e.max()*.025; W=SC[n]['words']
    a=c.get('a'); b=c.get('b'); i=np.where(e>th)[0]; a=max(0,i[0]/sr-.02) if a is None else a; b=min(len(x)/sr,i[-1]/sr+.05) if b is None else b
    y=x[int(a*sr):int(b*sr)]; gap=c.get('gap',.16)   # shorten long pauses inside the line
    ee=np.sqrt(np.convolve(y**2,np.ones(2*h)/(2*h),'same'))>th*1.3; keep=np.ones(len(y),bool); j=0; cuts=[]
    while j<len(y):
        if not ee[j]:
            k=j
            while k<len(y) and not ee[k]: k+=1
            if (k-j)/sr>gap and j>0 and k<len(y): p=j+int(gap*.5*sr); q=k-int(gap*.5*sr); keep[p:q]=False; cuts.append((p/sr,q/sr))
            j=k
        else: j+=1
    z=np.concatenate([y[:0]]+[seg for seg in np.split(y,np.where(np.diff(keep.astype(int))!=0)[0]+1) if True]) if not cuts else None
    if cuts:
        z=[];p0=0; f=int(.004*sr)
        for p,q in cuts: s=y[int(p0*sr):int(p*sr)].copy(); s[-f:]*=np.linspace(1,0,f); s[:f]*=np.linspace(0,1,f) if p0 else 1; z.append(s); p0=q
        s=y[int(p0*sr):].copy(); s[:f]*=np.linspace(0,1,f); z.append(s); z=np.concatenate(z)
    else: z=y
    sp=c.get('speed',1.); sf.write(f"vox/_{c['id']}.wav",z,sr); flt=f"atempo={sp}" if not c.get('semi') else f"asetrate={int(sr*2**(c['semi']/12))},aresample={sr},atempo={sp/2**(c['semi']/12):.4f}"
    subprocess.run([FF,'-y','-loglevel','error','-i',f"vox/_{c['id']}.wav",'-af',flt,'-ar','48000',f"vox/{c['id']}.wav"],check=True); d=sf.info(f"vox/{c['id']}.wav").duration
    def tm(t): t=t-a; return (t-sum(max(0,min(t,q)-p) for p,q in cuts if t>p))/sp
    c.setdefault('t',0.); t0=c['t'] if not isinstance(c['t'],str) else ST[c['t'].split('+')[0].split('-')[0]]+(float(c['t'].split('+')[1]) if '+' in c['t'] else -float(c['t'].split('-')[1]) if '-' in c['t'] else 0)
    if 'on' in c: k,target=c['on']; w=[w for w in W if w[0].lower().strip('.,!?:').startswith(k)][0]; t0=(tl.HIT[target] if target in tl.HIT else ST[target])-tm(w[1])+c.get('off',0)
    ws=[(w[0],round(t0+max(0,tm(w[1])),2),round(t0+tm(w[2]),2)) for w in W if w[2]>a and w[1]<b]; words.append((c['id'],ws)); o=dict(id=c['id'],file=f"{c['id']}.wav",t=round(t0,3),d=round(d,2)); o.update({k:c[k] for k in ('db','hall','mega','pan') if k in c}); vo.append(o); print(f"{c['id']:6s}{t0:6.2f}-{t0+d:6.2f}",' '.join(f'{w}@{p}' for w,p,_ in ws))
json.dump(vo,open('vo.json','w'),indent=0); json.dump(words,open('words.json','w'))
