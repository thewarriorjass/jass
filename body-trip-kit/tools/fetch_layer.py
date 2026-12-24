import json,sys,urllib.request,tarfile
repo,dig,pat,outdir=sys.argv[1:5]
tok=json.load(urllib.request.urlopen(f"https://auth.docker.io/token?service=registry.docker.io&scope=repository:{repo}:pull"))["token"]
r=urllib.request.urlopen(urllib.request.Request(f"https://registry-1.docker.io/v2/{repo}/blobs/{dig}",headers={"Authorization":"Bearer "+tok}))
import re,os
big=[]
with tarfile.open(fileobj=r,mode="r|gz") as t:
    for m in t:
        if m.isfile() and m.size>8e6: print(round(m.size/1e6),"MB",m.name,flush=True)
        if m.isfile() and re.search(pat,m.name):
            p=os.path.join(outdir,re.sub(r"[^A-Za-z0-9._-]","_",m.name)); open(p,"wb").write(t.extractfile(m).read()); print("SAVED",p,m.size,flush=True)
