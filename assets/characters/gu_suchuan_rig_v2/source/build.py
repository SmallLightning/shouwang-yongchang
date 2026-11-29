from pathlib import Path
import sys,json,struct,copy,hashlib,math
import numpy as np
D=Path(__file__).resolve().parents[1];base=Path.home()/'Documents/Codex/2026-11-26/gu-suchuan-blockbench';r1=base/'outputs/GuSuchuan-v03-ACT-R1';r2=base/'outputs/GuSuchuan-ACT-R2'
sys.path[:0]=[str(r1/'work'),str(base/'outputs/ASSET-BASE-001-R1/tools')]
import author as au
from sample import load,arr,matrices
ns=au.__dict__.copy();exec((r1/'work/motions.py').read_text(),ns)
P=ns['P'];N=au.N;idx=au.idx
src=r2/'GuSuchuan-ACT-R2.glb';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src)=='1f6d49dc891518b283116649259a7d4b768789302a4afa16b9c51f95221e3226'
g,b=load(src);buf=bytearray(b);nodes=g['nodes'];node={v['name']:i for i,v in enumerate(nodes)};neutral={v['name']:v for v in au.neutral['nodes']}
def acc(a,typ,dt='<f4'):
 a=np.asarray(a,dtype=dt);buf.extend(bytes(-len(buf)%4));o=len(buf);buf.extend(a.tobytes());v=len(g['bufferViews']);g['bufferViews'].append(dict(buffer=0,byteOffset=o,byteLength=a.nbytes));k=len(g['accessors']);d=dict(bufferView=v,componentType=5126 if dt=='<f4' else 5123,count=len(a),type=typ)
 if typ=='SCALAR' or typ=='VEC3':d.update(min=np.atleast_1d(a.min(0)).tolist(),max=np.atleast_1d(a.max(0)).tolist())
 g['accessors'].append(d);return k
def save(path,g,buf):
 g['buffers']=[{'byteLength':len(buf)}];bb=bytes(buf)+bytes(-len(buf)%4);s=json.dumps(g,separators=(',',':')).encode();s+=b' '*(-len(s)%4);path.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(s)+len(bb))+struct.pack('<I4s',len(s),b'JSON')+s+struct.pack('<I4s',len(bb),b'BIN\0')+bb)
def quat(r):
 x,y,z=(np.radians(r)/2).T;cx,cy,cz=np.cos([x,y,z]);sx,sy,sz=np.sin([x,y,z]);return np.array([sx*cy*cz-cx*sy*sz,cx*sy*cz+sx*cy*sz,cx*cy*sz-sx*sy*cz,cx*cy*cz+sx*sy*sz]).T
# Weapon expressed in grip-local GLB units. Faceted steel, brass and silk share one vertex-color material.
steel=[.21,.39,.47];edge=[.58,.77,.78];gold=[.65,.37,.12];light=[.84,.56,.21];silk=[.41,.035,.045];wrap=[.16,.066,.035];wood=[.115,.055,.041]
def mesh(name,parts):
 pos=[];norm=[];col=[];ind=[]
 for center,size,color in parts:
  for axis in range(3):
   for sign in (-1,1):
    nn=np.zeros(3);nn[axis]=sign;u=np.eye(3)[(axis+1)%3];v=np.cross(nn,u)
    j=len(pos)
    for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]:
     pos.append(np.array(center)+(nn+x*u+y*v)*np.array(size)/2);norm.append(nn);col.append(color)
    ind.extend([j,j+1,j+2,j,j+2,j+3])
 attrs=dict(POSITION=acc(pos,'VEC3'),NORMAL=acc(norm,'VEC3'),COLOR_0=acc(col,'VEC3'))
 g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=acc(ind,'SCALAR','<u2'),material=mat)]));return len(g['meshes'])-1
