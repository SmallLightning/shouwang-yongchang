"""Apply crown and temple sections to a fitted archer endpoint. Usage: input.bbmodel output.bbmodel."""
import json,sys,math
from collections import Counter
from pathlib import Path
from statistics import mean
source,dest=map(Path,sys.argv[1:])
doc=json.loads(source.read_bytes())
els={e["name"]:e for e in doc["elements"]}
def hair_swatch(name,face):return els[name]["faces"][face]
class Shape:
 def __init__(self,old):
  self.old=old;self.v=[];self.f=[]
 def vert(self,pt,deform=True):
  x,y,z=pt
  n=self.old['name'];clamp=lambda value:max(0,min(1,value))
  w=clamp((-x-.5)/1)*clamp((-z-.9)/.9) if deform else 0
  if n=='crown inner' and deform:y+=.62*clamp(1-abs(x)/1.75)*clamp((32.25-y)/.50)*clamp((-z-2.20)/.7)
  if n=='crown inner' and deform:z+=.30*clamp((-x-1.65)/.50)*clamp((4+x)/.50)*clamp((-z-2.25)/.55)*clamp((33.28-y)/.18)
  if n=='left side temple':x-=.22*w;z+=.36*w
  if n=='left upper contour':y+=.20*w;z+=.10*w
  i=len(self.v); self.v.append(tuple(round(c,7) for c in (x,y,z)));return i
 def face(self,a,b,c,t):
  self.f.append((a,b,c,t))
 def ring(self,pts):
  return [self.vert(p) for p in pts]
 def connect(self,u,l,mat):
  for j in range(len(u)):
   k=(j+1)%len(u);t=mat(j)
   self.face(u[j],u[k],l[k],t);self.face(u[j],l[k],l[j],t)
 def cap(self,ring,forward,mat,axis=1,dy=0):
  xyz=[mean([self.v[i][c] for i in ring]) for c in (0,1,2)]
  xyz[axis]+=dy
  center=self.vert(xyz,False)
  for j,a in enumerate(ring):
   b=ring[(j+1)%len(ring)]
   if forward:a,b=b,a
   self.face(center,a,b,mat(j))
 def xycap(self,ring,forward,mat):
  seq=ring.copy()
  if forward:seq.reverse()
  def turn(a,b,c):
   x,y,_=self.v[a];u,v,_=self.v[b];p,q,_=self.v[c]
   return (u-x)*(q-y)-(v-y)*(p-x)
  def area(a,b):
   x,y,_=self.v[a];u,v,_=self.v[b];return x*v-y*u
  sign=1 if sum(area(a,b) for a,b in zip(seq,seq[1:]+seq[:1]))>0 else -1
  while len(seq)>3:
   for i,b in enumerate(seq):
    a,c=seq[i-1],seq[(i+1)%len(seq)]
    if turn(a,b,c)*sign<1e-10:continue
    if any(min(turn(a,b,j)*sign,turn(b,c,j)*sign,turn(c,a,j)*sign)>=-1e-10 for j in seq if j not in (a,b,c)):continue
    self.face(a,b,c,mat);del seq[i];break
   else: raise ValueError(('Invalid cap polygon',self.old['name']))
  self.face(*seq,mat)
 def finish(self):
  old=self.old
  vv={f"v{i}":[round(x-o,7) for x,o in zip(p,old["origin"])] for i,p in enumerate(self.v)}
  def dot(a,b):return sum(i*j for i,j in zip(a,b))
  def sub(a,b):return tuple(i-j for i,j in zip(a,b))
  def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
  # Center at origin before computing signed volumes.
  center=tuple(mean(v[c] for v in self.v) for c in (0,1,2))
  v=[sub(a,center) for a in self.v]
  volume=sum(dot(v[a],cross(v[b],v[c])) for a,b,c,_ in self.f)/6
  assert abs(volume)>1e-6
  ff={};edges=Counter()
  for a,b,c,t in self.f:
   if volume<0:b,c=c,b
   for i,j in ((a,b),(b,c),(c,a)):edges[(i,j)]+=1
   assert sum(x*x for x in cross(sub(v[b],v[a]),sub(v[c],v[a])))>1e-14
   a,b,c=(f"v{i}" for i in (a,b,c))
   uv=t['uv'];u=.5*(uv[0]+uv[2]);w=.5*(uv[1]+uv[3])
   ff[f'f{len(ff)}']={'vertices':[a,b,c],'uv':{a:[u-.2,w-.2],b:[u+.2,w-.2],c:[u,w+.2]},'texture':t['texture']}
  assert all(n==1 and edges.get((b,a))==1 for (a,b),n in edges.items())
  e={k:old[k] for k in ("name","uuid","color","origin","export")}
  e.update(type="mesh",rotation=[0,0,0],visibility=True,allow_mirror_modeling=False,vertices=vv,faces=ff)
  return e
