import sys,json,math
from pathlib import Path
import numpy as np
repo,audit,body,source=map(Path,sys.argv[1:5])
original=sys.argv; sys.argv=['audit',str(repo),str(body/'native/character.glb'),str(body/'assembly/character.glb'),str(body/'UNUSED.json')]
content=audit.read_text(encoding='utf-8-sig');ctx={};exec(content[:content.index('# Positive controls')],ctx);sys.argv=original
names,bones,packed,sk,joint,c,a,rad,sat=(ctx[k] for k in ['names','bones','packed','sk','joint','c','a','rad','sat'])
ts=np.linspace(0,1,481);curve=packed.curves('CrossArms');mat=np.array([[w[k] for k in sk['joints']] for t in ts for w in [packed.world(curve,t)]])[:,joint]
center=np.einsum('ftij,tj->fti',mat[:,:,:3,:3],c)+mat[:,:,:3,3];axes=mat[:,:,:3,:3]@a
parts={n['name']:n for n in json.loads(source.read_bytes())['elements']}
sel=[i for i,n in enumerate(bones) if n.startswith(('Forearm','UpperArm','Hand'))]
C=center[:,sel];A=axes[:,sel];R=rad[sel];extent=np.einsum('ftij,tj->fti',abs(A),R)
for lname in ('chest side panel R','chest side panel L'):
 i=next(i for i,n in enumerate(names) if n.endswith('/'+lname));d=parts[lname];l,h=np.array(d['from']),np.array(d['to']);mid=(l+h)*.5
 for lo,hi in [(18.67,19.7),(19.7,20.8),(20.8,21.90)]:
  for sh in np.arange(0,1.0,.025):
   l1=l.copy();h1=h.copy();l1[1],h1[1]=lo,hi
   if lname.endswith(' R'):h1[0]-=sh
   else:l1[0]+=sh
   r=(h1-l1)/32
   cc=center[:,i]+axes[:,i]@((l1+h1-2*mid)/32);ext=abs(axes[:,i])@r;dx=C-cc[:,None]
   hit=(abs(dx)<=extent+ext[:,None]+.001).all(axis=2);j,k=np.where(hit)
   gap=1000 if len(j)==0 else float(sat(dx[j,k],axes[j,i],A[j,k],r,R[k]).min()*16)
   if gap>.014:break
  print(lname,lo,hi,round(sh,3),round(gap,5))
