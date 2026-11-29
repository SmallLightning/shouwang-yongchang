"""Generate V3 single-primitive scene pieces in adult-H coordinates."""
from pathlib import Path
import json, math, random, runpy
R=Path(__file__).resolve().parent
lib=runpy.run_path(str(R.parents[1]/'battle/make_units.py'))
box, export=lib['box'],lib['export']
out=R/'v3models'
out.mkdir(exist_ok=True)
export.__globals__['OUT']=out
def kit(name,cubes): export(name,[box(*row) for row in cubes])
wood='875c3c'; gold='bb9768'; stone='9b9785'; tile='53595a'; leaf='788856'; paper='e3d8c4'
def roof(w,d,y):
    return [(0,y+i*.12,0,w+.6,.15,d+.7-i*(d+.54)/10,tile if i%3 else '646861') for i in range(11)]
def house(name,w,d):
    kit(name,[(0,.07,0,w,.14,d,stone),(0,1.27,-d/2,w,2.54,.16,paper)]+[(x,1.28,-d/2+.1,.16,2.54,.18,wood) for x in [-w*.48,-w*.17,w*.17,w*.48]])
    for key,x in [('left',-w/2),('right',w/2)]:
        kit(name+'-'+key,[(x,1.25,0,.16,2.5,d,paper),(x,1.4,0,.20,.9,1.40,wood)]+[(x,1.4,k*.23,.22,.78,.06,gold) for k in range(-2,3)])
    parts=[]
    for side in [-1,1]:
        x=side*(w/4+.53)
        parts.extend([(x,1.22,d/2,w/2-1.06,2.44,.16,paper),(x,1.52,d/2+.1,1.54,.84,.10,wood)])
        parts.extend([(x+j*.23,1.53,d/2+.17,.05,.76,.05,gold) for j in range(-3,4)])
    kit(name+'-front',parts)
    kit(name+'-roof',roof(w,d,2.56))
house('villa',9.6,5.2)
kit('courtyard',[(x,.53,0,.2,1.06,14.2,paper) for x in [-8,8]]+[(0,.53,-7.1,16,1.06,.20,paper)]+[(x,.49,7.1,6.7,.98,.2,paper) for x in [-4.65,4.65]]+[(x,1.07,0,.26,.10,14.4,tile) for x in [-8,8]]+[(0,1.07,-7.1,16.2,.1,.28,tile)])
kit('carved-gallery',[(x,1.18,.6,.14,2.36,.14,wood) for x in [-4.5,-2.72,-1.05,1.05,2.72,4.5]]+[(0,2.44,.6,9.78,.22,.2,wood),(0,.075,.4,9.8,.15,1.2,stone)]+[(x*.26,2.51,.55,.21,.17,1.46,tile) for x in range(-19,20)]+[(x*.29,2.25,.63,.15,.18,.14,gold) for x in range(-16,17,2)])
kit('garden',[(4.7,.055,2.8,4.8,.09,2.5,'729992'),(4.7,.09,1.52,4.94,.16,.18,stone),(4.7,.09,4.08,4.94,.16,.18,stone)]+[(x,.09,2.8,.16,.16,2.6,stone) for x in [2.28,7.12]]+[(3.1+i*.67,.125,2.4+(i%2)*.63,.51,.03,.39,leaf) for i in range(6)]+[(3.14+i*.67,.17,2.4+(i%2)*.63,.13,.12,.15,'ce9891') for i in [1,3,4]]+[(.26,.04,1.15+i*.66,1.04,.07,.57,stone) for i in range(10)])
house('restaurant',5.5,4.5)
kit('dining-loft',[(0,2.78,0,5.76,.19,4.8,wood),(0,3.27,-.05,4.76,.86,3.65,paper)]+[(x,3.29,1.82,.1,1,.12,wood) for x in [-2.29,-1.2,0,1.2,2.29]]+roof(5.4,4.2,3.81))
for name,shirt in [('boatman','6d827d'),('raider-oarsman','824e41')]:
    kit(name,[(0,.65,0,.37,.42,.24,shirt),(0,1,0,.26,.28,.24,'bc9672'),(0,1.16,0,.34,.07,.33,'937348'),(-.11,.22,0,.14,.44,.15,'403e37'),(.11,.22,.07,.14,.44,.15,'403e37'),(.25,.69,.06,.13,.37,.14,shirt,-21,0),(-.23,.72,.1,.13,.36,.14,shirt,24,0)])
