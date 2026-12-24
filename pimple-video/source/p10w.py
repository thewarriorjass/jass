"""Wide squeeze for the 16:9 thumbnail: the pimple on the right, both fingers, room for words on the left."""
import os
from w2 import *
import p10
N=76
def build(s):
    upd=p10.build(s); sx=float(os.environ.get('SX','.20')); s.camera.data.sensor_fit='VERTICAL'; s.camera.data.shift_x=-sx; return upd
if __name__=='__main__': run('p10w',build,w=1280,h=720)