# Perimeter for crown shells in XZ, ordered around crown. Flat central forehead is intentional.
# Bottom shape is specific to the face shell at z=-3.12 and its corner at x=3.06.
loop=[(0,-1),(.247,-.997),(.495,-.989),(.75,-.985),(.875,-.980),(.967,-.920),(1,-.815),(1,-.42),
      (.990,-.04),(.985,.38),(.965,.70),(.870,.91),(.59,.99),(.28,1),(0,1),
      (-.28,.995),(-.59,.990),(-.870,.91),(-.965,.70),(-.988,.38),(-.995,-.04),(-1,-.42),(-1,-.815),
      (-.968,-.920),(-.875,-.980),(-.75,-.985),(-.495,-.989),(-.247,-.997)]
def interp(x,keys):
 if x<=keys[0][0]:return keys[0][1]
 for (a,p),(b,q) in zip(keys,keys[1:]):
  if x<=b:return p+(q-p)*(x-a)/(b-a)
 return keys[-1][1]
def inner():
 old=els['crown inner'];s=Shape(old);rings=[]
 # The first two rings retain coverage at the temples through the top of the skin shell.
 for n,(rx,zf,zb,y) in enumerate([(3.54,3.23,2.91,31.10),(3.55,3.245,2.93,32.67),(3.39,2.98,2.86,33.16),(3.06,2.58,2.65,33.53)]):
  pts=[]
  for x,z in loop:
   ax=abs(x);w=max(0,min(1,(-z-.60)/.39))
   h=(interp(ax,[(0,-.04),(.247,.29),(.495,.64),(.750,.37),(.875,-.07),(1,-.25)])*w+.04*z) if n==0 else (1-ax)*.12-.04*z
   xx=x*rx;zz=z*(zf if z<0 else zb)
   if n>=2: zz+=.08*(ax**2) if z<0 else 0
   pts.append((xx,y+h,zz))
  rr=s.ring(pts)
  if rings:s.connect(rings[-1],rr,lambda j:hair_swatch('crown inner','north' if n!=3 else 'up'))
  rings.append(rr)
 s.cap(rings[0],True,lambda j:hair_swatch('crown inner','down'))
 s.cap(rings[-1],False,lambda j:hair_swatch('crown inner','up'),dy=.065)
 return s.finish()
def lock(old,sign,sections,tops,shade):
 """Loft rounded rectangles along the front-to-back axis; alternating sections shape separate locks."""
 s=Shape(old);rings=[]
 for n,(z,inner,outer,bottom,top) in enumerate(sections):
  # section orientation in the (lateral,height) plane. Exposed outer plane includes a slight ridge.
  profile=[(.00,.20),(.11,.04),(.40,.0),(.90,.055),(1,.22),(.995,.69),(.91,.91),(.61,1.0),(.18,.965),(.0,.82)]
  pts=[(sign*(inner+(outer-inner)*u),bottom+(top-bottom)*v,z) for u,v in profile]
  rr=s.ring(pts)
  if rings:
   def tile(j):
    surface='up' if j in (6,7,8) else 'east' if j in (3,4,5) else 'down'
    if j in (3,4,5) and n in tops:surface='north'
    return hair_swatch(shade,surface)
   s.connect(rings[-1],rr,tile)
  rings.append(rr)
 s.cap(rings[0],True,lambda j:hair_swatch(shade,'north'),axis=2)
 s.cap(rings[-1],False,lambda j:hair_swatch(shade,'south'),axis=2)
 return s.finish()
def longitudinal(old,kind):
 # Main uplift is composed from lateral rails integrated into one closed shell.
 # A shallow valley between each pair of rails reads in grazing light and quarter view.
 s=Shape(old);rings=[]
 if kind=='uplift':
  stations=[(-2.83,1.74,32.98,33.51),(-2.70,2.20,33.00,33.74),(-2.18,2.56,33.10,34.05),
   (-1.40,2.68,33.14,34.25),(-1.32,2.65,33.14,34.22),(-.34,2.71,33.16,34.34),
   (.71,2.67,33.14,34.30),(.79,2.60,33.13,34.26),(1.65,2.48,33.08,34.15),(2.34,2.12,33.01,33.88),(2.65,1.72,32.97,33.62)]
  us=[-1,-.86,-.66,-.61,-.56,-.36,-.12,0,.15,.38,.57,.625,.68,.86,1]
  sh='rear crown cap'
 else:
  stations=[(-2.18,.53,33.58,33.88),(-2.05,.71,33.69,34.19),(-1.46,1.02,33.86,34.45),
    (-.82,1.09,33.99,34.59),(-.74,1.01,33.97,34.56),(-.62,1.05,33.98,34.62),(.14,1.13,33.99,34.75),
    (.91,1.04,33.95,34.65),(1.00,.99,33.92,34.59),(1.66,.91,33.80,34.45),(2.11,.60,33.70,34.10)]
  us=[-1,-.76,-.26,-.09,0,.13,.37,.76,1]
  sh='rear crown cap'
 for n,(z,rx,lo,hi) in enumerate(stations):
  pts=[]
  for u in us:
   var=min(.58 if kind=="uplift" else .28,(hi-lo)*.62)*abs(u)**2.6
   if kind=="uplift":var+=.115*max(0,1-abs(abs(u)-.62)/.055)
   else:var+=.052*max(0,1-abs(u)/.10)
   pts.append((-.055+rx*u,hi-var,z))
  pts.extend([(-.055+rx*.968,lo+.03,z),(-.055-rx*.968,lo+.03,z)])
  rr=s.ring(pts)
  if rings:
   def col(j):
    if j>=len(us)-1:return hair_swatch(sh,'east')
    u=(us[j]+us[j+1])/2
    return hair_swatch(sh,'up' if (-.55<u<-.08 or .65<u<.87) else 'north' if abs(u)<.78 else 'east')
   s.connect(rings[-1],rr,col)
  rings.append(rr)
 # Ear clipping preserves concave longitudinal grooves at each planar endpoint.
 s.xycap(rings[0],True,hair_swatch(sh,'north'))
 s.xycap(rings[-1],False,hair_swatch(sh,'south'))
 return s.finish()
