"""Rebuild isolated stage meshes from MAP-007 and surveyed YC-009A ports (H, Y-up)."""
import math, json, runpy
from pathlib import Path
R=Path(__file__).resolve().parent
tasks=R.parents[2]
def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
layout=load(tasks/'YC-008B/LAYOUT_CANDIDATE.json')
plan=load(tasks/'YC-009A/FORT_PLAN.json')
lib=runpy.run_path(str(R.parents[1]/'battle/make_units.py'))
box,export=lib['box'],lib['export']
out=R/'stages';out.mkdir(exist_ok=True);export.__globals__['OUT']=out
wall=layout['planOverlay']['wallH']['coordinates'][0]
ports=[(*v['pointH'],v['wallLineOpeningH'],k) for k,v in plan['landAndWaterPorts'].items()]
# An additional land arch is a game proposal on the western perimeter.
ports.append((17.32923,55.07172,3.4,'west-land'))
def lua(v):
    if isinstance(v,list): return '{'+','.join(map(lua,v))+'}'
    return str(round(v,5))
cells=[];stone=['857d6e','968d7a','a19883','8e8879']
for idx,(a,b) in enumerate(zip(wall,wall[1:])):
    dx,dz=b[0]-a[0],b[1]-a[1];length=math.hypot(dx,dz);n=math.ceil(length/1.23)
    for j in range(n):
        x,z=a[0]+dx*(j+.5)/n,a[1]+dz*(j+.5)/n
        if any(math.hypot(x-px,z-pz)<w/2+.56 for px,pz,w,_ in ports): continue
        cells.append([x,z,math.degrees(math.atan2(dx,dz)),length/n,idx,j])