mat=len(g['materials']);g['materials'].append(dict(name='Steel brass silk',pbrMetallicRoughness=dict(metallicFactor=.16,roughnessFactor=.65)))
hilt=[([0,0,0],[.061,.064,.245],wrap),([0,0,.135],[.087,.086,.048],light),([0,0,-.137],[.295,.077,.054],gold)]
for z in [-.09,-.045,0,.045,.09]:hilt.append(([0,0,z],[.065,.068,.010],gold))
for s in [-1,1]:hilt.append(([s*.14,0,-.15],[.051,.065,.067],light))
for i in range(4):hilt.append(([.016*i,-.041*i,.168+.015*i],[.033,.060,.036],silk))
blade=[([0,0,-.66],[.105,.031,1.01],steel),([0,.017,-.655],[.024,.008,.985],edge)]
for i in range(4):blade.append(([0,0,-1.182-i*.043],[.088-i*.020,.029-i*.004,.043],edge))
scab=[([0,0,-.75],[.135,.083,1.19],wood),([0,0,-.177],[.151,.098,.067],gold),([0,0,-1.332],[.141,.092,.052],gold)]
for z in [-.41,-.85]:scab.append(([0,0,z],[.143,.09,.029],gold))
swordmesh=mesh('gu_jian_template',hilt+blade);hiltmesh=mesh('sheathed_hilt',hilt);scabmesh=mesh('scabbard',scab)
def child(name,parent,**kw):
 i=len(nodes);node[name]=i;nodes.append(dict(name=name,**kw));nodes[node[parent]].setdefault('children',[]).append(i);return i
rpos=[.015,-.075,-.045];spos=[-.34,-.145,.065];srot=[-39,153,-8]
child('socket_weapon_r','HandR',translation=rpos);child('socket_scabbard_back','Hips',translation=spos,rotation=quat(np.array([srot]))[0].tolist())
child('blade_in_hand','socket_weapon_r',mesh=swordmesh,scale=[0,0,0]);child('sheathed_hilt','socket_scabbard_back',mesh=hiltmesh);child('waist_scabbard','socket_scabbard_back',mesh=scabmesh)
ready=P(ch=(-4,-9,1),hd=(3,8,-1),ar=(18,-5,20),er=(48,0,-10),al=(8,1,-13),el=(23,0,0),legs=9)
a=P(ch=(0,-23,-9),hd=(4,13,1),ar=(-23,-15,37),er=(28,0,8),legs=20)
bpose=P(ch=(-9,26,6),hd=(4,-12,0),ar=(78,12,-26),er=(20,-4,-13),al=(-12,0,-24),legs=22)
sweep=P(ch=(-4,-31,-5),hd=(4,19,0),ar=(55,-18,63),er=(12,5,-4),al=(20,3,-14),legs=19)
thrust=P(ch=(-21,14,0),hd=(13,-8,0),ar=(99,-10,-10),er=(5,0,1),al=(-19,3,-29),legs=24)
coil=P(ch=(3,-43,-16),hd=(2,23,4),ar=(68,-12,42),er=(60,2,4),al=(25,-5,5),legs=32)
impact=P(ch=(-26,39,15),hd=(12,-19,-3),ar=(30,10,-39),er=(25,1,-18),al=(-15,0,-32),legs=39)
low=P(ch=(-18,3,23),hd=(10,1,-9),ar=(14,0,43),er=(29,0,0),al=(3,0,-34),legs=34)
stow=P(ch=(-7,16,2),hd=(-14,-15,-2),ar=(47,0,-30),er=(60,0,-32),al=(13,0,-7),el=(28,0,0))
clips=[
 ('idle_sword',60,True,[(0,ready),(60,ready)],{}),
 ('run_sword',10,True,[(0,ready),(10,ready)],{0:'FOOT_L_CONTACT',5:'FOOT_R_CONTACT'}),
 ('slash_1',23,False,[(0,ready),(7,a),(13,bpose),(17,bpose),(23,ready)],{11:'SWING',13:'IMPACT_CUE'}),
 ('slash_2',26,False,[(0,ready),(6,bpose),(13,sweep),(18,sweep),(26,ready)],{10:'SWING',13:'IMPACT_CUE'}),
 ('slash_3',29,False,[(0,ready),(9,a),(14,thrust),(18,thrust),(29,ready)],{11:'ADVANCE_CUE',14:'IMPACT_CUE'}),
 ('heavy_break',43,False,[(0,ready),(13,coil),(21,dict(coil,Hips=(0,-33,0))),(27,dict(impact,Hips=(0,31,0))),(33,impact),(43,ready)],{13:'CHARGE',24:'SWING',27:'IMPACT_CUE'}),
 ('dodge_jade',21,False,[(0,ready),(4,dict(low,Chest=(-11,0,-13))),(9,low),(15,dict(low,Chest=(-6,0,6))),(21,ready)],{4:'DODGE_BEGIN',15:'RECOVER'}),
 ('water_walk',18,True,[(0,ready),(18,ready)],{0:'WATER_TAP_L',9:'WATER_TAP_R'}),
 ('sheath_sword',48,False,[(0,ready),(9,sweep),(18,stow),(35,stow),(48,{})],{19:'SCABBARD_ALIGN',36:'SHEATH_SEATED'})]
