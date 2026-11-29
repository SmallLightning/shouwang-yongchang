"""A single textured, removable backdrop for the fictional future, in local H."""
from pathlib import Path
import sys,random,math
sys.dont_write_bytecode=True
r=Path(__file__).resolve().parent
sys.path.insert(0,str(r.parent))
import build_quality as kit
from PIL import Image
kit.OUT=r/'motion'
palette=['403c3b','5b5650','615a4e','524c45','373739','494541','685d50','483d30','584938','67533d','524742','394041','535351','916346','b17443','cd8b54','37312b','795e49']
kit.pal=[tuple(bytes.fromhex(c)) for c in palette];kit.atlas=Image.new('RGB',(len(palette),1));kit.atlas.putdata(kit.pal)
m=kit.Model();rand=random.Random(725)
m.box(0,-.14,0,30,.26,24,2)
for i in range(-8,9):
 for j in range(-4,7):
  m.box(i*.72+(j%2)*.35,-.016,j*.54,.70,.029,.52,rand.choice([1,2,3,5,6]))
for side in [-1,1]:
 for row in range(7):
  for col in range(10):
   x=side*(1.35+col*.82+(row%2)*.26)
   if side==1 and col in (0,1) and row>4:continue
   m.box(x,.23+row*.46,-2.5,.804,.444,1.08,rand.choice([0,1,3,4,5]))
 for col in range(6):
  m.box(side*(2.18+col*1.45),3.47,-2.50,.64,.6,1.06,3)
 m.box(side*1.15,1.45,-1.89,.31,2.9,.34,7)
 m.bar((side*1.11,1.53,-1.7),(side*1.02,2.9,-1.74),.055,9,5)
m.box(0,2.99,-1.99,2.9,.27,.52,7);m.box(-.22,3.2,-2.16,3.26,.12,.86,4)
for k in range(4):
 x=-5+k*2.74;z=-6.2-k%2;h=2.4+rand.random()
 m.box(x,h/2,z,2.3,h,2,10)
 for side in [-1,1]:
  m.face([(x-1.4,h+.72,z),(x+1.4,h+.72,z),(x+1.4,h,z+side*1.24),(x-1.4,h,z+side*1.24)],11)
 for col in [-.65,0,.65]:m.box(x+col,1.15,z+1.01,.29,.39,.03,rand.choice([14,15,16]))
for j in range(18):
 x=rand.uniform(-2.4,2.2);z=rand.uniform(-1.36,1.25)
 if abs(x+.2)<.92 and abs(z-.18)<1.0:continue
 m.box(x,.055,z,rand.uniform(.12,.31),.10,rand.uniform(.13,.37),rand.choice([1,4,7]),rand.uniform(-40,40))
for a,b in [((-1.81,.12,-1.36),(-.64,.24,-.69)),((.75,.14,-1.18),(1.62,.45,-.62)),((-2.2,.1,.9),(-1.5,.16,.2))]:m.bar(a,b,.085,16,4)
m.write('future-gate-set')
