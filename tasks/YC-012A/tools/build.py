"""Build visual fixtures and navigation from the two archived approved map inputs."""
from pathlib import Path
import json, math, hashlib, re, heapq
import numpy as np
from PIL import Image
import shapely
from shapely.geometry import shape, Point, LineString, Polygon, box, mapping
from shapely.ops import unary_union
from shapely.affinity import translate
from glb import GLB

ROOT=Path(__file__).resolve().parents[1]
data=json.loads((ROOT/'source/MAP007.json').read_text('utf8'))
assert hashlib.sha256((ROOT/'source/MAP003.json').read_bytes()).hexdigest().upper()==data['source']['sha256']
source=json.loads((ROOT/'source/MAP003.json').read_text('utf8'))
m=data['map']
colors=['aab192','92a18a','70a89f','c7bc9f','aba69a','756451','e1d9c4','565b59','ae865d','7c9165','ba9759','604d43','86969e','a77962','cad0b4']
atlas=Image.new('RGB',(len(colors),1))
atlas.putdata([tuple(bytes.fromhex(c)) for c in colors])
class Mesh:
    def __init__(self): self.p=[]; self.uv=[];self.norm=[]
    def tri(self,a,b,c,color):
        n=np.cross(np.subtract(b,a),np.subtract(c,a))
        if np.linalg.norm(n)<1e-9:return
        n=n/np.linalg.norm(n)
        if n[1]<0 and all(abs(v[1]-a[1])<.00001 for v in (b,c)): b,c=c,b;n=-n
        self.p.extend([a,b,c]);self.uv.extend([[(color+.5)/len(colors),.5]]*3);self.norm.extend([n]*3)
    def quad(self,a,b,c,d,col):self.tri(a,b,c,col);self.tri(a,c,d,col)
    def slab(self,g,y,color,base=None):
        if g.is_empty:return
        for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(g)):
            pts=[(x,y,z) for x,z in list(tri.exterior.coords)[:3]]
            self.tri(*pts,color)
        if base is not None:
            for poly in shapely.get_parts(g):
                for ring in [poly.exterior,*poly.interiors]:
                    for (x,z),(u,v) in zip(ring.coords,list(ring.coords)[1:]):
                        self.quad((x,base,z),(x,y,z),(u,y,v),(u,base,v),color)
    def box(self,x,y,z,w,h,d,col):self.slab(box(x-w/2,z-d/2,x+w/2,z+d/2),y+h,col,y)
    def save(self,key):
        g=GLB();g.d['asset']['generator']='YC-012A graybox'
        g.texture(atlas); g.d['meshes']=[{'primitives':[{'attributes':{'POSITION':g.acc(self.p,'VEC3'),'NORMAL':g.acc(self.norm,'VEC3'),'TEXCOORD_0':g.acc(self.uv,'VEC2')},'material':0}]}]
        g.d['nodes']=[{'name':key,'mesh':0}];g.save(ROOT/f'models/{key}.glb')
        return f'models/{key}.glb'
catalog=(ROOT/'source/catalog.md').read_text('utf8')
assets={};instances=[]; specs={}; targets={}
def register(key,aid,mesh,position=(0,0,0),yaw=0,**extra):
    assert aid in catalog,aid
    arr=np.array(mesh.p); lo=arr.min(0);hi=arr.max(0)
    rec=dict(asset_id=aid,variant=key,gray=mesh.save(key),candidate=None,sizeWHD=(hi-lo).round(5).tolist(),bounds=[lo.tolist(),hi.tolist()],origin='local (0,0,0)',front='+Z',unit='H',scale=1,version=1,status='graybox',priority='P0')
    assets[key]=rec
    instances.append(dict(id=key,asset_id=aid,variant=key,position=list(position),yaw=yaw,**extra))
    return rec
water=shape(m['riverH']); land=shape(m['terrainH']);bridges={k:shape(v) for k,v in m['bridgeDecksH'].items()}
def surface(key,aid,g,y,col,base=None):
    mesh=Mesh();mesh.slab(g,y,col,base);register(key,aid,mesh,logical='terrain')
