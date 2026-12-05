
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
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert old.doc["materials"]==new.doc["materials"] and old.doc.get("samplers")==new.doc.get("samplers")
assert old.doc["textures"]==new.doc["textures"]
for l,r in zip(old.doc["images"],new.doc["images"],strict=True):
 assert {k:v for k,v in l.items() if k!="bufferView"}=={k:v for k,v in r.items() if k!="bufferView"}
result={"reference_sha256":sha(reference),"runtime_sha256":sha(runtime),"unchanged_tracks":len(tracks(new)),"decoded_RGBA_sha256":assets(new),"verified_editable":{}}
for tag in ("NEUTRAL","PEAK"):
 o,=reference.parent.glob("*_"+tag+"_EDITABLE.bbmodel");n,=runtime.parent.glob("*_"+tag+"_EDITABLE.bbmodel")
 a,b=(json.loads(p.read_bytes()) for p in (o,n))
 assert a.keys()==b.keys() and all(a[k]==b[k] for k in a if k!="elements")
 u={e["uuid"]:e for e in a["elements"]};v={e["uuid"]:e for e in b["elements"]}
 assert list(u)==list(v)
 delta={v[k]["name"]:k for k in u if u[k]!=v[k]};assert set(delta)=={"face block","scalp inset"},delta
 for name,uuid in delta.items():
  x,y=u[uuid],v[uuid]
  vals={k for k in x.keys()|y.keys() if x.get(k)!=y.get(k)}
  assert vals<=({"faces"} if name=="scalp inset" else {"faces","vertices"}),(name,vals)
 result["verified_editable"][tag]=dict(old=sha(o),new=sha(n),changed_UUIDs=delta)
paths=sorted(nodes[new]);changed=[];same=[];same_occ=[]
for path in paths:
 i,j=nodes[old][path],nodes[new][path];u,v=old.nodes[i],new.nodes[j]
 assert {k:z for k,z in u.items() if k not in ("mesh","children")}=={k:z for k,z in v.items() if k not in ("mesh","children")},path
 if "mesh" not in u:continue
 aa=old.doc["meshes"][u["mesh"]];bb=new.doc["meshes"][v["mesh"]]
 assert {k:z for k,z in aa.items() if k!="primitives"}=={k:z for k,z in bb.items() if k!="primitives"}
 p,q=aa["primitives"][0],bb["primitives"][0];assert p.get("mode")==q.get("mode") and p.get("material")==q.get("material")
 x,y=arrays(old,i),arrays(new,j);assert len(x[2])==len(y[2]) and all(rr.keys()==ss.keys() and all(np.array_equal(v,ss[k]) for k,v in rr.items()) for rr,ss in zip(x[2],y[2]))
 assert x[1].keys()==y[1].keys()
 if np.array_equal(x[0],y[0]) and all(np.array_equal(z,y[1][k]) for k,z in x[1].items()):same.append(path);continue
 name=path.rsplit('/',1)[-1];changed.append(name)
 if name=="scalp inset":
  for attr in ("NORMAL","POSITION"):
   assert np.array_equal(x[1][attr][x[0]],y[1][attr][y[0]]),(name,attr)
  result["scalp"]={"triangle_positions_same":True,"triangle_normals_same":True,"changed_uv_corners":np.count_nonzero(np.any(x[1]["TEXCOORD_0"][x[0]]!=y[1]["TEXCOORD_0"][y[0]],axis=-1)).item(),"bounds_same":True}
assert len(same)==118 and set(changed)=={"face block","scalp inset"}
result["unchanged_mesh_count"]=len(same);result["unchanged_mesh_paths"]=same
i,j=old.ids["face block"],new.ids["face block"];oa,na=arrays(old,i),arrays(new,j)
ot=oa[1]["POSITION"][oa[0]].astype(float);nt=na[1]["POSITION"][na[0]].astype(float)
on=oa[1]["NORMAL"][oa[0]].astype(float);nn=na[1]["NORMAL"][na[0]].astype(float)
def unit(n):
 return n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-28)