(R/'WallCells.lua').write_text('return '+lua(cells),encoding='utf8')
for stage in ('works','raised','fort'):
    parts=[]
    for x,z,angle,span,idx,j in cells:
        if stage=='works' and idx%3==1:continue
        height=(.65 if idx%2==0 else .32) if stage=='works' else (1.55 if idx%3==0 else .90) if stage=='raised' else 2.25
        def brick(y,w,h,d,color): return box(x,y,z,w,h,d,color,angle_y=angle)
        parts.append(brick(.12,2.94,.24,span+.035,'817760'))
        for row in range(3):
            parts.append(brick(.24+(row+.5)*(height-.24)/3,2.93-row*.03,(height-.24)/3-.012,span-.013,stone[(j+row*3+idx)%4]))
        parts.append(brick(height-.055,2.94,.11,span+.04,'aaa28c'))
        ang=math.radians(angle)
        for side in [-1,1]:
            offset=side*1.41
            bx,bz=x+math.cos(ang)*offset,z-math.sin(ang)*offset
            parts.append(box(bx,height+.10,bz,.12,.20,span+.03,'998b77',angle_y=angle))
            if stage=='fort' and j%2==0:
                parts.append(box(bx,height+.32,bz,.14,.38,span*.68,'897e6a',angle_y=angle))
        if stage!="fort" and j%6==0:
            for offset in (-.78,.78):
                parts.append(box(x+offset,1.05,z,.085,2.1,.085,'79573a'))
            parts.append(box(x,1.2,z,1.88,.10,.62,'9d7851'))
    if stage=='fort':
        for px,pz,w,name in ports:
            a=min(cells,key=lambda c:math.hypot(c[0]-px,c[1]-pz))[2];ang=math.radians(a)
            for side in (-1,1):
                dist=(w/2+.5)*side
                parts.append(box(px+math.sin(ang)*dist,1.35,pz+math.cos(ang)*dist,1.7,2.7,.9,'9e947e',angle_y=a))
            if name.startswith('water'):
                for j in range(16):
                    u,v=math.pi*j/16,math.pi*(j+1)/16
                    l,r=-(w+.3)*math.cos(u)/2,-(w+.3)*math.cos(v)/2
                    yl,yr=.42+2.24*math.sin(u),.42+2.24*math.sin(v)
                    off=(l+r)/2;cx,cz=px+math.sin(ang)*off,pz+math.cos(ang)*off
                    parts.append(box(cx,(yl+yr)/2,cz,math.hypot(r-l,yr-yl)+.03,.38,1.85,stone[j%4],math.degrees(math.atan2(yr-yl,r-l)),a-90))
                    h=3.06-max(yl,yr)
                    parts.append(box(cx,3.06-h/2,cz,r-l+.02,h,1.61,'aaa08d',angle_y=a-90))
            else:
                parts.append(box(px,2.85,pz,1.8,.4,w+1.9,'b0a48b',angle_y=a))
            parts.append(box(px,3.25,pz,2.2,.34,w+2.25,'636763',angle_y=a))
        for idx in (2,5,8,12):
            x,z=wall[idx];parts.extend([box(x,1.6,z,2.9,3.2,2.9,'948876'),box(x,3.27,z,3.24,.16,3.24,'b3a58d')])
            for d in (-1.35,1.35):
                for e in (-1.35,0,1.35):parts.append(box(x+d,3.52,z+e,.52,.4,.52,'8f836f'))
    # Gatehouse side platform with stairs inside the main land gate.
    h={'works':.65,'raised':1.55,'fort':2.25}[stage]
    for i in range(12):
        top=h*(i+1)/12
        parts.append(box(145.4,top/2,32.15-i*.38,2.70,top,.39,'ae9f88'))
    parts.append(box(145.4,h/2,26.7,2.70,h,2.6,'948b77'))
    if stage!='fort':
        for x,z in ((27.2,86.8),(30.7,88.9)):
            for j in range(12):
                parts.append(box(x+(j%3)*.63,.17+.30*(j//6),z+(j//3%2)*.42,.60,.29,.41,stone[j%4]))
        for x in (24,27):
            for z in (87,90):parts.append(box(x,1.12,z,.12,2.24,.12,'785941'))
        parts.append(box(25.5,2.21,88.5,3.55,.22,3.6,'897454'))
    export(stage,parts)
def kit(name,spec):export(name,[box(*row) for row in spec])
kit('stonecart',[(0,.29,0,.8,.32,1.24,'856447'),(0,.53,0,.64,.34,.85,'a39b87'),(0,.19,.44,.14,.38,.38,'503e30'),(-.28,.31,-.86,.08,.09,.80,'77563e'),(.28,.31,-.86,.08,.09,.80,'77563e')])
kit('standard',[(0,.91,0,.07,1.82,.07,'674c39'),(.28,1.45,0,.56,.69,.06,'ab4f39'),(.28,1.19,0,.56,.08,.07,'e7bb68')])
kit('resonance',[(math.cos(i*math.pi/8)*1.35,.34+math.sin(i)*.11,math.sin(i*math.pi/8)*1.35,.12,.08,.16,'6fa597') for i in range(16)])
kit('dragonhead',[(0,.85,0,.06,1.7,.06,'76593f'),(0,1.82,0,.66,.55,.70,'c58b39'),(0,1.75,.46,.58,.18,.52,'edc879'),(0,1.61,.45,.48,.09,.4,'983e31')]+[(d*.27,1.99,.32,.16,.16,.12,'fce1a0') for d in [-1,1]]+[(d*.28,2.01,.39,.07,.09,.03,'39362d') for d in [-1,1]]+[(d*.31,2.19,-.16,.08,.39,.1,'e9ca81',-d*24) for d in [-1,1]]+[(d*.36,1.69,.46,.045,.05,.68,'d5a650',0,d*26) for d in [-1,1]])
kit('dragon',[(0,.78,0,.054,1.55,.054,'755a42'),(0,1.59,0,.42,.38,.65,'be7841'),(0,1.72,0,.48,.20,.63,'ebbc61'),(0,1.83,-.05,.26,.10,.56,'fae3a1'),(0,1.68,.32,.46,.25,.07,'b44c36')])
kit('table',[(0,.70,0,1.4,.12,3.2,'ab7d50'),(-.49,.34,-1.2,.12,.68,.12,'785539'),(.49,.34,1.2,.12,.68,.12,'785539')]+[(0,.81,z,.38,.10,.38,'e3d9b7') for z in (-1,0,1)])
kit('stele',[(0,.13,0,1.65,.26,.74,'89867c'),(0,1,0,1.2,1.65,.42,'b5b3a2'),(0,1.65,.22,.64,.08,.024,'605b51')]+[(0,1.44-i*.105,.22,.72-i%3*.09,.03,.022,'746f60') for i in range(7)])
kit('exhibit',[(-.44,.47,0,.08,.94,.08,'62665e'),(.44,.47,0,.08,.94,.08,'62665e'),(0,.96,0,1.27,.62,.08,'4f524c'),(0,.96,.045,1.15,.50,.015,'dfd9c5'),(-.31,1.02,.058,.36,.25,.008,'839586')]+[(.23,1.08-i*.073,.06,.40-i*.028,.023,.009,'6b675d') for i in range(4)])
kit('lantern',[(0,1,0,.065,2,.065,'7f6043'),(.23,1.95,0,.52,.07,.07,'7f6043'),(.44,1.68,0,.34,.39,.34,'ba5940'),(.44,1.48,0,.24,.07,.24,'e8b562')])
kit('bales',[(0,.21,0,1,.42,.57,'b29769'),(.25,.59,0,.69,.35,.48,'bea579'),(-.61,.55,.25,.12,1.1,.11,'815f45')])
# Route anchors for fort periods based on the actual planning support paths.
f=plan['support'];paths={};ids={'main':1,'side':2,'water':3,'reserve':4}
for key in ['reserve-main','reserve-side','reserve-water','main-side','main-water','side-water']:
    a,b=map(ids.get,key.split('-'));points=f[key]['routeH']['coordinates']
    if key=='main-side':
        points=[list(ports[0][:2]),*points,list(ports[1][:2])]
    if b==3:
        roads=layout['roads']
        extension=roads['lower_walk_e']['centerlineH']['coordinates'][::-1][1:]+roads['lower_walk_w']['centerlineH']['coordinates'][::-1][1:]
        points=points+extension+[[28,78.7],[24,81],[20,84.2],[17.4,85.6]]
    paths[a,b]=points;paths[b,a]=points[::-1]
for a in range(1,5):paths[a,a]=[next(v[0] for (k,l),v in paths.items() if k==a)]
def route(a,b):
    points=paths[a,b];return '{points='+lua(points)+',length='+str(round(sum(math.dist(u,v) for u,v in zip(points,points[1:])),5))+'}'
(R/'FortMarch.lua').write_text('return {'+','.join('{'+','.join(route(i,j) for j in range(1,5))+'}' for i in range(1,5))+'}',encoding='utf8')
print('Built',len(cells),'wall sections and',len(ports),'interfaces')
