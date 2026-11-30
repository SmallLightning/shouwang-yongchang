from library import *
import numpy as np, argparse
CORE=read(P/'templates/core.json');EXT=read(P/'templates/hero-extensions.json');REG=read(P/'templates/regions.json')
SETS={'A':'body head_boy hair_A outfit_A shoe_A belt','B':'body head_youth hair_B outfit_B shoe_B bracers jade cape','C':'body head_boy hair_C outfit_C shoe_C hairband belt bracers','Hero':'body head_youth hair_C outfit_B@2 shoe_A cape jade hairband bracers belt'}
def uid(n):return str(uuid.uuid5(uuid.NAMESPACE_URL,'r1/'+n))
def need(ok,msg):
 if not ok:raise ValueError(msg)
def build(name,keys,hero=False):
 dest=P/'assembled'/name;dest.mkdir(parents=True,exist_ok=True);items=[];slots=set()
 for key in keys:
  id,_,v=key.partition('@');q=P/'modules'/id/(v or '1');m=read(q/'module.json');need(m['id']==id and m['version']==(v or '1'),'module identity');need(m['slot'] not in slots,'duplicate slot '+m['slot']);slots.add(m['slot']);need(m['layer']==({'body':0,'head':0,'outfit':1,'shoes':1,'hair':1}.get(m['slot'],2)),'layer mismatch');b=read(q/m['model']);need(skeleton(b)==CORE,'core contract mismatch '+key);need(m['skeleton']=='yc-core-fit-004-r01' and m['compatible_body']=='yc-fit-004-r01','body/schema mismatch');need(len(m['textures'])==len(b['textures'])==1 and m['textures'][0]['mode']=='opaque','opaque single-local-texture contract');im=Image.open(q/m['textures'][0]['file']).convert('RGBA');need(im.size==(b['resolution']['width'],b['resolution']['height']),'UV size');need(im.getchannel('A').getextrema()==(255,255),'transparency requires separate material');items.append((m,b,im))
 hides={};required=set()
 for m,b,_ in items:
  need(set(m['requires'])<=slots,'missing dependency');need(set(m['covers']+m['retain'])<=REG.keys(),'invalid region');required.update(m['retain'])
  for r in m['covers']:
   need(r not in hides,'competing replacement');need(any(e['name']==m['replacements'].get(r) for e in b['elements']),'missing transition geometry');hides[r]=m['id']
 need(not required.intersection(hides),'protected region');items.sort(key=lambda t:(t[0]['id'],t[0]['version']))
 width=256;x=y=row=0;records={};pad=2
 for m,b,im in items:
  w,h=im.size;need(w+4<=width,'oversize tile')
  if x+w+4>width:x=0;y+=row;row=0
  records[m['id']]=dict(x=x+2,y=y+2,w=w,h=h,version=m['version'],texture=m['textures'][0]['id']);x+=w+4;row=max(row,h+4)
 H=2**math.ceil(math.log2(y+row));atlas=Image.new('RGBA',(width,H),(0,0,0,255))
 result=read(P/'templates/humanoid_base.bbmodel');g,ns,pa,_=index(result);result['elements']=[];result['groups']=[g[t['uuid']] for n,t in ns.items() if '~' not in n]
 for n,t in ns.items():t['children']=[c for c in t['children'] if isinstance(c,dict) and '~' not in g[c['uuid']]['name']]
 deleted=[];imported_ids={v["uuid"] for v in result["groups"]}
 for m,b,im in items:
  rec=records[m['id']];dx,dy=rec['x'],rec['y'];atlas.paste(Image.fromarray(np.pad(np.asarray(im),((2,2),(2,2),(0,0)),mode='edge')),(dx-2,dy-2));gg,nn,pp,_=index(b);by={e['uuid']:e for e in b['elements']}
  for n,t in nn.items():
   if '~' not in n or not t['children']:continue
   need(t['uuid'] not in imported_ids,'asset group UUID collision');imported_ids.add(t['uuid']);need(gg[t['uuid']]['origin']==CORE[pp[n]]['origin'] and not any(gg[t['uuid']].get('rotation',[0,0,0])),'wrong module attachment');result['groups'].append(gg[t['uuid']]);ns[pp[n]]['children'].append(t)
   for eid in t['children'][:]:
    need(eid not in imported_ids,'asset element UUID collision');imported_ids.add(eid);e=by[eid];rn=next((r for r,id in REG.items() if id==eid),None)
    if rn in hides:t['children'].remove(eid);deleted.append(dict(region=rn,uuid=eid,covered_by=hides[rn],triangles=12));continue
    for f in e['faces'].values():
     u,v,U,V=f['uv'];need(0<=min(u,U)<=max(u,U)<=im.width and 0<=min(v,V)<=max(v,V)<=im.height,'invalid UV');f['uv']=[u+dx,v+dy,U+dx,V+dy]
    result['elements'].append(e)
  need(atlas.crop((dx,dy,dx+im.width,dy+im.height)).tobytes()==im.tobytes(),'texel loss')
 result['name']=name;embed(result,atlas,'assembled/'+name);atlas.save(dest/'atlas.png')
 if hero:
  gs,nodes,parents,owners=index(result);lookup={e['uuid']:e for e in result['elements']}
  for n,ct in EXT.items():
   group=dict(name=n,uuid=uid(n),origin=ct['origin'],rotation=[0,0,0],children=[],export=True,visibility=True);result['groups'].append(group);node={'uuid':uid(n),'children':[]};nodes[ct['parent']]['children'].append(node);nodes[n]=node
  def assign(e,n):nodes[owners[e['uuid']]]['children'].remove(e['uuid']);nodes[n]['children'].append(e['uuid'])
  for e in list(result['elements']):
   n=e['name']
   if n in ('tail3','tail4'):assign(e,'PonyTip')
   if n.startswith('Cape/back') or n=='Cape/woven hem':assign(e,'CapeHem')
   if n=='thumb' and e['origin'][0]>0:assign(e,'ThumbR')
  def piece(template,n,bn,c,size,matface=None):
   e=copy.deepcopy(next(e for e in result['elements'] if e['name']==template));e.update(name=n,uuid=uid(n),origin=c,rotation=[0,0,0],**{'from':[x-d/2 for x,d in zip(c,size)],'to':[x+d/2 for x,d in zip(c,size)]});nodes[bn]['children'].append(e['uuid']);result['elements'].append(e)
  for l,s in [('R',1),('L',-1)]:
   piece('ribbon','ribbon upper '+l,'Ribbon'+l,[s*2.35,31.4,3.65],[.58,3.6,.47]);piece('ribbon','ribbon tip '+l,'RibbonTip'+l,[s*2.35,28.5,3.65],[.55,2.3,.45])
  piece('ribbon','jade silk','JadeTassel',[-1.55,18.32,-2.35],[.31,.95,.26]);piece('palm','finger pads','FingersR',[5.13,12.53,-.48],[1.1,.51,1.38])
 # Two diagnostic poses use the same offline channels on all assemblies.
 for an,tracks in [('CrossArms',{'UpperArmR':[55,0,-28],'UpperArmL':[55,0,28],'ForearmR':[73,18,0],'ForearmL':[69,-18,0]}),('DeepBend',{'ThighR':[68,0,0],'ShinR':[-96,0,0],'ThighL':[50,0,0],'ShinL':[-80,0,0],'SkirtR':[36,0,0],'SkirtL':[32,0,0]})]:
  ac=dict(name=an,uuid=uid(an),length=1,loop='loop',animators={});gg,nn,_,_=index(result)
  for n,vs in tracks.items():ac['animators'][nn[n]['uuid']]={'type':'bone','name':n,'keyframes':[dict(uuid=uid(an+n+str(i)),time=i/2,channel='rotation',interpolation='linear',data_points=[dict(zip('xyz',map(str,vs if i==1 else [0]*3)))]) for i in range(3)]}
  result['animations'].append(ac)
 write(dest/'model.bbmodel',result);write(dest/'packing.json',dict(inputs=keys,atlas=[width,H],fill=sum(r['w']*r['h'] for r in records.values())/(width*H),placements=records,removed=deleted))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--name');p.add_argument('--modules',nargs='+');p.add_argument('--hero',action='store_true');a=p.parse_args()
 if a.name:build(a.name,a.modules,a.hero)
 else:
  for n,ss in SETS.items():build(n,ss.split(),n=='Hero')