def channel(a,i,path,ff,vs):
 s=len(a['samplers']);a['samplers'].append(dict(input=acc(np.asarray(ff)/30,'SCALAR'),output=acc(vs,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'));a['channels'].append(dict(sampler=s,target=dict(node=i,path=path)))
def qmatrix(m):
 # Unit quaternion via the symmetric eigenvalue formulation, including 180 degree turns.
 k=np.array([[m[0,0]-m[1,1]-m[2,2],m[0,1]+m[1,0],m[0,2]+m[2,0],m[2,1]-m[1,2]],[0,m[1,1]-m[0,0]-m[2,2],m[1,2]+m[2,1],m[0,2]-m[2,0]],[0,0,m[2,2]-m[0,0]-m[1,1],m[1,0]-m[0,1]],[0,0,0,m.trace()]])
 return np.linalg.eigh(k+np.triu(k,1).T)[1][:,-1]
def rotmat(deg):
 rr=np.zeros((len(N),3));rr[idx['Root']]=deg;return au.fk(rr,rr*0)[0][idx['Root']]
manifest=[]
for name,end,loop,keys,events in clips:
 a0=dict(name=name,samplers=[],channels=[]);rs=[];ts=[];wp=[];wq=[];ss=[];hs=[]
 for f in range(end+1):
  u=f/end;ang=2*math.pi*u;wave=math.sin(ang)
  p=au.mix(keys,f)
  if name=='run_sword':
   p=au.gait(u,True);p.update(UpperArmR=[13+9*wave,-8,24],ForearmR=[48-6*wave,0,-9])
  if name=='water_walk':
   p=P(ch=(-16,3*wave,3*wave),hd=(10,0,-2*wave),ar=(8+8*wave,-4,53),er=(16,0,4),al=(12-9*wave,0,-56),el=(13,0,-5))
   for side,sg in [('L',1),('R',-1)]:
    c=sg*math.cos(ang);p['Thigh'+side]=[15-19*c,0,3*sg];p['Shin'+side]=[-20+20*c,0,0];p['Foot'+side]=[-19-8*c,0,0];p['Skirt'+side]=[9-11*c,0,0]
  r=np.array([p.get(k,[0,0,0]) for k in N],float);t=np.zeros_like(r);r[idx['FingersR'],0]=40;r[idx['ThumbR'],1]=12
  if name=='idle_sword':r[idx['Chest'],0]+=1.25*wave;r[idx['Head'],1]+=1.7*wave
  for k,amp in [('Ponytail',3),('PonyTip',5),('RibbonL',5),('RibbonR',4),('RibbonTipL',7),('RibbonTipR',6),('Cape',3),('CapeHem',6),('Tassel',2)]:
   r[idx[k],0]+=amp*(.28 if name=='idle_sword' else 1)*math.sin(ang-.48)
   if name=='water_walk':r[idx[k],0]-=amp*2.1
   if name=='dodge_jade':r[idx[k],2]+=amp*1.6*math.sin(math.pi*u)
  if name=='sheath_sword' and f>=14:
   w,o=au.fk(r,t);hip=idx['Hips'];sw=w[hip]@rotmat(srot);dist=np.interp(f,[14,19,36,48],[.83,.83,0,0]);target=o[hip]+w[hip]@(np.array(spos)*16)+sw@np.array([0,0,dist*16]);strength=np.interp(f,[14,20,36,48],[0,.84,1,0]);au.armreach(r,t,target,strength)
  w,o=au.fk(r,t);bot=min((pts@w[idx[k],1]+o[idx[k],1]).min() for k,pts in au.hulls.items());t[idx['Hips'],1]=au.floor-bot+(1.15*math.sin(ang)**2 if name=='water_walk' else 0)
  rs.append(r);ts.append(t)
  rr=rotmat([0,0,0]);pp=np.zeros(3)
  if name=='sheath_sword':
   hand=idx['HandR'];hip=idx['Hips'];sw=w[hip]@rotmat(srot);sp=o[hip]/16+w[hip]@spos;hp=o[hand]/16+w[hand]@rpos
   dist=np.interp(f,[0,19,36,48],[.83,.83,0,0]);alpha=np.clip((f-12)/7,0,1);alpha=alpha*alpha*(3-2*alpha)
   pp=alpha*(w[hand].T@(sp+sw@np.array([0,0,dist])-hp))
   qq=qmatrix(w[hand].T@sw)
   if qq[3]<0:qq=-qq
   qq=np.array([0,0,0,1])*(1-alpha)+alpha*qq;qq/=np.linalg.norm(qq)
  else:qq=np.array([0,0,0,1.])
  wp.append(pp);wq.append(qq);equipped=name!='water_walk' and not(name=='sheath_sword' and f>=36);ss.append([int(equipped)]*3);hs.append([int(not equipped)]*3)
 for i,n in enumerate(N):
  for k,v in [('rotation',quat(np.array(rs)[:,i])),('translation',np.array(ts)[:,i]/16+neutral.get(n,{}).get('translation',[0,0,0]))]:
   static=np.allclose(v,v[0]);ff=[0,end] if static else list(range(end+1));channel(a0,node[n],k,ff,v[ff])
 for key,values in [('translation',wp),('rotation',wq),('scale',ss)]:channel(a0,node['blade_in_hand'],key,range(end+1),values)
 channel(a0,node['sheathed_hilt'],'scale',range(end+1),hs)
 for s in a0['samplers'][-2:]:s['interpolation']='STEP'
 g['animations'].append(a0);manifest.append(dict(name=name,duration=end/30,fps=30,frame_range=[0,end],loop=loop,keyframes=[f for f,_ in keys] if name not in ('water_walk','run_sword','idle_sword') else list(range(end+1)),events=events))
save(D/'GuSuchuan-rig-v2.glb',g,buf)
# Repack the standalone weapon without any hero geometry or skeleton.
original=g;g=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name='gu_jian_template',mesh=0)],meshes=[],accessors=[],bufferViews=[],materials=[original['materials'][mat]]);buf=bytearray();mat=0;mesh('gu_jian_template',hilt+blade);save(D/'gu_jian_template.glb',g,buf)
aliases={'root':'Root','pelvis':'Hips','torso':'Chest','head':'Head','cape':'Cape','arm_l':'UpperArmL','arm_r':'UpperArmR','forearm_l':'ForearmL','forearm_r':'ForearmR','leg_l':'ThighL','leg_r':'ThighR','shin_l':'ShinL','shin_r':'ShinR'}
m=dict(asset='YC-RIG-001A',model='GuSuchuan-rig-v2.glb',sha256=sha(D/'GuSuchuan-rig-v2.glb'),base_sha256=sha(src),template='gu_jian_template.glb',template_sha256=sha(D/'gu_jian_template.glb'),scale_to_H=.413054415,visual_y_offset_H=.039501042,visual_yaw_deg=180,aliases=aliases,joints=[original['nodes'][i]['name'] for i in original['skins'][0]['joints']],sockets={'socket_weapon_r':dict(parent='HandR',translation=rpos,rotation_xyz_degrees=[0,0,0]),'socket_scabbard_back':dict(parent='Hips',translation=spos,rotation_xyz_degrees=srot)},socket_units='local GLB units; sword grip at origin, tip toward -Z',clips=manifest,root_motion=False,lua='local n = assert(Dora.Model3D("assets/characters/gu_suchuan_rig_v2/GuSuchuan-rig-v2.glb")); n.scale = Dora.Vec3(.413054415,.413054415,.413054415); n.angleY=180; n.position=Dora.Vec3(0,.039501042,0); visualParent:addChild(n); n:play("idle_sword",true)')
(D/'manifest.json').write_text(json.dumps(m,indent=2),encoding='utf8')

