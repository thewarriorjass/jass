import numpy as np, soundfile as sf, sys, onnxruntime as ort
from kokoro_onnx import Kokoro
from skimage.util import view_as_windows
so=ort.SessionOptions(); so.intra_op_num_threads=1
k=Kokoro.from_session(ort.InferenceSession('tts/k/kokoro-v1.0.onnx',so),'tts/k/voices-v1.0.bin')
L=["You never pulled out that splinter.","So your body goes to war. Let's watch.","First, blood rushes in. That's the red, puffy part.","Then the army arrives. White blood cells!","They eat every germ that came in with it.","But wood? Too big to eat. Fallen soldiers pile up. That's pus.","Pus and new skin push it up... and out!","Next trip: inside a sneeze. Subscribe so you don't miss it."]
def trim(x,sr=24000,full=False):
    e=np.sqrt(np.convolve(x**2,np.ones(240)/240,'same')); i=np.where(e>.012)[0]; lo,hi=max(i[0]-240,0),i[-1]+720
    if not full: return x[lo:hi]
    p=min(lo,1700); return x[lo-p:hi+1400],p   # keeps the soft consonant before the loud part and the natural tail
def f0(x,sr=24000):
    o=[]
    for s in range(0,len(x)-1200,600):
        w=x[s:s+1200]*np.hanning(1200)
        if np.sqrt((w**2).mean())<.03: continue
        a=np.correlate(w,w,'full')[1199:]; q=a[120:400]; j=q.argmax()+120
        if a[j]>.45*a[0]: o.append(sr/j)
    return np.median(o) if o else 0
if __name__=='__main__':
    print([v for v in k.get_voices() if v[1]=='m' and v[0] in 'ab'])
    for v in sys.argv[2:]:
        out=[]
        for n,l in enumerate(L):
            x,sr=k.create(l,voice=v,speed=float(sys.argv[1]),lang='en-gb' if v[0]=='b' else 'en-us'); x=trim(x); sf.write(f'vo/{v}_{n+1}.wav',x,sr); out.append((round(len(x)/sr,2)))
        x=np.concatenate([sf.read(f'vo/{v}_{n}.wav')[0] for n in range(1,9)]); print(v,out,'f0',round(f0(x)),flush=True)
