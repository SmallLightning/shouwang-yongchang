"""Measure actual contact triangles of original and stepped soles in the uploaded R1 clips.
Usage: python compare-shoe-support.py OLD_NATIVE OLD_PACK NEW_NATIVE NEW_PACK output.json
"""
import sys,json,hashlib,struct,itertools,math
from pathlib import Path
import numpy as np
from PIL import Image
import io, types
lib=types.SimpleNamespace()
h=Path(__file__).with_name('audit-moderate.py').read_text(encoding='utf-8-sig')
scope={};exec(h[h.index('def read(path):'):h.index('a,x=read(before);')],globals())
motions=h[h.index('skin=d[\'skins\'][0]'):h.index('def xzarea')]
on,op,nn,npk,out=map(Path,sys.argv[1:])
def polyarea(tris):
 # Slab endpoints are all vertices and all segment crosses. Between two adjacent endpoints
 # each interval endpoint is an affine function of x, so midpoint integration is exact.
 E=[];end=[]
 for tr in tris:
  end.extend(tr[:,0])
  for a,b in zip(tr,np.roll(tr,-1,axis=0)):
   if abs(a[0]-b[0])>1e-10:
    m=(b[1]-a[1])/(b[0]-a[0]);E.append((min(a[0],b[0]),max(a[0],b[0]),m,a[1]-m*a[0]))
 for (a,b,m,q),(c,d,n,r) in itertools.combinations(E,2):
  if abs(m-n)<1e-10:continue
  x=(r-q)/(m-n)
  if max(a,c)+1e-10<x<min(b,d)-1e-10:end.append(x)
 end=sorted(set(round(float(x),10) for x in end));area=0.
 for x1,x2 in zip(end,end[1:]):
  x=(x1+x2)/2;segments=[]
  for tri in tris:
   zv=[]
   for a,b in zip(tri,np.roll(tri,-1,axis=0)):
    if min(a[0],b[0])<x<max(a[0],b[0]):zv.append(a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0]))
   if len(zv)==2:segments.append(sorted(zv))
  union=[]
  for lo,hi in sorted(segments):
   if not union or lo>union[-1][1]+1e-10:union.append([lo,hi])
   else:union[-1][1]=max(union[-1][1],hi)
  area+=sum(b-a for a,b in union)*(x2-x1)
 return float(area)
def analyze(native,pack):
 d,b=read(pack);ng,nb=read(native);edit=tracks(d,b);q=d['meshes'][0]['primitives'][0];sk=d['skins'][0]
 sc={'d':d,'b':b,'edit':edit,'q':q,'accessor':accessor,'np':np,'normq':normq,'sample':sample,'scale':16};exec(motions,sc);compute=sc['points'];indices=accessor(d,b,q['indices']).reshape(-1,3).astype(int);named=[]
 begin=0;fv=0
 for i,node in enumerate(ng['nodes']):
  if 'mesh' not in node:continue
  p=ng['meshes'][node['mesh']]['primitives'][0];vcount=ng['accessors'][p['attributes']['POSITION']]['count'];tri=accessor(ng,nb,p['indices']).reshape(-1,3)
  end=begin+len(tri);assert np.array_equal(tri+fv,indices[begin:end]);bn=sc['J'][fv];assert np.all(sc['J'][fv:fv+vcount]==bn)
  named.append((node['name'],d['nodes'][sk['joints'][bn]]['name'],begin,end));fv+=vcount;begin=end
 assert begin==len(indices) and fv==len(sc['P'])
 result={}
 for clip in ('Idle','ModerateIdleDraft'):
  Q,m=compute(clip);parts={}
  for side in 'LR':
   patches=[];verts=[];per={}
   for name,bone,i,j in named:
    if bone!='Foot'+side:continue
    tris=Q[indices[i:j]]
    mask=np.all(abs(tris[:,:,1])<=1e-5,axis=1)
    if not np.any(mask):continue
    faces=tris[mask];xz=faces[:,:,[0,2]];area=polyarea(xz)
    if area<1e-6:continue
    per[name]={'triangles':len(faces),'support_BB2':area};patches.extend(list(xz));verts.append(faces.reshape(-1,3))
   v=np.concatenate(verts);parts[side]={'all_actual_contact_parts':per,'area_union_BB2':polyarea(patches),'area_summed_BB2':sum(p['support_BB2'] for p in per.values()),'bottom_height_BB':[float(v[:,1].min()),float(v[:,1].max())],'lateral_interval_BB':[float(v[:,0].min()),float(v[:,0].max())],'support_unique_vertices':len(np.unique(np.round(v,6),axis=0))}
  thigh=abs(m[sc['jmap']['FootL'],0,3]-m[sc['jmap']['FootR'],0,3])*16.;lo,hi=parts['L']['lateral_interval_BB'],parts['R']['lateral_interval_BB'];height=Q[:,1].max()-Q[:,1].min()
  result[clip]={'shoe_bones_span_BB':float(thigh),'stature_BB':float(height),'foot_outer_span_BB':hi[1]-lo[0],'sole_gap_BB':hi[0]-lo[1],'foot_outer_span_over_height':(hi[1]-lo[0])/height,'inner_gap_over_height':(hi[0]-lo[1])/height,'lowest_any_vertex_BB':float(Q[:,1].min()),'actual_ground_contact_polygons':parts}
 return d,b,result
a,x,one=analyze(on,op);d,b,two=analyze(nn,npk);s,t=tracks(a,x),tracks(d,b)
assert a['nodes']==d['nodes'] and s.keys()==t.keys() and all(u.keys()==t[n].keys() and all(equals(v,t[n][k]) for k,v in u.items()) for n,u in s.items())
assert np.array_equal(accessor(a,x,a['skins'][0]['inverseBindMatrices']),accessor(d,b,d['skins'][0]['inverseBindMatrices']))
assert np.array_equal(pic(a,x),pic(d,b))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
summary={'native_sha256':list(map(sha,(on,nn))),'runtime_sha256':list(map(sha,(op,npk))),'identical_clips':list(s),'unchanged_animation_tracks':sum(map(len,s.values())),'same_skin_bind_and_nodes_and_atlas':True,'ground_tolerance_BB':1e-5,'method':'Union of actual skinned y=0 mesh triangles in XZ. Slabs split at all triangle vertices and boundary crossings. Per-part areas and union shown; no convex hull approximation for stepped soles. Full clip has fixed lower limb tracks, set to runtime time 0.30775797 seconds.','original_shoes':one,'new_shoes':two}
out.write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8');print(json.dumps(two['ModerateIdleDraft']))