kit('oar',[(0,-.22,0,.055,1.63,.055,wood),(0,-1.14,0,.18,.38,.065,gold)])
kit('boss-standard',[(0,.66,-.16,.07,1.62,.075,wood),(.31,1.09,-.16,.65,.69,.07,'a5392e'),(.24,1.1,-.105,.12,.42,.03,gold)])
kit('barrier',[(x,.43,0,.14,.96,.16,wood,25,0) for x in [-.85,-.42,0,.42,.85]]+[(0,.46,0,2.18,.14,.15,gold)])
kit('log',[(0,.28,0,1.48,.45,.46,wood),(0,.68,0,1.36,.36,.38,gold)])
kit('pot',[(0,.36,0,.58,.64,.57,'815f4c'),(0,.72,0,.36,.14,.34,'ad916c')])
kit('board',[(x,.72,0,.12,1.45,.16,wood) for x in [-.61,.61]]+[(0,1.16,0,1.46,.88,.17,wood),(0,1.68,0,1.75,.11,.45,tile)]+[(j*.39,1.16,.11,.28,.51,.035,paper) for j in [-1,0,1]])
kit('folded-letter',[(0,.03,0,.37,.04,.25,'e0cd9e'),(.03,.06,0,.06,.012,.25,'a4543d')])
kit('shard',[(0,.12,0,.5,.24,.38,stone),(0,.31,0,.14,.22,.12,'79bdad',22,0)])
# Stepped terraces, distant blue ridges and groves beyond all four map edges.
rng=random.Random(3509)
import re
points=[tuple(map(float,p)) for p in re.findall(r'\{([\d.]+),([\d.]+)\}',(R.parent/'full_campaign_v2/RiverTrack.lua').read_text())]
mouths=[]
for end,adj in [(points[0],points[1]),(points[-1],points[-2])]:
    dx,dz=end[0]-adj[0],end[1]-adj[1];length=math.hypot(dx,dz)
    mouths.append((end[0],end[1],dx/length,dz/length))
def river_distance(x,z):
    return min(math.hypot(x-px-ux*t,z-pz-uz*t)
               for px,pz,ux,uz in mouths for t in [max(0,(x-px)*ux+(z-pz)*uz)])
def slope(x,z):
    border=max(-x,x-174,-z,z-112,0)
    rise=min(1,border/11)
    bank=min(1,max(0,river_distance(x,z)-5)/10)
    return -.43+rise*bank*(1.8+.72*math.sin(.088*x+.041*z)+.78*math.cos(.098*z-.017*x))
land=[(87,-1.55,55,760,2.3,670,'8d9976')]
for x0,z0,dx,dz,ox,oz in [(0,0,1,0,0,-1),(0,112,1,0,0,1),(0,0,0,1,-1,0),(174,0,0,1,1,0)]:
    for i in range(-5,18):
        along=i*13+rng.uniform(-3,3);off=rng.uniform(13,26)
        x=x0+along*dx+off*ox;z=z0+along*dz+off*oz
        if river_distance(x,z)<13:continue
        ground=slope(x,z);angle=rng.uniform(-11,11)
        w,d=rng.uniform(9,14),rng.uniform(6,11)
        wet=i%3==0
        # Low earthen bund enclosing a shallow field; visible cultivated strips.
        land.append((x,ground-.14,z,w,.87,d,'839168',0,angle))
        land.append((x,ground+.30,z,w-.44,.07,d-.42,'799892' if wet else '9da477',0,angle))
        if not wet:
            for j in range(-2,3):
                shift=j*(w-.9)/5;r=math.radians(angle)
                land.append((x+shift*math.cos(r),ground+.38,z-shift*math.sin(r),.13,.13,d-.68,'89956b',0,angle))
        for k in range(4):
            xx=x+rng.uniform(-6,6)+ox*6;zz=z+rng.uniform(-5,5)+oz*6
            h=rng.uniform(2.0,4.0);base=slope(xx,zz)
            crown=rng.choice(['596e53','647c5d','70825f'])
            land.append((xx,base+h*.42,zz,.22,h*.90,.26,wood))
            for j in range(3):
                spread=(1-.24*j)*h*.53
                land.append((xx+.14*j,base+h*(.67+j*.16),zz-.07*j,spread,h*(.37-.06*j),spread*.94,crown,0,angle+16*j))
for end,adj in [(points[0],points[1]),(points[-1],points[-2])]:
    x,z=end;dx=end[0]-adj[0];dz=end[1]-adj[1];ll=math.hypot(dx,dz);dx/=ll;dz/=ll
    for i in range(32):
        land.append((x+dx*3,-.29,z+dz*3,7+i*.19,.12,6.8,'87a7a0' if i<15 else '9bb1a8',0,math.degrees(math.atan2(dx,dz))))
        x+=6*dx;z+=6*dz
kit('horizon',land)