surface('land','3D-TER-001',land.difference(water),-.012,0,-.20)
surface('river','3D-WAT-001',water,-.095,2)
surface('bank','3D-WAT-004',shape(m['bankH']).difference(water),-.006,1)
for k,v in data['openLots'].items():
    aid,col=('3D-TER-006',9) if v['use']=='field' else ('3D-MIL-001' if k=='yard-drill-square' else '3D-TER-002',3)
    g=shape(v['shapeH'])
    if v['use']=='field':
        mesh=Mesh();mesh.slab(g,.002,col)
        x,z,xx,zz=g.bounds
        for line_x in np.arange(x+.3,xx,.7):
            strip=box(line_x,z,line_x+.15,zz).intersection(g)
            if strip.area>.0001: mesh.slab(strip,.039,1,.004)
        register(k,aid,mesh,logical='terrain')
    else:surface(k,aid,g,.002,col)
roads=[shape(v['bandH']) for k,v in data['roads'].items() if k not in bridges]
surface('streets','3D-ROD-001',unary_union(roads).difference(water),.009,4)
surface('doorways','3D-ROD-002',unary_union([shape(v['bandH']) for v in data['entranceAccess'].values()]),.014,3)
surface('berth','3D-PRD-004',shape(m['berthH']),.022,8)
for key,g in bridges.items():
    mesh=Mesh();line=shape(data['roads'][key]['centerlineH'])
    cuts=[0,1,2,line.length-2,line.length-1,line.length]
    # Slit the deck across the centerline so both sloped approach surfaces have real vertices.
    from shapely.ops import split
    pieces=[g]
    for t in cuts[1:-1]:
        p=line.interpolate(t);q=line.interpolate(t+.01);a,b=(q.x-p.x)*3000,(q.y-p.y)*3000
        cutter=LineString([(p.x-b,p.y+a),(p.x+b,p.y-a)])
        pieces=[part for piece in pieces for part in split(piece,cutter).geoms]
    for piece in pieces:
        for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(piece)):
            verts=[]
            for x,z in list(tri.exterior.coords)[:3]:
                t=line.project(Point(x,z));verts.append((x,.018+.16*min(1,t/2,(line.length-t)/2),z))
            mesh.tri(*verts,4 if key=='main_bridge' else 8)
    mid=line.interpolate(.5,normalized=True);other=line.interpolate(.51,normalized=True)
    nx,nz=-(other.y-mid.y),other.x-mid.x;norm=math.hypot(nx,nz);nx,nz=nx/norm,nz/norm
    width=data['roads'][key]['widthH']
    for station in np.arange(1,line.length-1,2.3):
        at=line.interpolate(station)
        for sign in [-1,1]:
            mesh.box(at.x+sign*nx*(width/2+.12),-.10,at.y+sign*nz*(width/2+.12),.17,.46,.17,5)
    register(key,'3D-ROD-003' if key=='main_bridge' else '3D-ROD-004',mesh,logical='bridge')