made={'crown inner':inner(),'crown uplift':longitudinal(els['crown uplift'],'uplift'),'crown ridge':longitudinal(els['crown ridge'],'ridge')}
for side,sign in [('left',-1),('right',1)]:
 # Maintain facial clearance. The lowest side lock steps around the ear.
 for piece,data,tone in [
 ('upper contour',[(-2.87,2.60,3.22,31.60,32.50),(-2.54,2.43,3.49,31.43,33.03),(-2.01,2.37,3.62,31.36,33.39),(-1.15,2.31,3.66,31.54,33.60),(-1.08,2.32,3.62,31.55,33.56),(-.16,2.30,3.70,31.83,33.66),(.69,2.33,3.68,31.90,33.58),(1.47,2.44,3.59,31.81,33.41),(2.02,2.49,3.61,31.69,33.35),(2.35,2.58,3.58,31.60,33.25),(2.59,2.66,3.48,31.58,33.04),(2.73,2.77,3.35,31.62,32.90)],'rear crown cap'),
 ('side temple',[(-2.91,2.88,3.45,29.40,31.66),(-2.55,2.97,3.65,29.00,32.10),(-1.84,3.04,3.82,29.04,32.34),(-1.72,3.08,3.74,29.19,32.28),(-.98,3.09,3.86,29.47,32.32),(-.33,3.06,3.88,29.56,32.46),(-.24,3.07,3.79,29.55,32.41),(.57,3.05,3.83,29.34,32.36),(1.22,3.05,3.76,29.06,32.26),(2.12,3.01,3.59,28.92,32.17),(2.38,2.98,3.56,29.12,32.12),(2.62,2.96,3.42,29.21,31.92)],'crown inner'),
 ('side taper',[(-1.76,3.13,3.42,28.62,29.77),(-1.45,3.15,3.61,28.22,30.03),(-1.03,3.18,3.69,28.28,30.08),(-.63,3.20,3.54,28.94,30.11),(-.06,3.21,3.55,29.09,30.09),(.34,3.20,3.63,28.94,30.02),(.63,3.14,3.75,28.25,30.03),(1.30,3.14,3.77,27.92,30.15),(2.08,3.11,3.63,27.93,30.10),(2.55,3.07,3.48,28.24,29.83)],'knot left step')]:
  n=side+' '+piece
  dy=.065 if sign==1 else 0
  data=[(z+(0.025 if sign==1 else 0),i,o+(0.015 if sign==-1 else 0),b+dy,t+dy) for z,i,o,b,t in data]
  made[n]=lock(els[n],sign,data,{2,4,7},tone)
 # Swept lock ends remain within their old cuboid bounds and drop into the surrounding hair.
 n=side+' swept lock';old=els[n];mn=old['from'];mx=old['to']
 low,high=sorted((abs(mn[0]),abs(mx[0])));base=mn[1];height=mx[1]-base;front=mn[2];span=mx[2]-front
 ss=[(front+span*t,low,low+(high-low)*outer,base+b*height,base+h*height) for t,outer,b,h in [
  (0,.34,.38,.68),(.10,.72,.22,.87),(.30,.92,.13,.99),(.50,.98,.11,.95),(.66,.96,.075,.87),(.85,.82,.04,.70),(1,.35,.12,.50)]]
 made[n]=lock(old,sign,ss,{2,3},'rear crown cap')
assert len(made)==11
doc['elements']=[made.get(e['name'],e) for e in doc['elements']]
dest.write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
print([(k,len(m['vertices']),len(m['faces'])) for k,m in made.items()])