gn=lambda t:unit(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]))
def area(t):return .5*np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)
def cross2(a,b):return float(a[0]*b[1]-a[1]*b[0])
def overlap(p,q):
 sign=1 if cross2(q[1]-q[0],q[2]-q[0])>=0 else -1;pts=list(p)
 for a,b in zip(q,np.roll(q,-1,axis=0)):
  if not pts:return 0
  out=[];prev=pts[-1];sp=sign*cross2(b-a,prev-a)
  for curr in pts:
   sc=sign*cross2(b-a,curr-a)
   if sc*sp<0:out.append(prev+(curr-prev)*sp/(sp-sc))
   if sc>=0:out.append(curr)
   prev,sp=curr,sc
  pts=out
 return abs(sum(cross2(p-pts[0],q-pts[0]) for p,q in zip(pts[1:],pts[2:])))*.5 if len(pts)>2 else 0.
control=np.array([[0.,0.],[1.,0.],[0.,1.]])
assert overlap(control,control)==.5 and overlap(control,control+2)==0
ng0,ng1=gn(ot),gn(nt);avecs=area(ot);area_new=area(nt)
mapping={i:[] for i in range(len(ot))};barys={};plane_errors=[];normal_errors=[];weight_excess=[];degs=[];closest=[]
for k,t in enumerate(nt):
 cand=[]
 for h,q in enumerate(ot):
  if ng1[k]@ng0[h]<.999:continue
  dev=max(abs((t-q[0])@ng0[h]))
  if dev>6e-8:continue
  w=np.linalg.lstsq((q[1:]-q[0]).T,(t-q[0]).T,rcond=None)[0].T
  w=np.column_stack((1-w.sum(axis=1),w));f=max(0.,-w.min(),w.max()-1)
  if f<2e-5:cand.append((dev+f,h,w,dev,f))
 assert len(cand)==1,(k,[(x[1],x[3:]) for x in cand])
 _,h,weights,dev,excess=cand[0];mapping[h].append(k);barys[k]=weights[:,1:];plane_errors.append(dev);weight_excess.append(excess)
 srcnorm=unit(weights@on[h]);normal_errors.append(float(abs(srcnorm-nn[k]).max()))
 degs.append(float(np.arccos(np.clip(ng1[k]@ng0[h],-1,1))*180/np.pi))
 closest.append(float(np.max(np.linalg.norm(t-weights@ot[h],axis=1))))
coverage=[];maxover=0.
for h,parts in mapping.items():
 assert parts,h
 residual=abs(sum(area_new[k] for k in parts)-avecs[h]);over=0
 for n,k in enumerate(parts):
  for l in parts[n+1:]:over=max(over,2*avecs[h]*overlap(barys[k],barys[l]))
 maxover=max(over,maxover);coverage.append(dict(prior=h,new=parts,area=float(avecs[h]),abs_area_residual=float(residual),max_sibling_overlap=float(over)))
 assert residual<6e-8 and over<5e-9,(h,residual,over)
def edge_check(tri):
 unique,inv=np.unique(np.round(tri.reshape(-1,3),8),axis=0,return_inverse=True);fs=inv.reshape(-1,3)
 pairs=Counter((int(i),int(j)) for t in fs for i,j in zip(t,np.roll(t,-1)))
 raw={p:v for p,v in pairs.items() if v!=1 or pairs[p[::-1]]!=1}
 split=Counter()
 for (x,y),v in pairs.items():
  start,end=unique[x],unique[y];dd=end-start;ratios=(unique-start)@dd/(dd@dd)
  d=np.linalg.norm(unique-start-ratios[:,None]*dd,axis=1)
  indices=np.flatnonzero((ratios>=-1e-10)&(ratios<=1+1e-10)&(d<2e-8));order=indices[np.argsort(ratios[indices])]
  for a,b in zip(order,order[1:]):split[int(a),int(b)]+=v
 broken=sum(v!=1 or split[p[::-1]]!=1 for p,v in split.items())
 return dict(raw_nonmanifold_directed_edges=len(raw),after_resolving_collinear_vertices_unmatched=broken,raw_welded_vertices=len(unique),raw_edge_examples=[[unique[a].tolist(),unique[b].tolist()] for a,b in list(raw)[:8]])