family={'court-main':'RES-003','court-side':'RES-003','house':'RES-001','hall':'HAL-001','tool':'PRD-003','smith':'PRD-001','landing':'COM-003','terrace':'COM-001','stall':'COM-002','grain':'PRD-002'}
solids=[];doors=[]
for s in data['structures']:
    k=s['id'];p=s['profileH']; x,z=s['centerH'];w,d=p['width'],p['depth'];e,r,pl=p['eave'],p['ridge'],p['plinth']
    dw,dh,t=p['doorWidth'],p['doorHeight'],p['wallThickness']; yaw={'south':0,'east':90,'west':-90,'north':180}[s['facing']]
    rad=math.radians(yaw)
    def world(u,v):return (x+u*math.cos(rad)+v*math.sin(rad),z-u*math.sin(rad)+v*math.cos(rad))
    spec=dict(asset_id='3D-'+family[s['family']],footprint=s['wallH'],collision=s['collisionH'],center=s['centerH'],facing=s['facing'],ridgeAxis=s['ridgeAxis'],WHD=[w,r,d],doorStand=s['doorStandH'],threshold=s['doorThresholdH'],hinge=world(-dw/2,d/2),opening=[dw,dh],profile=p,access=s['accessClass'],parts=[])
    specs[k]=spec
    def part(role,mesh,pos=(x,0,z),aid=None):
        key=k+'_'+role;spec['parts'].append(key)
        return register(key,aid or spec['asset_id'],mesh,pos,yaw,logical='building-part',owner=k,role=role)
    floor=Mesh();floor.box(0,0,0,w,max(pl,.025),d,4)
    for i in range(p['stepCount']):
        floor.box(0,0,d/2+(i+.5)*p['tread'],dw+.28,pl*(p['stepCount']-i)/(p['stepCount']+1),p['tread'],4)
    part('floor',floor)
    open_shed=s['family'] in ('landing','stall')
    for side in ('front','rear','left','right'):
        mesh=Mesh();col=6 if s['family']!='grain' else 8
        if open_shed:
            a=w/2-.08 if side in ('front','right') else -w/2+.08
            b=d/2-.08 if side in ('front','left') else -d/2+.08
            mesh.box(a,pl,b,.14,e-pl,.14,5)
        elif side=='front':
            span=(w-dw)/2
            mesh.box((dw+span)/2,pl,d/2-t/2,span,e-pl,t,col)
            if s['accessClass']=='ambient':
                mesh.box(-(dw+span)/2,pl,d/2-t/2,span,e-pl,t,col)
            else:
                x0=-w*.36;ww=p['windowWidth'];sill=p['windowSill'];wh=p['windowHeight']
                for left,right in [(-w/2,x0),(x0+ww,-dw/2)]:
                    if right>left:mesh.box((left+right)/2,pl,d/2-t/2,right-left,e-pl,t,col)
                mesh.box(x0+ww/2,pl,d/2-t/2,ww,sill,t,col)
                mesh.box(x0+ww/2,pl+sill+wh,d/2-t/2,ww,e-pl-sill-wh,t,col)
            mesh.box(0,pl+dh,d/2-t/2,dw,max(.01,e-pl-dh),t,5)
        elif side=='rear':mesh.box(0,pl,-d/2+t/2,w,e-pl,t,col)
        else:mesh.box((w-t)/2*(1 if side=='right' else -1),pl,0,t,e-pl,d-2*t,col)
        part(side,mesh)
    roof=Mesh();a=w/2+p['overhang'];b=d/2+p['overhang']
    def roofpt(u,h,v):return (u,h,v) if s['ridgeAxis']=='across' else (v,h,u)
    if s['ridgeAxis']!='across':a,b=b,a
    for sign in [-1,1]:
        roof.quad(roofpt(-a,e,sign*b),roofpt(a,e,sign*b),roofpt(a,r,0),roofpt(-a,r,0),7)
    for u in [-a,a]:roof.tri(roofpt(u,e,-b),roofpt(u,r,0),roofpt(u,e,b),6)
    part('roof',roof)
    solids.append(shape(s['collisionH']))
    if not open_shed and s['accessClass']!='ambient':
        door=Mesh();door.box(dw/2,0,0,dw,dh,.055,5);hx,hz=spec['hinge']
        part('door',door,(hx,pl,hz),'3D-RES-005')
        # Hinged window shutter on facade. The aperture behind it is a later art contract.
        window=Mesh();ww=p['windowWidth'];window.box(ww/2,0,0,ww,p['windowHeight'],.04,8)
        wx,wz=world(-w*.36,d/2+.018);part('window',window,(wx,pl+p['windowSill'],wz),'3D-DET-007')
    for f in s['fixtureH']:
        g=shape(f['shapeH']);solids.append(g);mesh=Mesh();c=g.centroid
        mesh.slab(translate(g,-c.x,-c.y),f['heightH'],8,0)
        aid={'table':'001','bed':'003','stool':'002','bench':'002','cabinet':'004','shelf':'006','counter':'007','stove':'008'}.get(f['kind'],'005')
        register(k+'-'+f['id'],'3D-FUR-'+aid,mesh,(c.x,pl,c.y),logical='fixture',sourceKind=f['kind'],collision=f['shapeH'])
for k,g in data['groups'].items():
    if 'fenceCollisionH' in g:
        fence=shape(g['fenceCollisionH']);solids.append(fence);surface(k+'-boundary','3D-RES-003',fence,.73,6,.015)
