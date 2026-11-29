"""Generate one transparent unlit GLB primitive per transient effect or ground marker."""
import json, math, struct
from pathlib import Path
OUT=Path(__file__).resolve().parent/'fx'
OUT.mkdir(exist_ok=True)
def write(name,boxes):
    vertices=[];colors=[];indices=[]
    for x,y,z,w,h,d,yaw,color in boxes:
        c,s=math.cos(yaw),math.sin(yaw)
        corners=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
        faces=((0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(3,7,6,2),(0,1,5,4))
        for face,light in zip(faces,(.86,.94,.8,.96,1,.7)):
            i=len(vertices)
            for j in face:
                a,b,k=corners[j];a*=w/2;k*=d/2
                vertices.append((x+c*a+s*k,y+b*h/2,z-s*a+c*k))
                colors.append(tuple((v/255)**2.2*light for v in color[:3])+(color[3]/255,))
            indices.extend((i,i+1,i+2,i,i+2,i+3))
    data=bytearray();views=[]
    for fmt,items in [('3f',vertices),('4f',colors),('H',[(n,) for n in indices])]:
        blob=b''.join(struct.pack('<'+fmt,*v) for v in items)
        views.append(dict(buffer=0,byteOffset=len(data),byteLength=len(blob)));data.extend(blob);data.extend(bytes(-len(data)%4))
    access=[dict(bufferView=0,componentType=5126,count=len(vertices),type='VEC3',min=list(map(min,zip(*vertices))),max=list(map(max,zip(*vertices)))),dict(bufferView=1,componentType=5126,count=len(vertices),type='VEC4'),dict(bufferView=2,componentType=5123,count=len(indices),type='SCALAR')]
    doc=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0)],buffers=[dict(byteLength=len(data))],bufferViews=views,accessors=access,materials=[dict(doubleSided=True,alphaMode='BLEND',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=1),extensions={'KHR_materials_unlit':{}})],extensionsUsed=['KHR_materials_unlit'],meshes=[dict(primitives=[dict(attributes={'POSITION':0,'COLOR_0':1},indices=2,material=0)])])
    js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
    (OUT/(name+'.glb')).write_bytes(struct.pack('<4sII',b'glTF',2,28+len(js)+len(data))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\0')+data)
def arc(n,r,angles,width,thick,col):
    return [(r*math.sin(a),.03*math.sin(a*2),r*math.cos(a),width,thick,thick*1.6,a,col) for a in angles]
gold=(237,202,143,220);moon=(243,235,207,190);jade=(111,165,151,188)
write('slash',arc(9,.66,[i*.19 for i in range(-5,5)],.14,.034,moon))
write('spark',[(math.cos(i*2.4)*(.09+i*.04),.1+i*.05,math.sin(i*2.4)*.21,.047,.079,.045,i,gold) for i in range(5)])
write('impact',[(math.cos(i*2.1)*.14,.12*i,math.sin(i*2.1)*.11,.05,.06,.05,i,moon) for i in range(3)])
write('jade',arc(24,1,[i*math.tau/24 for i in range(24)],.263,.052,jade)+[(math.cos(i)*.80,.12+(i%3)*.14,math.sin(i)*.8,.07,.075,.065,i,jade) for i in range(7)])
write('arrow',[(0,0,0,.045,.045,.43,0,(166,134,85,255)),(0,0,-.43,.027,.029,.46,0,moon)])
write('corners',[(sx*(2.3 if axis==0 else 2.66),0,sz*(2.15 if axis==0 else 1.79),.8 if axis==0 else .07,.055,.07 if axis==0 else .80,0,(189,166,118,150)) for sx in (-1,1) for sz in (-1,1) for axis in (0,1)])