topo=edge_check(nt);oldtopo=edge_check(ot);bounds=lambda t:[t.min(axis=(0,1)).tolist(),t.max(axis=(0,1)).tolist()]
result['face']=dict(old_triangles=len(ot),new_triangles=len(nt),old_bounds=bounds(ot),new_bounds=bounds(nt),bounds_exact=bounds(ot)==bounds(nt),old_topology=oldtopo,new_topology=topo,old_render_vertices=len(oa[1]['POSITION']),new_render_vertices=len(na[1]['POSITION']),max_off_plane=max(plane_errors),max_vertex_to_barycentric_reconstruction=max(closest),max_barycentric_weight_outside=max(weight_excess),max_face_normal_angle_deg=max(degs),max_vertex_shading_normal_component_delta=max(normal_errors),max_area_residual=max(row['abs_area_residual'] for row in coverage),max_positive_pair_overlap_area=maxover,epsilon_planarity=6.e-8,epsilon_area_residual=6.e-8,epsilon_common_area=5.e-9,coverage=coverage)
assert result['face']['bounds_exact'] and topo['after_resolving_collinear_vertices_unmatched']==0,topo
uv_errors=na[1]["TEXCOORD_0"][na[0]].astype(float);old_uv=oa[1]["TEXCOORD_0"][oa[0]].astype(float)
new_uv_recolored=[];uv_unpainted=[]
for h,parts in mapping.items():
 for k in parts:
  b=barys[k];wt=np.column_stack((1-b.sum(axis=1),b));e=float(abs(wt@old_uv[h]-uv_errors[k]).max())
  (uv_unpainted if e<1.e-6 else new_uv_recolored).append((k,e))
prim=new.doc['meshes'][new.nodes[j]['mesh']]['primitives'][0]
# Scope explicit: verify the rectangular UV footprint of each recolored triangle
# addresses dark already-present pixels, including every interior pixel of the bounding rectangle.
ind=new.doc['materials'][prim['material']]['pbrMetallicRoughness']['baseColorTexture']['index']
im=new.doc['images'][new.doc['textures'][ind]['source']];bv=new.doc['bufferViews'][im['bufferView']]
start=bv.get('byteOffset',0);pix=np.asarray(Image.open(io.BytesIO(new.data[start:start+bv['byteLength']])).convert('RGBA'));hei,wid=pix.shape[:2]
pals=set()
for k,e in new_uv_recolored:
 t=uv_errors[k]*[wid,hei];x0,y0=np.floor(t.min(0)).astype(int);x1,y1=np.floor(t.max(0)).astype(int)
 assert 0<=x0<=x1<wid and 0<=y0<=y1<hei
 pals.update(tuple(map(int,z)) for z in pix[y0:y1+1,x0:x1+1].reshape(-1,4))
assert len(new_uv_recolored)==38 and len(uv_unpainted)==122,(len(new_uv_recolored),len(uv_unpainted))
assert all(max(p[:3])<120 and p[3]==255 for p in pals),pals
result['face']['UV_evidence']=dict(triangles_recolored=len(new_uv_recolored),triangles_with_original_barycentric_uv=len(uv_unpainted),max_retained_UV_abs_error=max(e for _,e in uv_unpainted),dark_target_RGBA_palette=sorted(pals))
assert all(sha(p)==digest for p,digest in input_hashes.items())
output.write_text(json.dumps(result,indent=2)+'\n')
print({k:v for k,v in result['face'].items() if k!='coverage'},flush=True)
print("unchanged geometry/UV/normals/tracks",len(same),len(tracks(new)),flush=True)
