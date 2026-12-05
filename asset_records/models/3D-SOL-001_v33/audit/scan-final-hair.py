
"""Audit the six eye and brow meshes throughout the seven runtime actions."""
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import runpy
import sys

import numpy as np
from PIL import Image

repo, reference, runtime, output=map(Path,sys.argv[1:])
base=repo/"asset_records/models/3D-VMD-008_v01/runtime-attachment-v01"
fixture=runpy.run_path(str(base/"equipment-follow/build-equipment-follow.py"))["fixture"]
rig=runpy.run_path(str(repo/"asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
crossings=runpy.run_path(str(base/"equipped-walk-v04/check-equipped-crossings.py"))
crossings["positive_control"]()
hit=crossings["overlaps"]
clothes=repo/"asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01"
self_check=runpy.run_path(str(clothes/"quiver-profile-v06/check-ribbon-seams.py"))["self_check"]

def read(path):
    m=object.__new__(rig["Model"])
    m.doc,m.data=fixture.read_glb(path)
    m.nodes=m.doc["nodes"]
    m.ids={n["name"]:i for i,n in enumerate(m.nodes)}
    m.parents={child:i for i,n in enumerate(m.nodes) for child in n.get("children",[])}
    return m

def key(m,i):
    name=m.nodes[i]["name"]
    return key(m,m.parents[i])+"/"+name if i in m.parents else name

def tracks(m):
    r={}
    for clip in m.doc["animations"]:
        for ch in clip["channels"]:
            t=ch["target"]
            s=clip["samplers"][ch["sampler"]]
            r[clip["name"],key(m,t["node"]),t["path"]]=(
                s["interpolation"],m.acc(s["input"]).tobytes(),m.acc(s["output"]).tobytes())
    return r

def assets(m):
    r={}
    for t in m.doc["textures"]:
        im=m.doc["images"][t["source"]]
        bv=m.doc["bufferViews"][im["bufferView"]]
        k=bv.get("byteOffset",0)
        a=Image.open(io.BytesIO(m.data[k:k+bv["byteLength"]])).convert("RGBA")
        r[t["name"]]=hashlib.sha256(a.tobytes()).hexdigest()
    return r

def arrays(m,id):
    p,=m.doc["meshes"][m.nodes[id]["mesh"]]["primitives"]
    return (m.acc(p["indices"]).astype(int).reshape(-1,3),
            {n:m.acc(v) for n,v in p["attributes"].items()},
            tuple({n:m.acc(v) for n,v in target.items()} for target in p.get("targets",())))

input_hashes={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in (reference,runtime)}
old,new=map(read,(reference,runtime))
nodes={m:{key(m,i):i for i in range(len(m.nodes))} for m in (old,new)}
names=nodes[old].keys()-nodes[new].keys()
assert not names
assert nodes[new].keys()==nodes[old].keys()
assert tracks(old)==tracks(new) and len(tracks(new))==78
assert assets(old)==assets(new) and len(assets(new))==5
fringes={f"fringe {side} {part}" for part in ("crown","run","tip") for side in ("left","right")}
allow=fringes|{"crown inner","crown uplift","crown ridge","left upper contour","right upper contour","left side temple","right side temple","left side taper","right side taper","occiput","occiput middle","rear crown cap","part left crest","part right crest","left swept lock","right swept lock"}
source_diffs={}
for tag in ("NEUTRAL","PEAK"):
 op,=reference.parent.glob("*_"+tag+"_EDITABLE.bbmodel")
 npth,=runtime.parent.glob("*_"+tag+"_EDITABLE.bbmodel")
 b,a=(json.loads(p.read_bytes()) for p in (op,npth))
 assert a.keys()==b.keys()
 assert all(a[k]==b[k] for k in a if k!="elements"), sorted(k for k in a if k!="elements" and a[k]!=b[k])
 u={e["uuid"]:e for e in a["elements"]};v={e["uuid"]:e for e in b["elements"]}
 assert len(u)==len(v)==len(a["elements"]) and u.keys()==v.keys()
 labels=sorted(u[k]["name"] for k in u if u[k]!=v[k])
 assert all(u[k]["origin"]==v[k]["origin"] and u[k]["name"]==v[k]["name"] for k in u)
 source_diffs[tag]={"old_sha256":hashlib.sha256(op.read_bytes()).hexdigest(),"new_sha256":hashlib.sha256(npth.read_bytes()).hexdigest(),"changed_UUIDs":{u[k]["name"]:k for k in u if u[k]!=v[k]}}
 assert fringes<=set(labels)-{"face block","scalp inset"}<=allow and {"face block","scalp inset"}<=set(labels),(tag,labels,allow)
assert source_diffs["NEUTRAL"]["changed_UUIDs"]==source_diffs["PEAK"]["changed_UUIDs"]
edited=set(source_diffs["NEUTRAL"]["changed_UUIDs"])-{"face block","scalp inset"}
print("Actual editable changes",sorted(edited),flush=True)
geometry={m:{} for m in (old,new)}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for m in (old,new):
 for path,idx in nodes[m].items():
  if "mesh" not in m.nodes[idx]: continue
  f,v,d=arrays(m,idx)
  geometry[m][path]=(idx,v["POSITION"][f].astype(float),d[0]["POSITION"][f].astype(float) if d else None)
assert len(geometry[old])==len(geometry[new])==120
for path,j in nodes[new].items():
 leaf=path.rsplit("/",1)[-1];i=nodes[old][path];a,b=old.nodes[i],new.nodes[j]
 for attr,initial in (("translation",[0,0,0]),("rotation",[0,0,0,1]),("scale",[1,1,1])):
  if attr=="rotation" and leaf in edited:
   assert np.allclose(b.get(attr,initial),initial,atol=1e-7,rtol=0),path
  else:
   assert np.allclose(a.get(attr,initial),b.get(attr,initial),atol=1e-7,rtol=0),path
 if "mesh" not in a: continue
 x,y=arrays(old,i),arrays(new,j)
 pa=old.doc['meshes'][a['mesh']]['primitives'][0];pb=new.doc['meshes'][b['mesh']]['primitives'][0]
 assert pa.get('material')==pb.get('material') and pa.get('mode')==pb.get('mode'),path
 if leaf in {"face block","scalp inset"}:continue
 if leaf in edited:
  assert not np.array_equal(x[1]['POSITION'],y[1]['POSITION']),path
  continue
 assert np.array_equal(x[0],y[0]),path
 assert x[1].keys()==y[1].keys() and all(np.array_equal(v,y[1][k]) for k,v in x[1].items()),path
 assert len(x[2])==len(y[2]),path
 assert all(r.keys()==s.keys() and all(np.array_equal(v,s[k]) for k,v in r.items()) for r,s in zip(x[2],y[2],strict=True)),path
assert old.doc['materials']==new.doc['materials']
def coplanar_overlaps(tri):
 def cross2(a,b):return float(a[0]*b[1]-a[1]*b[0])
 def clipped_area(p,q):
  sign=1 if cross2(q[1]-q[0],q[2]-q[0])>=0 else -1
  pts=list(p)
  for a,b in zip(q,np.roll(q,-1,axis=0)):
   if not pts: return 0.
   out=[];prev=pts[-1];sp=sign*cross2(b-a,prev-a)
   for curr in pts:
    sc=sign*cross2(b-a,curr-a)
    if sc*sp<0:out.append(prev+(curr-prev)*sp/(sp-sc))
    if sc>=0:out.append(curr)
    prev,sp=curr,sc
   pts=out
  return abs(sum(cross2(p-pts[0],q-pts[0]) for p,q in zip(pts[1:],pts[2:])))*.5 if len(pts)>2 else 0.
 ut=np.array([[0.,0.],[2.,0.],[0.,2.]])
 assert abs(clipped_area(ut,ut)-2.)<1e-8 and clipped_area(ut,ut+2.)==0
 pairs=hit(tri,tri)[1]
 normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);normals/=np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-20)
 problems=[]
 for i,j in pairs:
  if j<=i: continue
  v,w=tri[i],tri[j];n=normals[i]
  if abs(normals[j]@n)<1-1e-9 or max(abs((w-v[0])@n))>2e-8:continue
  axes=np.delete(np.arange(3),np.argmax(abs(n)))
  area=clipped_area(v[:,axes],w[:,axes])
  if area>1e-10:problems.append(dict(triangles=[int(i),int(j)],projected_common_area=area))
 return problems
