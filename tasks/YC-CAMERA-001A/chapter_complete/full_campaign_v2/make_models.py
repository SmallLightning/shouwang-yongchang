"""Build single-primitive V2 placeholders in project H units."""
from pathlib import Path
import runpy,math
R=Path(__file__).resolve().parent
lib=runpy.run_path(str(R.parents[1]/'battle/make_units.py'))
box,export=lib['box'],lib['export']
out=R/'v2models';out.mkdir(exist_ok=True);export.__globals__['OUT']=out
wood='8d6040';tile='565958';stone='96917d';white='e4d8bd';honey='c09762';leaf='708453'
def kit(id,rows):export(id,[box(*r) for r in rows])
def beam(x,y,z,w,h,d,c=wood):return (x,y,z,w,h,d,c)
def house(id,w,d):
 parts=[beam(0,.07,0,w,.14,d,stone),beam(0,1.2,-d/2,w,2.4,.15,white)]
 for x in [-w/2,w/2]:
  parts+=[beam(x,1.2,0,.16,2.4,d,white),beam(x*.7,1.05,d/2,w*.29,2.1,.14,white)]
  for z in [-d/2,d/2]:parts+=[beam(x,1.24,z,.22,2.48,.22)]
 for x in [-w*.33,w*.33]:
  parts+=[beam(x,1.45,d/2+.09,.9,.73,.09,wood)]
  for i in range(4):parts+=[beam(x-.32+i*.21,1.45,d/2+.15,.07,.58,.06,honey)]
 if id=="BLD-VILLA-MAIN-01":
  front=[v for v in parts if v[2]>=d/2 and v[4]>.5]
  sides=[[v for v in parts if abs(v[0]-x)<.001 and abs(v[2])<.01 and v[4]>1] for x in [-w/2,w/2]]
  for key,group in zip(['front','left','right'],[front,*sides]):
   kit(id+'-'+key,group)
   parts=[v for v in parts if v not in group]
 kit(id,parts)
 kit(id+'-roof',[beam(0,2.5+i*.14,0,w+.6,.17,d+.6-i*d/9,tile) for i in range(9)])
house('BLD-VILLA-MAIN-01',5.6,4.8);house('BLD-RESTAURANT-01',3.8,3.2);house('BLD-FURNITURE-SHOP-01',3.6,3.1)
kit('BLD-VILLA-WALL-01',[beam(-4.6,.44,0,.17,.88,11,white),beam(4.6,.44,0,.17,.88,11,white),beam(0,.44,-5.5,9.2,.88,.17,white),beam(-3,.44,5.5,3.2,.88,.17,white),beam(3,.44,5.5,3.2,.88,.17,white)])
kit('ENV-FARM-PLOT-01',[beam(0,.05,0,1.18,.1,1.05,'866447')]+[beam(i*.30,.13,0,.11,.11,.92,'9a7350') for i in [-1,0,1]])
for i in range(1,4):
 kit('ENV-CROP-STAGE-0'+str(i),[beam(x*.31,.12+i*.07,z*.32,.13+i*.04,i*.15,.17,leaf if i<3 else 'b9a65e') for x in [-1,0,1] for z in [-1,1]])
kit('MIL-SIEGE-LADDER-01',[beam(x,1.4,0,.09,2.8,.11) for x in [-.34,.34]]+[beam(0,.15+i*.3,0,.7,.065,.08,honey) for i in range(9)])
kit('MIL-ENEMY-BOAT-01',[beam(0,.16,0,1.15,.3,3.1),beam(0,.22,1.68,.78,.36,.65),beam(0,.26,2.08,.34,.44,.32)]+[beam(x,.45,0,.10,.38,3.25) for x in [-.57,.57]]+[beam(0,.42,z,1.06,.12,.22,honey) for z in [-1,0,1]])
kit('MIL-HERO-WEAPON-01',[beam(0,.11,0,.07,.26,.07),beam(0,.26,0,.22,.055,.10,honey),beam(.025,.68,0,.104,.80,.035,'c5c9ba'),beam(.051,1.1,0,.054,.11,.031,'e5e7d6')])
kit('MIL-DRILL-POST-01',[beam(0,.78,0,.18,1.56,.18),beam(0,1.3,0,.7,.6,.16,honey),beam(0,1.3,.09,.28,.28,.06,'ad5840')])
for id in ['table','stool','crate','screen','lamp','chair','shelf','tea','pot','stone']:
 h={'stool':.31,'tea':.38,'pot':.38,'shelf':1.5,'screen':1.3}.get(id,.62)
 c=stone if id in ['pot','stone'] else wood
 parts=[beam(x,h/2,z,.08,h,.08,c) for x in [-.3,.3] for z in [-.2,.2]]+[beam(0,h,0,.74,.09,.55,c)]
 if id=='chair':parts+=[beam(0,.9,-.2,.70,.51,.07),beam(-.31,.73,0,.07,.08,.52),beam(.31,.73,0,.07,.08,.52)]
 if id in ['shelf','crate','screen']:parts+=[beam(0,h/2,-.2,.66,h,.08,honey),beam(0,h*.45,0,.69,.09,.52,c)]
 if id=='pot':parts+=[beam(0,h+.15,0,.46,.28,.40,leaf)]
 if id=='lamp':parts+=[beam(0,h+.2,0,.29,.4,.29,'ce754d')]
 kit('furn-'+id,parts)

kit('porch',[beam(x,1.13,.57,.13,2.22,.13) for x in [-2.5,-1.12,1.12,2.5]]+[beam(0,2.24,.55,5.46,.17,.15),beam(0,.06,.26,5.5,.12,.98,stone)]+[beam(x*0.22,2.29,.36,.14,.12,1.18,'545757') for x in range(-13,14)])
kit('shop-awning',[beam(x,.98,.55,.10,1.92,.10) for x in [-1.68,1.68]]+[beam(-1.49,1.63,.61,.32,.52,.10,'b78253')]+[beam(i*.31,1.99,.33,.31,.09,.93,'ad7856' if i%2 else 'bba176') for i in range(-5,6)])
kit('stove',[beam(0,.33,0,.76,.66,.60,'928876'),beam(0,.68,0,.73,.08,.61,'605d50'),beam(0,.73,0,.46,.09,.43,'3f4140'),beam(0,.26,.31,.34,.20,.05,'604334')])
kit('grid',[beam(-1.75+u*1.12,.18,v,.9,.012,.024,honey) for u in range(4) for v in [-4.15,-3.25,-2.35,3.25,4.15,5.05]]+[beam(-2.2+u*1.12,.18,v,.024,.012,1.8,honey) for u in range(5) for v in [-3.25,4.15]])
for i,col in enumerate(['ddd5b4','c3985f','a77d49','6d8b54'],1):
 kit('PROP-FOOD-DISH-0'+str(i),[beam(0,.03,0,.39,.06,.31,'dfd8c0'),beam(0,.07,0,.32,.042,.24,col)]+[beam(j*.073,.099,k*.059,.067,.04,.064,col) for j in [-1,0,1] for k in [-1,1]])

kit('step-trail',[beam(x,.14+j*.08,-j*.20,.075,.11,.26,'a0b5ac') for j in range(4) for x in [-.16,.16]])
