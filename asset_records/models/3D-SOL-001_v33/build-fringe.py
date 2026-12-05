"""Replace six fringe solids, keeping the existing atlas, pivots, and editable endpoints."""
import json,sys,hashlib
from pathlib import Path
N,P,O,Q,J=map(Path,sys.argv[1:])
# Each cross section lists inner/outer x, inner/outer height, front z, back z,
# and a subtle front ridge. Asymmetric sides share the same overall part.
rows={
'crown':[
 (.40,2.72,33.04,33.60,-2.66,-2.14,.07),
 (.19,2.80,32.77,33.46,-3.04,-2.32,.11),
 (.10,2.62,32.50,33.27,-3.22,-2.42,.12),
 (.115,2.46,32.47,33.23,-3.16,-2.47,.12),
 (.035,2.27,32.04,32.88,-3.38,-2.59,.15),
 (.040,2.18,31.98,32.80,-3.28,-2.58,.10),
 (-.018,1.98,31.54,32.40,-3.42,-2.64,.10),
 (-.012,1.88,31.40,32.22,-3.30,-2.69,.07),
 (-.010,1.74,31.04,31.81,-3.18,-2.73,.04)
],
'run':[
 (1.26,2.88,33.38,33.29,-2.85,-2.19,.09),
 (1.29,2.98,33.18,33.04,-3.26,-2.36,.12),
 (1.38,2.91,32.68,32.57,-3.53,-2.49,.10),
 (1.41,2.84,32.61,32.52,-3.43,-2.52,.10),
 (1.45,2.87,32.48,32.40,-3.60,-2.55,.12),
 (1.53,2.86,31.79,31.65,-3.68,-2.58,.12),
 (1.55,2.80,31.73,31.61,-3.56,-2.61,.10),
 (1.57,2.80,31.55,31.39,-3.64,-2.63,.11),
 (1.70,2.71,30.98,30.83,-3.68,-2.71,.09),
 (1.71,2.66,30.93,30.79,-3.57,-2.72,.08),
 (1.72,2.63,30.29,30.11,-3.53,-2.76,.06),
 (1.76,2.57,30.23,30.075,-3.45,-2.79,.035)],
'tip':[
 (2.51,3.26,32.48,32.23,-2.94,-1.96,.09),
 (2.55,3.40,32.31,32.05,-3.20,-1.94,.11),
 (2.61,3.52,31.72,31.49,-3.44,-1.96,.10),
 (2.64,3.51,31.65,31.40,-3.34,-2.00,.09),
 (2.65,3.57,31.49,31.23,-3.50,-2.03,.11),
 (2.65,3.58,30.68,30.43,-3.54,-2.06,.10),
 (2.70,3.53,30.60,30.35,-3.42,-2.10,.08),
 (2.68,3.50,30.41,30.21,-3.51,-2.12,.085),
 (2.73,3.48,29.71,29.46,-3.53,-2.17,.08),
 (2.76,3.42,29.64,29.41,-3.42,-2.20,.065),
 (2.78,3.38,28.68,28.62,-3.35,-2.35,.04),
 (2.83,3.32,28.63,28.58,-3.28,-2.39,.025)]}
rows['crest']=[
 (.61,1.90,33.62,33.78,-2.62,-2.13,.06),
 (.46,2.01,33.48,33.73,-2.86,-2.23,.09),
 (.33,1.91,33.28,33.61,-3.00,-2.35,.09),
 (.23,1.67,33.11,33.49,-3.08,-2.47,.10),
 (.105,1.48,32.91,33.32,-3.16,-2.57,.11),
 (.060,1.13,32.73,33.06,-3.16,-2.63,.08),
 (.040,.59,32.58,32.79,-3.13,-2.67,.035)]
