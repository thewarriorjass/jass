"""Thumbnails built from the video's own layers: thumb_vertical (1080x1920) and thumb_wide (1920x1080 -> 1280x720)."""
import sys,numpy as np,cv2,shots,hud
from core import *
shots.load()
def save(img,p,size,q=93):
    o=(np.clip(cv2.resize(img,size,interpolation=cv2.INTER_AREA) if size!=(img.shape[1],img.shape[0]) else img,0,1)*255+.5).astype(np.uint8)[...,::-1]; cv2.imwrite(p,o,[cv2.IMWRITE_JPEG_QUALITY,q])
def punch(img,sat=1.08,con=1.16,gain=.93):
    L=img.mean(-1,keepdims=True); x=L+(img-L)*sat; x=np.clip((x*gain-.40)*con+.40,0,None); return np.where(x>.72,.72+.28*np.tanh((x-.72)/.34),x)
def glow(img,x,y,sx,sy,col,k):
    h,w=img.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); img+=(np.exp(-(((xx-x)/sx)**2+((yy-y)/sy)**2))*k)[...,None]*np.array(col,np.float32)
base=shots.frame(20,ui=False)      # finger with the splinter, calm part of the heartbeat
# ---------------- vertical cover
v=punch(cv2.warpAffine(base,np.float32([[1.06,0,-32],[0,1.06,-28]]),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)); glow(v,560,1330,300,210,(1,.10,.05),.09)
yy=np.arange(1920,dtype=np.float32)[:,None,None]; v*=1-.55*(1-ss(250,820,yy)); hud.paste(v,hud.text(("YOU LEFT","*IT IN?!*"),232,stroke=.085,lead=1.12),540,465,1,1,2.5)
save(v,'out/thumbnail_vertical.jpg',(1080,1920))
# ---------------- wide
W2,H2=1920,1080; yy,xx=np.mgrid[0:H2,0:W2].astype(np.float32)
f=punch(cv2.warpAffine(base,np.float32([[1.12,0,-120],[0,1.12,-900]]),(W2,H2),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)); glow(f,470,620,300,210,(1,.10,.05),.10)
b=shots.A['blue']; k=1010/b.shape[1]; B=punch(cv2.warpAffine(b,np.float32([[k,0,W2-1010],[0,k,H2-b.shape[0]*k+150]]),(W2,H2),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)*1.15,1.1,1.1)
B*=.42+.58*ss(330,560,yy)[...,None]
line=lambda y:1120-.26*y; d=(xx-line(yy))*.967; m=ss(-1.5,1.5,d)[...,None]; w=f*(1-m)+B*m
e=np.exp(-(d/5)**2)+.40*np.exp(-np.abs(d)/26); w+=e[...,None]*np.where(d[...,None]<0,np.array([1,.55,.38],np.float32),np.array([.6,.85,1],np.float32))
save(w,'out/_wide_bg.jpg',(1920,1080)); 
hud.paste(w,hud.text(("YOU LEFT","*IT IN?!*"),226,stroke=.085,lead=1.12),1400,285,1,1,2.5)
save(w,'out/thumbnail_wide.jpg',(1280,720),94)
s=np.zeros((960,1900,3),np.float32); a=cv2.resize(v,(540,960),interpolation=cv2.INTER_AREA); s[:,:540]=a; s[:720,560:1840]=cv2.resize(w,(1280,720),interpolation=cv2.INTER_AREA); s[740:740+95,560:560+168]=cv2.resize(w,(168,95),interpolation=cv2.INTER_AREA); s[740:740+213,760:880]=cv2.resize(v,(120,213),interpolation=cv2.INTER_AREA); save(s,'z.jpg',(1900,960))