# A cargo crate at the granary, with independent solid and E delivery anchor.
pt=m['nodeH']['granary']; crateCenter=[pt[0]+1.7,pt[1]+1.3]
crate=Mesh();crate.box(0,0,0,.62,.48,.44,8)
register('cargo-crate','3D-FUR-005',crate,(crateCenter[0],0,crateCenter[1]),logical='cargo',interaction=pt)
crateShape=box(crateCenter[0]-.31,crateCenter[1]-.22,crateCenter[0]+.31,crateCenter[1]+.22);solids.append(crateShape)
assets['cargo-crate']['collision']=mapping(crateShape)
# Distinct abstract silhouettes at reachable story stops. Shared scale is the gameplay ruler.
def person(col):
    a=Mesh()
    for side in [-1,1]:
        a.box(side*.086,0,0,.115,.43,.15,7);a.box(side*.195,.45,0,.09,.32,.13,col)
    a.box(0,.40,0,.31,.39,.19,col);a.box(0,.79,0,.21,.21,.19,3);return a
nodes=m['nodeH']
sites=[('boat','老船家','NPC-005',data['npcAnchors'][0]['pointH']),('merchant','商贩','NPC-007',nodes['market']),('farmer','农户','NPC-006',nodes['farm']),('keeper','仓管','NPC-009',pt),('pei','王沛','NPC-001',nodes['ancestral']),('de','王德','NPC-002',nodes['yard']),('smith','铁匠','NPC-008',nodes['smith']),('uncle','王叔杲','NPC-003',nodes['north_main']),('scout','河岸哨员','NPC-009',nodes['upper_quay'])]
for i,(k,name,aid,pos) in enumerate(sites):
    targets[k]=dict(name=name,point=pos)
    register(k,'3D-'+aid,person([12,13,5][i%3]),(pos[0],0,pos[1]),logical='npc',interaction=pos)
hero=register('player','3D-CHR-001',person(12),(m['playerSpawnH'][0],0,m['playerSpawnH'][1]),logical='player')
hero.update(candidate='models/GuSuchuan-actions.glb',candidateScale=1/2.42138335,candidateLift=.039495,candidateYaw=180,candidateSHA256=hashlib.sha256((ROOT/'models/GuSuchuan-actions.glb').read_bytes()).hexdigest(),collision={'radiusH':.27,'heightH':1})
# Fixture replacements with deliberately different surfaces, identical pivots and mesh bounds.
for key in ['cargo-crate',*specs['south-house-01']['parts']]:
    g=GLB(ROOT/assets[key]['gray']);img=atlas.copy();img.putpixel((5,0),(147,103,74));img.putpixel((6,0),(205,198,182));img.putpixel((7,0),(95,102,106));img.putpixel((8,0),(164,118,72));g.texture(img)
    path=f'models/{key}_review.glb';g.save(ROOT/path);assets[key]['testReplacement']=path
# Walk paths are derived from authored centerlines; connectors must clear the actor footprint.
blocked=unary_union(solids+[water.difference(unary_union(list(bridges.values())))])
obstacle=blocked.buffer(.275)
roads_net=unary_union([shape(v['centerlineH']) for coll in ('roads','entranceAccess') for v in data[coll].values()])
graph={};P=lambda p:tuple(round(n,5) for n in p)
def link(a,b):
    a,b=P(a),P(b)
    if a!=b and not obstacle.intersects(LineString([a,b])):
        dist=math.dist(a,b);graph.setdefault(a,{})[b]=dist;graph.setdefault(b,{})[a]=dist
for line in shapely.get_parts(roads_net):
    for a,b in zip(line.coords,list(line.coords)[1:]):link(a,b)
stops={'spawn':m['playerSpawnH'],**{k:v['point'] for k,v in targets.items()}}
for k,p in stops.items():
    near=sorted(list(graph),key=lambda a:math.dist(p,a))[:25]
    for a in near:
        if math.dist(p,a)<10:link(p,a)
    assert P(p) in graph,k
def paths(start):
    dist={start:0};prev={};q=[(0,start)]
    while q:
        v,a=heapq.heappop(q)
        if v!=dist[a]:continue
        for b,length in graph[a].items():
            if v+length<dist.get(b,1e9):dist[b]=v+length;prev[b]=a;heapq.heappush(q,(dist[b],b))
    return prev