# Positive area loop in x/z at constant y; after mirroring, reverse winding.
def make(src,tiles,side,kind):
 sign=1 if side=='right' else -1
 orig=src['origin']
 obj={k:src[k] for k in ('name','origin','uuid','export','color')}
 obj.update(type='mesh',rotation=[0,0,0],visibility=True,allow_mirror_modeling=False)
 vs={}; fs={}; rings=[]
 def tri(a,b,c,tex):
  if sign<0:b,c=c,b
  u1,v1,u2,v2=tex['uv'];u=(u1+u2)*.5;v=(v1+v2)*.5
  fs[f'f{len(fs)}']={'vertices':[a,b,c],'uv':{a:[u-.2,v-.2],b:[u+.2,v-.2],c:[u,v+.2]},'texture':tex['texture']}
 for row,(a,b,ya,yb,front,back,ridge) in enumerate(rows[kind]):
  # A soft strand changes direction between short facets. Keep one visible break
  # per lock and let the rest follow the falling lock instead of banding the face.
  cuts={'crest':{},'crown':{3:-.046,5:-.065,7:-.090},'run':{3:-.072,6:-.085,9:-.081},'tip':{3:-.072,6:-.080,9:-.086}}
  front+=cuts[kind].get(row,0)
  if kind=='crown' and row<=3:
   a-=.10
  if side=='right':
   if kind in ('crown','crest'):front+=.045; ya+=.035; yb-=.045
   if kind=='run':a+=.04;b-=.035;ya+=.105;yb+=.105
   if kind=='tip':a+=.035;b+=.025;ya+=.11;yb+=.11
  # Five front-facing facets, with a wide nearly planar lock between two narrow bevels.
  xf=[.0,.07,.25,.71,.91,1.,.96,.045]
  z=[front+.16,front+.015,front-ridge*.70,front-ridge,front+.00,front+.18,back,back]
  rr=[]
  for t,zz in zip(xf,z):
   zz = zz + (.21 if kind=='tip' else .055) * t*t
   height=ya+(yb-ya)*t
   if kind=='crown':height+=.61*max(0.,1.-abs(a+(b-a)*t)/1.75)*min(1.,max(0.,(33.52-height)/2.46))
   zz += {'run':.17,'tip':.265}.get(kind,0)*min(1.,max(0.,33-height))
   pt=[(a+(b-a)*t)*sign,height,zz]
   k=f'v{len(vs)}'; vs[k]=[round(p-o,7) for p,o in zip(pt,orig)];rr.append(k)
  rings.append(rr)
 palette={'crown':'fringe left crown','run':'crown inner','tip':'fringe left run','crest':'fringe left crown'}
 main=tiles[palette[kind]]
 dark=tiles['fringe left tip']
 for h,(upper,lower) in enumerate(zip(rings,rings[1:])):
  ledge=h in ({2,4,6} if kind=='crown' else {2,5,8})
  for j in range(8):
   k=(j+1)%8
   t=main['north' if j in (1,2,3) else 'west' if j in (0,7) else 'east']
   if j==2 and not ledge:
    t=main['up' if h<4 else 'north']
   if ledge: t=main['north' if j in (1,2,3) else 'east']
   if kind=='crown' and h>=6:t=dark['up' if j==2 else 'north']
   if kind=='tip' and h>=8:t=dark['up' if j==2 else 'north']
   tri(upper[j],lower[k],lower[j],t);tri(upper[j],upper[k],lower[k],t)
 # All cap vertices share a plane, incl. slope along x.
 for ring,ridx in ((rings[0],0),(rings[-1],-1)):
  for j in range(1,len(ring)-1):
   if ridx==0:tri(ring[0],ring[j+1],ring[j],main['up'])
   else:tri(ring[0],ring[j],ring[j+1],main['down'])
 obj.update(vertices=vs,faces=fs)
 return obj
def build(src,dest):
 data=json.loads(src.read_bytes())
 lookup={e['name']:e for e in data['elements']};tiles={n:e['faces'] for n,e in lookup.items()}
 changes={}
 for side in ('left','right'):
  for kind in rows:
   n=(f'part {side} crest' if kind=='crest' else f'fringe {side} {kind}');changes[n]=make(lookup[n],tiles,side,kind)
 data['elements']=[changes.get(e['name'],e) for e in data['elements']]
 dest.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
 return changes
stats=build(N,O);assert stats==build(P,Q)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
J.write_text(json.dumps({'baseline_sha256':sha(N),'target_size':'Preserve fitted character envelope and skeleton of v32; no dimension approved for gameplay.','sections_in_Blockbench_units':rows,'left_right_variants':'right run +0.105 and tip +0.11 in height; crown subtly staggered.','changed_parts':{n:[len(o['vertices']),len(o['faces'])] for n,o in stats.items()},'neutral_sha256':sha(O),'peak_sha256':sha(Q)},indent=2)+'\n',encoding='utf-8')