def closed(tri):
 unique,inverse=np.unique(np.round(tri.reshape(-1,3),9),axis=0,return_inverse=True); faces=inverse.reshape(-1,3)
 edges=Counter((int(i),int(j)) for t in faces for i,j in zip(t,np.roll(t,-1),strict=True))
 volume=np.einsum("ij,ij->i",unique[faces[:,0]],np.cross(unique[faces[:,1]],unique[faces[:,2]])).sum()/6
 lengths=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
 vertex_links={}
 for f in faces:
  for h,v in enumerate(f):
   links=vertex_links.setdefault(v,{})
   u,z=f[(h+1)%3],f[(h+2)%3];links.setdefault(u,set()).add(z);links.setdefault(z,set()).add(u)
 def connected(g):
  todo=[next(iter(g))];visited=set()
  while todo:
   h=todo.pop()
   if h in visited:continue
   visited.add(h);todo.extend(g[h]-visited)
  return len(visited)==len(g)
 whole={v:set(p) for v,p in vertex_links.items()}
 manifold=connected(whole) and all(connected(links) and all(len(s)==2 for s in links.values()) for links in vertex_links.values())
 return dict(connected_vertex_fans=bool(manifold),valid=bool(manifold and volume>0 and min(lengths)>1e-9 and len(unique)-len(edges)//2+len(faces)==2 and all(v==1 and edges[j,i]==1 for (i,j),v in edges.items())),coplanar_positive_areas=coplanar_overlaps(tri),welded_vertices=len(unique),triangles=len(faces),euler=len(unique)-len(edges)//2+len(faces),
  consistent_paired_edges=bool(all(v==1 and edges[j,i]==1 for (i,j),v in edges.items())),
  min_double_area=float(min(lengths)),oriented_volume=float(volume),self_crossings=self_check(tri,hit)["unintended_transverse_pairs"])
paths=sorted(geometry[new]); names=[x.split("/")[-1] for x in paths]; focus=[i for i,n in enumerate(names) if n in edited]
assert len(focus)==len(edited)
pairs=[(i,j) for i in focus for j in range(len(paths)) if i!=j and (j not in focus or j>i)]
assert len(pairs)==len(focus)*(len(paths)-len(focus))+(len(focus)*(len(focus)-1))//2
left,right=np.array(pairs).T
results={}; rec={names[i]:closed(geometry[new][paths[i]][1]) for i in focus}
print("Topology",json.dumps(rec),flush=True)
joints={};verts={};offsets={};bounds={};static={};local_cache={}
for m in (old,new):
 joints[m]=np.array([geometry[m][p][0] for p in paths])
 verts[m]=[geometry[m][p][1] for p in paths]; offsets[m]=[geometry[m][p][2] for p in paths]
 bounds[m]=np.array([(t.min(axis=(0,1)),t.max(axis=(0,1))) for t in verts[m]])
 static[m]={};local_cache[m]={}
def ranges(idx):
 r=[]
 for v in idx:
  if r and v==r[-1][1]+1:r[-1][1]=int(v)
  else:r.append([int(v),int(v)])
 return r
for act in new.doc["animations"]:
 clip=act["name"];stats={m:{p:[] for p in pairs} for m in (old,new)};lookup={}
 for m in (old,new):
  cv=m.curves(clip)
  duration=max(float(t[-1]) for vv in cv.values() for t,y in vv.values())
  assert abs(duration-1)<1e-7
  wr={int(idx):cs["weights"] for idx,cs in cv.items() if "weights" in cs}
  assert all(c.get('interpolation','LINEAR')=='LINEAR' for c in [t for a in m.doc["animations"] if a["name"]==clip for t in a["samplers"]])
  for phase,t in enumerate(np.linspace(0,duration,481)):
   W=m.world(cv,float(t))
   mats=np.array([W[j] for j in joints[m]]);rot=mats[:,:3,:3];tr=mats[:,:3,3]
   box=bounds[m].copy()
   change={}
   for h,(j,delta) in enumerate(zip(joints[m],offsets[m])):
    if delta is None:continue
    wtime,val=wr[int(j)]
    weight=float(np.interp(t,wtime,val.ravel()))
    if weight:
     points=verts[m][h]+weight*delta;box[h]=[points.min((0,1)),points.max((0,1))];change[h]=points
   centers=np.einsum("ijk,ik->ij",rot,box.mean(axis=1))+tr
   radii=np.einsum("ijk,ik->ij",np.abs(rot),(box[:,1]-box[:,0])/2)
   alive=np.flatnonzero(np.all(np.abs(centers[left]-centers[right])<=(radii[left]+radii[right])+1e-8,axis=1))
   for k in alive:
    f,g=pairs[k]
    # Compare relative affine transforms. Quantization only deduplicates the identical local pose
    # at 1e-12, five orders below the transverse-intersection tolerance.
    relative=np.linalg.solve(mats[f],mats[g]);key=(f,g,tuple(relative[:3,:].round(12).flat))
    if g not in change and key in local_cache[m]:
     result=local_cache[m][key]
    else:
     geom=change.get(g,verts[m][g])@relative[:3,:3].T+relative[:3,3]
     result=bool(len(hit(verts[m][f],geom)[0]))
     if g not in change:local_cache[m][key]=result
    if result:stats[m][f,g].append(phase)
 summary={}
 for f,g in pairs:
  x,y=(stats[m][f,g] for m in (old,new));add=sorted(set(y)-set(x))
  if not x and not y:continue
  p=paths[g];n=names[g]
  category=('hair_to_hair' if '/HairRoot/' in p or '/Ponytail/' in p else 'forehead_root' if n in ('face block','scalp inset') else 'eyes_or_brows' if n.startswith(('eye ','brow ')) else 'external')
  summary[paths[f]+' | '+p]=dict(category=category,old=ranges(x),new=ranges(y),added=ranges(add))
 print(clip,{t:sum(len(v['added'])>0 for v in summary.values() if v['category']==t) for t in ('hair_to_hair','forehead_root','eyes_or_brows','external')},flush=True)
 results[clip]=summary
 assert all(sha(p)==digest for p,digest in input_hashes.items())
 output.write_text(json.dumps(dict(reference_sha256=sha(reference),runtime_sha256=sha(runtime),triangle_test='transverse surfaces only; no blanket screen-space assertion',range_format='inclusive indices 0..480 at 1/480-s intervals; omitted pairs were negative in old and new',verified_editable_sources=source_diffs,unchanged_other_meshes=len(paths)-len(focus)-2,also_modified_face_and_scalp=["face block","scalp inset"],edited_meshes=len(focus),total_meshes=120,unchanged_animation_tracks=78,unchanged_decoded_textures=assets(new),samples_per_clip=481,pairs_per_clip=len(pairs),topology=rec,actions=results),indent=2)+'\n',encoding='utf-8')
