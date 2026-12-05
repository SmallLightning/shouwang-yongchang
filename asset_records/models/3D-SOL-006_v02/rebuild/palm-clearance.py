import sys,json
from pathlib import Path
p=Path(sys.argv.pop(1));raw=p.read_text(encoding='utf-8');part=raw[:raw.index('results={}')]
ns={};exec(part,ns)
import numpy as np
N,P,j,ib,sat,bs,ci,ax,ha,z,bin=(ns[k] for k in ('names','P','J','IB','sat','bones','cent','axis','half','jb','bidx'))
w=P.world(P.curves('SupportArmDraft'),.65)
def one(s):
 i=N.index(s);m=w[j[bin[i]]];return (m[:3,:3]@ci[i]+m[:3,3],m[:3,:3]@ax[i],ha[i])
a,A,h=one('HandR/palm');b,B,g=one('ForearmL/simple dark wrist wrap L');axes=[*A.T,*B.T,*[np.cross(x,y) for x in A.T for y in B.T]]
opts=[]
for x in axes:
 if np.linalg.norm(x)<1e-6:continue
 x/=np.linalg.norm(x);x=x if (a-b)@x>0 else -x
 gap=(a-b)@x-abs(x@A)@h-abs(x@B)@g
 opts.append((gap*16,x.round(3).tolist()))
print(sorted(opts,reverse=True)[:5])
print('centers',a*16,b*16)
