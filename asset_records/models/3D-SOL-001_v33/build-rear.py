"""Facet three existing rear hair shells. Keep the tied hair, head rig and atlas."""
import sys, json, hashlib
from pathlib import Path
S,D,R=map(Path,sys.argv[1:4])
# Sections descend from the crown. Each is (Y, half width, rear relief).
profiles={
 'occiput':[(33.28,2.91,2.95),(32.85,3.24,3.085),(32.30,3.42,3.09),(31.60,3.48,3.055),(31.53,3.44,2.985),(30.71,3.46,3.095),(30.03,3.36,3.09),(29.94,3.28,2.96),(29.22,3.24,3.065),(28.82,2.99,3.07),(28.14,2.59,2.91)],
 'occiput middle':[(32.95,2.05,3.48),(32.60,2.49,3.66),(31.94,2.70,3.68),(31.84,2.62,3.54),(31.28,2.76,3.68),(30.59,2.63,3.67),(30.51,2.56,3.52),(29.82,2.46,3.66),(29.27,2.21,3.62),(29.18,2.14,3.49),(28.46,1.93,3.59),(27.89,1.44,3.50),(27.64,1.10,3.36)],
 'rear crown cap':[(33.24,.98,3.63),(33.04,1.27,3.86),(32.63,1.39,3.94),(32.57,1.35,3.90),(32.06,1.42,3.96),(31.53,1.33,3.94),(31.41,1.24,3.88),(31.13,1.12,3.80)]
}
xs=[-1,-.82,-.51,-.36,-.11,0,.15,.40,.55,.81,1]
def make(e,d):
 n=e['name'];spec=profiles[n];orig=e['origin']
 front={'occiput':2.28,'occiput middle':2.80,'rear crown cap':3.30}[n]
 verts={};faces={}
 def vert(p):
  k='v'+str(len(verts));verts[k]=[round(p[i]-orig[i],7) for i in range(3)];return k
 def tri(a,b,c,tex):
  k='f'+str(len(faces))
  u1,v1,u2,v2=tex['uv'];u=(u1+u2)*.5;v=(v1+v2)*.5
  faces[k]={'vertices':[a,b,c],'uv':{a:[u-.18,v-.18],b:[u+.18,v-.18],c:[u,v+.18]},'texture':tex['texture']}
 def quad(a,b,c,f,t):tri(a,b,c,t);tri(a,c,f,t)
 palette={'occiput':['fringe left run','fringe left tip'],'occiput middle':['fringe left crown','fringe left run'],'rear crown cap':['fringe left crown','crown ridge']}[n]
 tile=lambda idx,face:d[palette[idx]]['faces'][face]
 lines=[]
 for h,(y,w,z) in enumerate(spec):
  row=[[],[]]; s=h/(len(spec)-1)
  for j,t in enumerate(xs):
   # Offset the row height across the back so the bottom sections point toward the tie.
   mag=abs(t)
   dx=.055*(1-mag)*(1-2*s)
   x=t*w+dx+(-.07 if n=='rear crown cap' else -.018)
   if n=='rear crown cap': rise=(.11 if s>.25 else .04)*mag
   elif n=='occiput middle':rise=.35*mag-.12*(1-mag)*s
   else: rise=.28*mag
   yy=y+rise*(.35+.65*s)+.03*t
   ridge={1:.02,2:.01,3:-.08,4:.0,5:-.03,6:.015,7:-.07,8:.025,9:.0}.get(j,0)
   zz=z-(.26 if n=='occiput' else .24 if n=='occiput middle' else .16)*mag**1.4+ridge
   row[0].append(vert((x,yy,zz)));row[1].append(vert((x,yy,front)))
  lines.append(row)
 for h in range(len(spec)-1):
  top,bot=lines[h:h+2]
  for j in range(len(xs)-1):
   tone=0
   if n=='rear crown cap':
    tone=int(j in (2,3,7,8) and h<4)
   elif n=='occiput middle':
    tone=int((j in (2,7) and h in (4,5,6,7)) or (j in (3,6) and h>=9))
   elif j in (1,8):tone=1
   t=tile(tone,'south' if j in (1,2,5,7) else 'west' if j in (0,8) else 'north')
   quad(top[0][j],bot[0][j],bot[0][j+1],top[0][j+1],t)
   quad(top[1][j],top[1][j+1],bot[1][j+1],bot[1][j],tile(0,'north'))
  quad(top[0][0],top[1][0],bot[1][0],bot[0][0],tile(0,'west'))
  quad(top[0][-1],bot[0][-1],bot[1][-1],top[1][-1],tile(0,'east'))
 for j in range(len(xs)-1):
  top,bot=lines[0],lines[-1]
  quad(top[0][j],top[0][j+1],top[1][j+1],top[1][j],tile(0,'up'))
  quad(bot[0][j],bot[1][j],bot[1][j+1],bot[0][j+1],tile(0,'down'))
 obj={k:e[k] for k in ('name','origin','uuid','export','color')}
 obj.update(type='mesh',rotation=[0,0,0],visibility=True,allow_mirror_modeling=False,faces=faces,vertices=verts)
 return obj
d=json.loads(S.read_bytes());parts={e['name']:e for e in d['elements']}
# Fringe nodes are meshes when this step runs, so use unchanged cube tiles via
# supplied original base asset for this palette lookup.
base=Path(sys.argv[4]) if len(sys.argv)>4 else S
material={e['name']:e for e in json.loads(base.read_bytes())['elements']}
d['elements']=[make(e,material) if e['name'] in profiles else e for e in d['elements']]
D.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
R.write_text(json.dumps({'sections_y_halfwidth_z_BB':profiles,'longitudinal_divisions':xs,'palette_source':{'sha256':hashlib.sha256(base.read_bytes()).hexdigest()},'unchanged_tie':['tie lead','linen tie','lower knot','knot left step','knot right step','knot tail']},indent=2)+'\n',encoding='utf-8')