pathsBy={}
for k,a in stops.items():
    prev=paths(P(a));pathsBy[k]={}
    for j,b in stops.items():
        path=[P(b)]
        while path[-1]!=P(a):path.append(prev[path[-1]])
        pathsBy[k][j]=list(reversed(path))
contract=dict(version=1,unit='adult H=1; not metres',source='source/MAP007.json',catalog='source/catalog.md',instances=instances,variants=assets,buildings=specs,targets=targets,spawn=m['playerSpawnH'],futureSockets='TBD: artist validation',defaultImport={'scale':1,'yaw':0,'lift':0})
def export(file,obj):
    (ROOT/file).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
def lua(o):
    if o is None:return 'nil'
    if isinstance(o,bool):return 'true' if o else 'false'
    if isinstance(o,str):return json.dumps(o,ensure_ascii=False)
    if isinstance(o,dict):return '{'+','.join('['+lua(k)+']='+lua(v) for k,v in o.items())+'}'
    if isinstance(o,(list,tuple)):return '{'+','.join(map(lua,o))+'}'
    return str(o)
contract['coordinates']=data['coordinates']
contract['mapBindings']={'water':m['riverH'],'dryBoundary':m['terrainH'],'bridges':m['bridgeDecksH'],
    'roadBands':{k:v['bandH'] for k,v in data['roads'].items()},'zones':{k:v['proposalH'] for k,v in data['zones'].items()},
    'buildingSolids':{s['id']:s['collisionH'] for s in data['structures']},
    'fenceSolids':{k:g['fenceCollisionH'] for k,g in data['groups'].items() if 'fenceCollisionH' in g}}
contract['triggerBindings']={'boat':[1],'merchant':[2],'farmer':[3],'keeper':[4],'pei':[5,13],'de':[6,7,8,12],
    'smith':[9],'scout':[10],'uncle':[11,14]}
for i in instances:
    i['storyTriggerSteps']=contract['triggerBindings'].get(i['id'],[])
    i['collisionRef']=('buildings/'+i['owner']+'/collision' if 'owner' in i else
                        'instance.collision' if 'collision' in i else 'variant.collision' if 'collision' in assets[i['variant']] else
                        'mapBindings' if i.get('logical') in ('terrain','bridge') else None)
contract['byAsset']={}
for v in instances:
    aid=v['asset_id']; contract['byAsset'].setdefault(aid,[]).append(v['variant'])
for k,s in specs.items():
    inst=next(v for v in instances if v['id']==k+'_floor')
    s.update(instanceYaw=inst['yaw'],logicalType='building',interactionTriggers=[],importUnit='H',
             frontLocal='+Z',origin='center of structural footprint at ground level',
             roofSocket=[0,s['profile']['eave'],0],assemblyVariantIds=s['parts'])
for key,rec in assets.items():
    rec['candidatePathStatus']='optional; validated at runtime'
    rec['importCorrection']={'scale':rec.get('candidateScale',1),'yaw':rec.get('candidateYaw',0),'lift':rec.get('candidateLift',0)}
# Four open-settlement exercise posts: existing roads only. No proposed gates or wall.
posts=[nodes['main_n'],nodes['market_south'],nodes['dock'],nodes['yard']]
march=[]
for a in posts:
    prev=paths(P(a)); row=[]
    for b in posts:
        route=[P(b)]
        while route[-1]!=P(a):route.append(prev[route[-1]])
        route=list(reversed(route));row.append(dict(points=route,length=sum(math.dist(c,d) for c,d in zip(route,route[1:]))))
    march.append(row)
(ROOT/'march.lua').write_text('return '+lua(march),encoding='utf8')
export('ASSET_CONTRACT.json',contract)
(ROOT/'registry_data.lua').write_text('return '+lua({k:v for k,v in contract.items() if k!='mapBindings'}),encoding='utf8')
(ROOT/'paths.lua').write_text('return '+lua(pathsBy),encoding='utf8')
print(len(instances),'visual instances;',len(specs),'buildings;',len(graph),'walk graph vertices')