kit('furn-bonsai',[(0,.14,0,.65,.28,.52,'956f55'),(0,.5,0,.15,.61,.14,wood,10,0),(-.15,.85,0,.55,.52,.47,'617958'),(.18,1.04,0,.54,.44,.40,leaf)])
kit('furn-lotus',[(0,.24,0,.64,.47,.62,'7c7663'),(0,.49,0,.55,.05,.52,'76a69d'),(.12,.55,0,.24,.04,.18,leaf),(-.12,.63,.04,.14,.14,.14,'d09c99')])
grid=[]
for j in range(56):
    x=-3.94+(j%8)*1.12;z=(-4.43+(j//8)*1.03) if j<32 else 4.65+((j-32)//8)*.91
    if j>=32 and abs(x)<.85:continue
    for d in [-.5,.5]:
        grid.append((x+d,.16,z,.023,.015,.85,'bba781'))
        grid.append((x,.16,z+d*.85,1.0,.015,.02,'bba781'))
kit('garden-grid',grid)

# Continuous low-poly mountain ridges. Each band has a distinct silhouette and a
# desaturated palette to suggest atmospheric depth beyond the playable terrain.
import struct
def ridges():
    positions=[]; normals=[]; colors=[]
    def triangle(a,b,c,tone):
        u=[b[i]-a[i] for i in range(3)];v=[c[i]-a[i] for i in range(3)]
        n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
        if n[1]<0: b,c=c,b;n=[-x for x in n]
        length=math.sqrt(sum(x*x for x in n)) or 1
        for p in [a,b,c]:
            positions.extend(p);normals.extend(x/length for x in n);colors.extend(tone)
    for band,(distance,amplitude,color) in enumerate([(1,16,(.33,.43,.38)),(1.45,29,(.46,.54,.51)),(2,41,(.58,.64,.60))]):
        points=[]
        for i in range(160):
            a=i*math.tau/160
            high=amplitude*(.78+.22*math.sin(7*a+band)+.21*math.sin(13*a+band*3)+.10*math.cos(27*a))
            row=[]
            for offset,y in [(0,-1),(.16,high*.42),(.29,high),(.40,high*.59),(.60,-1)]:
                rr=distance+offset
                row.append((85+rr*150*math.cos(a),y,56+rr*125*math.sin(a)))
            points.append(row)
        for i,row in enumerate(points):
            other=points[(i+1)%len(points)]
            for j in range(4):
                shade=.94+.06*math.sin(i*.87+j);col=[v*shade for v in color]
                triangle(row[j],other[j],row[j+1],col);triangle(other[j],other[j+1],row[j+1],col)
    # Extend the visible ground beyond the authorized playable area. The near edge
    # stays below the original mesh, and the river corridor remains below water.
    for x in range(-130,315,5):
        for z in range(-115,240,5):
            if x>=0 and x+5<=174 and z>=0 and z+5<=112:continue
            corners=[(x+dx,slope(x+dx,z+dz)-.09,z+dz) for dx,dz in [(0,0),(5,0),(5,5),(0,5)]]
            shade=1+.04*math.sin(x*.083+z*.077)
            col=[v*shade for v in (.39,.45,.29)]
            triangle(corners[0],corners[1],corners[2],col)
            triangle(corners[0],corners[2],corners[3],col)
    blob=bytearray();views=[];acc=[]
    for vals in [positions,normals,colors]:
        data=struct.pack('<%df'%len(vals),*vals)
        views.append(dict(buffer=0,byteOffset=len(blob),byteLength=len(data)));blob.extend(data)
        acc.append(dict(bufferView=len(views)-1,componentType=5126,count=len(vals)//3,type='VEC3'))
    acc[0]['min']=[min(positions[j::3]) for j in range(3)];acc[0]['max']=[max(positions[j::3]) for j in range(3)]
    doc=dict(asset={'version':'2.0'},scene=0,scenes=[{'nodes':[0]}],nodes=[{'mesh':0}],meshes=[{'primitives':[{'attributes':{'POSITION':0,'NORMAL':1,'COLOR_0':2},'material':0}]}],materials=[{'doubleSided':True,'pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':1}}],buffers=[{'byteLength':len(blob)}],bufferViews=views,accessors=acc)
    j=json.dumps(doc,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    (out/'ridges.glb').write_bytes(struct.pack('<4sII',b'glTF',2,28+len(j)+len(blob))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(blob),b'BIN\x00')+blob)
ridges()

# Original cue sketch for the new rally action. Registered separately from the approved 59 WAV library.
import wave, array
audio=R/'v3audio';audio.mkdir(exist_ok=True)
rate=48000;samples=array.array('h')
for i in range(int(rate*1.25)):
    t=i/rate;phase=2*math.pi*(196*min(t,.4)+247*max(0,t-.4))
    env=min(1,t/.04)*min(1,(1.25-t)/.30)*(1-.5*math.exp(-((t-.40)/.025)**2))
    tone=sum(math.sin(h*phase)*w for h,w in [(1,.62),(2,.29),(3,.13),(4,.05),(5,.04)])
    samples.append(int(9400*env*tone))
with wave.open(str(audio/'rally-horn.wav'),'wb') as wav:
    wav.setparams((1,2,rate,0,'NONE','not compressed'));wav.writeframes(samples.tobytes())
