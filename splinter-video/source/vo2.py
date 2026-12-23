"""Narration: one file per sentence, Kokoro voice am_onyx. (name, text, start, latest end, speed)"""
import sys; sys.argv=['x','1']
from vo1 import *
P=[("1","You never pulled out that splinter.",.12,1.99,1.0),
("2a","So your body goes to war.",2.10,3.50,1.0),("2b","Let's watch.",3.58,4.62,.92),
("3a","First, blood rushes in.",4.76,6.18,1.0),("3b","That's the red, puffy part.",6.22,7.78,.95),
("4a","Then the army arrives.",7.90,9.24,1.0),("4b","White blood cells!",9.28,10.56,.92),
("5","They eat every germ that came in with it.",10.70,13.00,.95),
("6a","But wood?",13.09,13.72,1.0),("6b","Too big to eat.",13.72,14.63,1.0),("6c","Fallen soldiers pile up.",14.64,16.20,1.0),("6d","That's pus.",16.26,17.2,.92),
("7a","Pus and new skin push it up...",17.36,18.94,1.0),("7b","and out!",19.0,19.9,.9),
("8a","Next trip: inside a sneeze.",20.30,22.02,.95),("8b","Subscribe so you don't miss it.",22.10,23.9,.95)]
VOICE=k.get_voice_style('am_onyx')*.6+k.get_voice_style('am_adam')*.4
if __name__=='__main__':
    import json; PRE={}
    for n,l,a,b,s in P:
        for _ in range(4):
            x,sr=k.create(l,voice=VOICE,speed=s,lang='en-us'); r=x; x=trim(x); d=len(x)/sr
            if d<=b-a: break
            s*=d/(b-a-.02)
        y,p=trim(r,full=True); sf.write(f'vo/{n}.wav',y,sr); PRE[n]=p/sr; print(n,round(d,2),'slot',round(b-a,2),'OK' if d<=b-a else 'LONG','speed',round(s,2),'end',round(a+d,2),'f0',round(f0(x)))
    json.dump(PRE,open('vo/pre.json','w'))
