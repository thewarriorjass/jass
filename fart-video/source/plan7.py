"""Timing for episode 7 -> shots.json (frames per shot, and the cue times inside the scenes)"""
import json, os
HERE=os.path.dirname(os.path.abspath(__file__))
S=[('open','g1',0,69),('lift','g2',2,86),('beans','g3',0,58),('bugs','g4',0,123),('evil','g5',0,108),('ride','g6',0,228),('full','g2',202,72),('clench','g6',301,36),('blood','g7',0,84),('breath','g2',312,66),('hold','g2',402,80),('pip','g2',532,76),('burst','g6',541,15),('boom','g2',667,50),
   ('after','g2',762,100),('flap','g8',0,98),('who','g2',882,100),('fact','g2',1022,150),('next','g9',0,132)]
C=dict(OPN='.22',PUSH='.80,1.18,1.56,1.94,2.38',BLAND='.40',AVAL='1.25',BURP='1.86',EVIL='2.72',GO='1.50',CHK='3.10',OK='5.80',CLN='1.80',SLAM='.55',PUF='.50',HCUT='.43,1.22,1.95',PIP='.50',FALL='2.10',LOOK='.72',OOPS='1.62',TOOTS='.4,.8,1.2,1.6,3.95',DSHUT='4.42',DIVE='3.55')
if __name__=='__main__': json.dump(dict(shots=S,cue=C),open(HERE+'/shots.json','w')); print(sum(s[3] for s in S)/30)
