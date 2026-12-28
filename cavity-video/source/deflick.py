"""Brightness of every frame of the fast ride (finished frames, else drafts) -> deflick.json: a gain per frame that keeps the picture steady while the folds rush past"""
import glob,json,os,cv2,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); O={}
for d,a,b in (('g6',0,230),):
    F=sorted(glob.glob(f'{HERE}/fin/{d}/0*.png')+glob.glob(f'{HERE}/an/{d}/0*.png'),key=lambda f:(int(f[-8:-4]),'/fin/' not in f)); T={}
    for f in F:
        n=int(f[-8:-4])
        if a<=n<b and n not in T: s=cv2.resize(cv2.imread(f),(36,64),interpolation=cv2.INTER_AREA)[...,::-1]/255.; T[n]=float((s**2.2@[.2126,.7152,.0722]).mean())
    x=np.arange(a,b); y=np.interp(x,sorted(T),[T[k] for k in sorted(T)]); w=np.hanning(27); p=np.pad(np.log(y),13,mode='edge'); sm=np.convolve(p,w/w.sum(),'valid'); O[d]=dict(a=a,g=[round(float(v),3) for v in np.clip(np.exp(sm)/y,.62,1.5)]); print(d,len(T),'gain',min(O[d]['g']),max(O[d]['g']))
json.dump(O,open(f'{HERE}/deflick.json','w'))
