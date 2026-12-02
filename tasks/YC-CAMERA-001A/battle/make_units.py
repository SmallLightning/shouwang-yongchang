"""Build single-primitive, palette-textured tactical proxies. Coordinates are Y-up."""
from pathlib import Path
import io
import json
import math
import struct
from PIL import Image

OUT=Path(__file__).resolve().parent/'models'
INK='343b3c'
CREAM='f4e7c3'
TEAMS=['40666d','395581','746235','665372']
ZONES=['927645','82734f','427f7f']
RED='9d483a'

def box(x,y,z,w,h,d,color,rotation=0,angle_y=0):
    return (x,y,z,w,h,d,color,math.radians(rotation),math.radians(angle_y))

def beam(x,z,ex,ez,y,w,color):
    return box((x+ex)/2,y,(z+ez)/2,w,.09,math.hypot(ex-x,ez-z),color,angle_y=math.degrees(math.atan2(ex-x,ez-z)))

def export(name,parts):
    positions,normals,uv=[],[],[]
    colors=list(dict.fromkeys(p[6] for p in parts))
    texture=Image.new('RGB',(len(colors),1))
    for i,c in enumerate(colors): texture.putpixel((i,0),tuple(bytes.fromhex(c)))
    stream=io.BytesIO();texture.save(stream,format='PNG')
    for x,y,z,w,h,d,color,rz,ry in parts:
        def rotate(a,b,c):
            u,v=a*math.cos(rz)-b*math.sin(rz),a*math.sin(rz)+b*math.cos(rz)
            return u*math.cos(ry)+c*math.sin(ry),v,-u*math.sin(ry)+c*math.cos(ry)
        for axis in range(3):
            for sign in (-1,1):
                corners=[]
                for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                    p=[0,0,0];p[axis]=sign;p[(axis+1)%3]=a;p[(axis+2)%3]=b
                    u,v,s=rotate(p[0]*w/2,p[1]*h/2,p[2]*d/2)
                    corners.append([u+x,v+y,s+z])
                n=[0,0,0];n[axis]=sign
                for i in ((0,1,2,0,2,3) if sign==1 else (0,2,1,0,3,2)):
                    positions.extend(corners[i]);normals.extend(rotate(*n));uv.extend([(colors.index(color)+.5)/len(colors),.5])
    data=bytearray();views=[]
    for vals in [positions,normals,uv]:
        part=struct.pack('<%df'%len(vals),*vals)
        views.append(dict(buffer=0,byteOffset=len(data),byteLength=len(part)));data.extend(part)
    image=stream.getvalue()
    views.append(dict(buffer=0,byteOffset=len(data),byteLength=len(image)));data.extend(image)
    count=len(positions)//3
    acc=[dict(bufferView=i,componentType=5126,count=count,type=t) for i,t in enumerate(('VEC3','VEC3','VEC2'))]
    for op in (min,max):acc[0][op.__name__]=[op(positions[i::3]) for i in range(3)]
    doc=dict(asset=dict(version='2.0',generator='YC-BATTLE-001A make_units.py'),scene=0,scenes=[dict(nodes=[0])],
        nodes=[dict(mesh=0)],meshes=[dict(primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),material=0)])],
        images=[dict(bufferView=3,mimeType='image/png')],samplers=[dict(magFilter=9728,minFilter=9728)],
        textures=[dict(source=0,sampler=0)],materials=[dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))],
        buffers=[dict(byteLength=len(data))],bufferViews=views,accessors=acc)
    js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
    data.extend(bytes(-len(data)%4))
    (OUT/(name+'.glb')).write_bytes(struct.pack('<4sII',b'glTF',2,28+len(js)+len(data))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\0')+data)

def soldier(color,kind):
    kit=[box(0,.78,0,.54,.72,.34,color),box(0,.49,0,.50,.16,.34,'694e38'),box(0,1.30,0,.36,.39,.34,'bb9072'),box(0,1.52,0,.42,.14,.38,INK)]
    for side in [-1,1]:
        kit.extend([box(side*.15,.22,0,.19,.44,.24,INK),box(side*.32,.88,.03,.16,.48,.2,color,side*9)])
    if kind==2:kit.extend([box(.43,1.22,.08,.065,2.38,.065,'71583e'),box(.43,2.45,.08,.11,.16,.08,'a4a49a')])
    elif kind==3:kit.extend([box(-.35,.84,.22,.46,.72,.12,'846346'),box(-.35,.84,.30,.14,.18,.06,'a4a49a')])
    else:kit.extend([box(.40,1.11,.08,.08,.57,.09,'795332',-18),box(.40,.59,.08,.08,.57,.09,'795332',18),box(.48,.85,.08,.026,1.03,.028,'cab68d')])
    return kit

def main():
    OUT.mkdir(exist_ok=True)
    for i,color in enumerate(TEAMS+[RED],1):
        export('unit'+str(i),soldier(color,[1,2,3,1,2][i-1]))
        if i>4:continue
        pole=[box(-1.8,2.1,0,.13,4.2,.13,INK),box(-.92,3.59,0,1.75,1.18,.13,color)]
        pole.extend(box(-1.67+j*.27,3.56,.08,.12,.64,.04,CREAM) for j in range(1,i+1))
        export('flag'+str(i),pole)
    sel=[]
    for s in [-1,1]:
        sel.extend([beam(-2.1,s*1.55,2.1,s*1.55,.17,.2,'d1aa51'),beam(s*2.1,-1.55,s*2.1,1.55,.17,.2,'d1aa51')])
    export('selection',sel)
    for i,color in enumerate(ZONES,1):
        points=[(4.3*math.sin(j*math.pi/6),4.3*math.cos(j*math.pi/6)) for j in range(13)]
        export('zone'+str(i),[beam(*a,*b,.15,.23,color) for a,b in zip(points,points[1:])])
if __name__=='__main__':main()