"""Build the V6 stone bridge from the same profile used for traversal."""
import math
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[2]/'YC-012A/tools'))
from glb import GLB

source=(root/'StoneArch.lua').read_text(encoding='utf8')
config={k:float(v) for k,v in re.findall(r'(\w+)=(-?\d+(?:\.\d+)?)',source.split('A.half')[0])}
x,z,dx,dz,width,deck_rise,opening,soffit_rise=(config[k] for k in
    ['x','z','dx','dz','width','deckRise','opening','soffitRise'])
half=math.hypot(dx,dz)
ux,uz=dx/half,dz/half
def world(s,h,t):
    return np.array([x+s*ux-t*uz,h,z+s*uz+t*ux])
def deck(s):
    return deck_rise*max(0,1-(s/half)**2)
def soffit(s):
    return soffit_rise*math.sqrt(max(0,1-(s/opening)**2))

colors=['5e645b','7a7b6c','8c8d7e','9b9b87','aaa996','a6aa9b',
        'b6b6a5','bcbaab','c5c3b2','d2cebb','64695e','858978']
pos,norm,uv=[],[],[]
def quad(a,b,c,d,color):
    pts=[world(*p) for p in (a,b,c,d)]
    face=np.cross(pts[1]-pts[0],pts[2]-pts[0])
    length=np.linalg.norm(face)
    if length<1e-9:
        return
    face=face/length
    for i in (0,1,2,0,2,3):
        pos.append(pts[i]);norm.append(face);uv.append([(color+.5)/len(colors),.5])

def box(s,t,h,ds,dt,dh,color):
    a,b=s-ds/2,s+ds/2
    j,k=t-dt/2,t+dt/2
    lo,hi=h-dh/2,h+dh/2
    quad((a,hi,j),(a,hi,k),(b,hi,k),(b,hi,j),color)
    quad((a,lo,j),(b,lo,j),(b,lo,k),(a,lo,k),color)
    quad((a,lo,j),(a,hi,j),(b,hi,j),(b,lo,j),color)
    quad((b,lo,k),(b,hi,k),(a,hi,k),(a,lo,k),color)
    quad((a,lo,k),(a,hi,k),(a,hi,j),(a,lo,j),color)
    quad((b,lo,j),(b,hi,j),(b,hi,k),(b,lo,k),color)

edge=width*.5
# The underside is an open single span, joined to solid end abutments.
rings=list(np.linspace(-half,-opening,14)) + [opening*math.sin(theta) for theta in np.linspace(-math.pi/2,math.pi/2,59)[1:]]+list(np.linspace(opening,half,14)[1:])
for i,(a,b) in enumerate(zip(rings,rings[1:])):
    da,db=deck(a),deck(b)
    arc=abs((a+b)/2)<opening
    la,lb=(soffit(a),soffit(b)) if arc else (-.72,-.72)
    quad((a,la,edge),(b,lb,edge),(b,lb,-edge),(a,la,-edge),2 if arc else 0)
    for t in (-edge,edge):
        sign=1 if t>0 else -1
        sequence=[(a,la,t),(b,lb,t),(b,db,t),(a,da,t)]
        if sign<0:sequence.reverse()
        quad(*sequence,2+i%3)
        if arc:
            band=t+.008*sign
            sequence=[(a,la,band),(b,lb,band),(b,min(db-.025,lb+.24),band),(a,min(da-.025,la+.24),band)]
            if sign<0:sequence.reverse()
            quad(*sequence,6+i%3)
        for offset in (.085,.20):
            band=t+.008*sign
            sequence=[(a,max(la,da-offset),band),(b,max(lb,db-offset),band),(b,max(lb,db-offset+.045),band),(a,max(la,da-offset+.045),band)]
            if sign<0:sequence.reverse()
            quad(*sequence,1 if offset>.1 else 8)
    quad((a,da,-edge),(a,da,edge),(b,db,edge),(b,db,-edge),4)
for i in (-1,1):
    s=opening*i
    quad((s,-.72,-edge),(s,-.72,edge),(s,0,edge),(s,0,-edge),2)

# Low rounded posts, narrow stone coping and distinctly jointed paving.
for i,(a,b) in enumerate(zip(rings,rings[1:])):
    for j in range(7):
        d=width/7
        t=-edge+d*j+.018
        a0,b0=a+.007,b-.007
        quad((a0,deck(a0)+.008,t),(a0,deck(a0)+.008,t+d-.036),
             (b0,deck(b0)+.008,t+d-.036),(b0,deck(b0)+.008,t),5+(i*7+j*13)%5)
    for t in (-edge+.105,edge-.105):
        for h in (.17,.37):
            quad((a,deck(a)+h,t-.07),(a,deck(a)+h,t+.07),(b,deck(b)+h,t+.07),(b,deck(b)+h,t-.07),8)
            quad((a,deck(a)+h-.065,t-.07),(a,deck(a)+h,t-.07),(b,deck(b)+h,t-.07),(b,deck(b)+h-.065,t-.07),3)
            quad((b,deck(b)+h-.065,t+.07),(b,deck(b)+h,t+.07),(a,deck(a)+h,t+.07),(a,deck(a)+h-.065,t+.07),4)
for s in np.linspace(-half+.07,half-.07,23):
    for t in (-edge+.105,edge-.105):
        h=deck(s)
        box(s,t,h+.26,.16,.19,.53,7)
        box(s,t,h+.555,.24,.24,.105,9)
        box(s,t,h+.625,.16,.16,.046,8)

out=GLB()
out.texture(Image.fromarray(np.array([[list(bytes.fromhex(c)) for c in colors]],dtype=np.uint8)))
out.d['nodes']=[{'mesh':0}]
out.d['meshes']=[{'primitives':[{'attributes':{'POSITION':out.acc(pos,'VEC3'),
    'NORMAL':out.acc(norm,'VEC3'),'TEXCOORD_0':out.acc(uv,'VEC2')},'material':0}]}]
out.save(root/'quality_models/main-stone-arch-b2.glb')
print('Stone arch',len(pos)//3,'triangles',round(half*2,3),'H')
