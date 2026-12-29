"""The hiccup counter: a little red machine with rolling number wheels and a bell on top. counter(v, t, kick, spin) -> premultiplied RGBA. v may be between two numbers: then the wheel is turning."""
import os, numpy as np, cv2
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import hud
W_, H_ = 330, 300; F_ = 3
@lru_cache(None)
def box():
    S=F_; im=Image.new('RGBA',(W_*S,H_*S),(0,0,0,0)); d=ImageDraw.Draw(im); R=lambda b,r,c: d.rounded_rectangle([x*S for x in b],r*S,fill=c)
    d.ellipse([125*S,14*S,205*S,94*S],fill=(255,196,20,255)); d.ellipse([140*S,24*S,172*S,50*S],fill=(255,240,160,255)); R((150,4,180,24),6,(250,250,250,255)); R((14,60,316,286),34,(20,4,8,255)); R((22,68,308,278),28,(226,20,38,255)); R((30,74,300,104),14,(255,86,86,255)); R((34,128,296,232),14,(16,10,16,255)); return np.asarray(im.resize((W_,H_),Image.LANCZOS),np.float32)/255
@lru_cache(None)
def dig(n,s=86): r=hud.text((str(n),),s,stroke=.0,shadow=.0,col=(22,14,22)) if 'col' in hud.text.__code__.co_varnames else hud.text((str(n),),s,stroke=.0,shadow=.0); a=np.asarray(r); return a
@lru_cache(None)
def strip():
    """white wheel, 0..9, 58 x 100 each"""
    from glob import glob
    S=3; im=Image.new('RGB',(58*S,1000*S),(248,244,236)); d=ImageDraw.Draw(im); f=hud.font(82*S) if hasattr(hud,'font') else ImageFont.truetype(hud.FONT,82*S)
    for i in range(10): d.text((29*S,(i*100+50)*S),str(i),font=f,fill=(20,12,22),anchor='mm')
    return np.asarray(im.resize((58,1000),Image.LANCZOS),np.float32)/255
@lru_cache(None)
def lab():
    S=3; im=Image.new('L',(260*S,40*S)); d=ImageDraw.Draw(im); f=hud.font(32*S) if hasattr(hud,'font') else ImageFont.truetype(hud.FONT,32*S); d.text((130*S,20*S),'HIC COUNT',font=f,fill=255,anchor='mm'); return np.asarray(im.resize((260,40),Image.LANCZOS),np.float32)/255
def counter(v, t, kick=0., spin=0.):
    o=box().copy(); st=strip()
    for i in range(4):
        p=10**(3-i); x=v/p; u=x%10 if i==3 or spin else np.floor(x)%10+max(0,(v%p)-(p-1))*(p>1); y=(u*100)%1000; idx=(np.arange(100)+int(y))%1000; w=st[idx].copy(); sh=1-.62*np.abs(np.linspace(-1,1,100))**3; w=w*sh[:,None,None]; x0=40+i*64; o[130:230,x0:x0+58,:3]=w; o[130:230,x0:x0+58,3]=1
    L=lab()[...,None]; y=238; o[y:y+40,35:295,:3]=o[y:y+40,35:295,:3]*(1-L)+L*np.array([1.,.95,.8]); g=np.clip(kick,0,1)*.5; o[...,:3]=np.clip(o[...,:3]+g*o[...,3:]*np.array([1.,.8,.4]),0,1.4); o[...,:3]*=o[...,3:]; return o
