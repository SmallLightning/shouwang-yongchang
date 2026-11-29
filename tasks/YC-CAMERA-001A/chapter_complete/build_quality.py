"""Build deterministic, removable chapter dressing from the approved geometry (all lengths H)."""
import io,json,math,random,sys,hashlib
from pathlib import Path
from collections import defaultdict
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from shapely.geometry import shape,Point,LineString
from shapely.ops import unary_union
R=Path(__file__).resolve().parent
BASE=R.parent.parent/'YC-012A'
sys.path.insert(0,str(BASE/'tools'))
from glb import GLB
OUT=R/'quality_models';OUT.mkdir(exist_ok=True)
C=json.loads((BASE/'ASSET_CONTRACT.json').read_bytes())
M=json.loads((BASE/'source/MAP007.json').read_bytes())
rng=random.Random(62711)
colors=['b3a18b','91785b','5e493b','75503c','795d43','a98057','bd9d74','dfc996','d9c9b1','eee3cf','716f64','89877b','595f5d','444e51','354446','4a565a','64716e','86906c','748362','526f59','6f8c78','a3a07a','cfba79','c39d68','975541','b47558','c18a62','657885','4d606d','d7ac8c','53433e','b09b79','ab7653','c28f67','dfbc8c','6c5143','aa8f68','736657','88a398','d3c3a8']
pal=[tuple(bytes.fromhex(c)) for c in colors]
atlas=Image.new('RGB',(len(pal),1));atlas.putdata(pal)
class Model:
    def __init__(self):self.pos=[];self.uv=[];self.norm=[];self.idx=[]
    def face(self,pts,col):
        p=np.asarray(pts);n=np.cross(p[1]-p[0],p[2]-p[0]);l=np.linalg.norm(n)
        if l<1e-9:return
        i=len(self.pos);self.pos.extend(pts);self.norm.extend([n/l]*len(p));self.uv.extend([[(col+.5)/len(pal),.5]]*len(p))
        for k in range(1,len(p)-1):self.idx.extend((i,i+k,i+k+1))
    def box(self,x,y,z,w,h,d,col,yaw=0):
        a=math.radians(yaw);c,s=math.cos(a),math.sin(a)
        corners=[]
        for dx,dy,dz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]:
            u,v=dx*w/2,dz*d/2;corners.append((x+u*c+v*s,y+dy*h/2,z-u*s+v*c))
        for face in [(3,7,6,2),(0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(0,1,5,4)]:self.face([corners[k] for k in face],col)
    def bar(self,a,b,r,col,n=6,r2=None):
        a,b=np.array(a),np.array(b);v=b-a;v=v/np.linalg.norm(v);e=np.cross(v,[0,1,0] if abs(v[1])<.9 else [1,0,0]);e=e/np.linalg.norm(e);f=np.cross(v,e)
        offsets=[e*math.cos(i*2*math.pi/n)+f*math.sin(i*2*math.pi/n) for i in range(n)]
        s=[a+d*r for d in offsets];t=[b+d*(r if r2 is None else r2) for d in offsets]
        for i in range(n):j=(i+1)%n;self.face([s[i],s[j],t[j],t[i]],col)
        self.face(s[::-1],col);self.face(t,col)
    def write(self,name):
        g=GLB();g.d['asset']['generator']='YC-CHAPTER-001-R1 procedural dressing';g.texture(atlas)
        g.d['meshes']=[{'primitives':[{'attributes':{'POSITION':g.acc(self.pos,'VEC3'),'NORMAL':g.acc(self.norm,'VEC3'),'TEXCOORD_0':g.acc(self.uv,'VEC2')},'indices':g.acc(self.idx,'SCALAR',5125 if len(self.pos)>65535 else 5123),'material':0}]}]
        g.d['nodes']=[{'mesh':0}];g.save(OUT/(name+'.glb'))
        return np.array(self.pos).min(0).tolist(),np.array(self.pos).max(0).tolist()
def texture(kind):
    bases={'land':(161,163,127),'streets':(164,158,141),'doorways':(170,158,137),'bank':(129,137,111),'river':(95,146,139),'berth':(153,119,82),'mud':(165,145,115),'floor':(153,128,99),'main_bridge':(148,149,140),'second_bridge':(135,113,84)}
    base=bases.get(kind,bases['mud']);size=192
    noise=np.random.default_rng(75).integers(-20,21,(16,16))
    field=Image.fromarray((noise+100).astype('uint8')).resize((size,size),Image.Resampling.BICUBIC)
    array=np.clip(np.array(base)[None,None,:]+(np.asarray(field).astype(float)[:,:,None]-100)*.48,0,255).astype('uint8')
    img=Image.fromarray(array);draw=ImageDraw.Draw(img)
    def shade(n):return tuple(max(0,min(255,int(c+n))) for c in base)
    if kind in ('streets','doorways','main_bridge','floor','berth','second_bridge'):
        wood=kind in ('floor','berth','second_bridge');rh=16 if wood else 32
        for row,y in enumerate(range(0,size,rh)):
            step=96 if wood else 48
            for x in range(-step+(row%2)*step//2,size,step):
                tone=rng.randrange(-12,11);draw.rounded_rectangle([x+1,y+1,x+step-1,y+rh-1],radius=1 if wood else 4,fill=shade(tone))
                draw.line([x+4,y+2,x+step-6,y+2],fill=shade(tone+7))
                for _ in range(7):
                    px=x+rng.randrange(step);py=y+rng.randrange(rh);draw.line([px,py,px+rng.randint(2,17 if wood else 5),py],fill=shade(tone+rng.choice([-4,5])))
    else:
        for i in range(850):
            x,y=rng.randrange(size),rng.randrange(size);n=rng.randrange(-13,14)
            draw.line((x,y,x+rng.randint(3,13) if kind=='river' else x+rng.randrange(-2,4),y+(0 if kind=='river' else rng.randrange(-2,3))),fill=shade(n),width=1)
    return img
def textured(key,kind,period):
    v=C['variants'][key];g=GLB(BASE/v['gray']);pr=g.d['meshes'][0]['primitives'][0]
    pos=g.read(pr['attributes']['POSITION']);norm=g.read(pr['attributes']['NORMAL']);uv=pos[:,[0,2]].copy()
    vertical=np.abs(norm[:,1])<.5;uv[vertical,1]=pos[vertical,1]
    if key=='land':
        from district_ground import terrain
        img,origin,extent=terrain(C)
        uv=(uv-origin)/extent
    else:
        img=texture(kind);uv=uv/period
    pr['attributes']['TEXCOORD_0']=g.acc(uv,'VEC2')
    g.texture(img);g.d['samplers'][0].update(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)
    g.save(OUT/(key+'.glb'))
objects=[]
def save_obj(key,mesh,pos,role,region,owner=None,yaw=0):
    bounds=mesh.write(key);objects.append(dict(id=key,pos=pos,role=role,region=region,owner=owner,yaw=yaw,bounds=bounds))
def jar(m,x,y,z,r,h,col):
    profile=[(0,.6),(.12,.88),(.58,1),(.84,.78),(.92,.53),(1,.57)]
    for (a,ra),(b,rb) in zip(profile,profile[1:]):m.bar((x,y+a*h,z),(x,y+b*h,z),ra*r,col,8,rb*r)
    m.bar((x,y+h,z),(x,y+h+.015,z),r*.42,2,8)
def basket(m,x,y,z,r=.21):
    m.bar((x,y,z),(x,y+r*1.2,z),r*.72,6,10,r)
    for k in (.2,.5,.9):m.bar((x,y+r*k,z),(x,y+r*k+.018,z),r*(.77+k*.19),4,10)
def crate(m,x,y,z,w=.55):
    m.box(x,y+w*.4,z,w,w*.8,w*.84,5)
    for v in (-.38,.38):m.box(x+v*w,y+w*.4,z,.045,w*.8+.04,w*.84+.035,3)
def tree(m,x,z,h):
    m.bar((x,-.01,z),(x+.08,h*.65,z),h*.047,3,7,h*.025)
    for j in range(5):
        a=j*2.399;dx,dz=math.cos(a)*h*.17,math.sin(a)*h*.16
        m.bar((x,h*.43,z),(x+dx,h*.72,z+dz),h*.023,4,6,h*.014)
        y=h*(.64+.05*(j%3));cx,cz=x+dx,z+dz
        rings=[]
        for level,r in [(0,.10),(.065,.22),(.16,.25),(.25,.18),(.30,.055)]:
            rings.append([(cx+h*r*(1+.13*math.sin(3*k+j))*math.cos(k*math.tau/9+j),y+h*(level+.018*math.sin(k+j)),
                           cz+h*r*.92*math.sin(k*math.tau/9+j)) for k in range(9)])
        for n in range(len(rings)-1):
            for k in range(9):
                l=(k+1)%9
                m.face([rings[n][k],rings[n+1][k],rings[n+1][l],rings[n][l]],(19,19,18,17)[n] if (k+j)%4 else 20)
        m.face(rings[-1][::-1],17)
def rig_npc(key,coat,hat):
    body=Model();body.box(0,.53,0,.265,.32,.18,coat);body.box(0,.37,0,.29,.19,.206,coat)
    body.box(0,.456,.004,.285,.04,.207,3);body.bar((-.11,.66,.095),(.057,.48,.111),.021,8,4)
    for s in [-1,1]:
        body.box(s*.07,.163,0,.10,.25,.135,12);body.box(s*.07,.058,.023,.115,.105,.18,2)
    head=Model();head.box(0,-.108,0,.197,.20,.184,29);head.box(0,-.205,.005,.147,.035,.16,29)
    head.box(0,-.036,-.008,.21,.089,.19,30);head.box(0,-.114,-.084,.196,.14,.042,30)
    for s in (-1,1):
        head.box(s*.052,-.105,.094,.038,.014,.012,2);head.box(s*.054,-.084,.096,.043,.011,.014,30)
    if hat=='straw':
        head.bar((0,-.032,0),(0,.09,0),.22,6,12,.055)
    elif hat=='cap':head.box(0,.009,0,.16,.10,.155,12)
    else:head.box(0,.023,-.05,.10,.088,.09,30)
    arm=Model();arm.box(0,-.09,0,.09,.18,.12,coat);arm.box(0,-.183,.008,.081,.05,.10,8);arm.box(0,-.24,.011,.068,.07,.074,29)
    for suff,model in [('body',body),('head',head),('arm',arm)]:model.write(key+'-'+suff)
def build():
    bindings=[]
    defs={'land':('land',5),'streets':('streets',2.9),'doorways':('doorways',2),'bank':('bank',2.8),'river':('river',6.5),'berth':('berth',2.4),'main_bridge':('main_bridge',2.5),'second_bridge':('second_bridge',2.5)}
    for k in M['openLots']:defs[k]=('land' if 'garden' in k or 'plant' in k else 'mud',3.3)
    for k in C['buildings']:defs[k+'_floor']=('floor',2.2)
    for k,(kind,period) in defs.items():
        textured(k,kind,period);v=C['variants'][k];bindings.append((v['asset_id'],k))
    by=defaultdict(list)
    for aid,k in bindings:by[aid].append(k)
    (R/'visual_bindings.lua').write_text('return {\n'+'\n'.join('["'+aid+'"]={'+','.join('["'+k+'"]={path="quality_models/'+k+'.glb"}' for k in keys)+'},' for aid,keys in by.items())+'\n}',encoding='utf8')
    for st in M['structures']:
        k=st['id'];b=C['buildings'][k];p=b['profile'];w,h,d=b['WHD'];e=p['eave'];a=w/2+p['overhang'];v=d/2+p['overhang']
        reverse=b['ridgeAxis']!='across'
        if reverse:a,v=v,a
        def pt(u,y,z):return (z,y,u) if reverse else (u,y,z)
        roof=Model()
        for sign in (-1,1):
            for x in np.linspace(-a+.04,a-.04,max(6,round(2*a/.22))):
                roof.bar(pt(x,h+.015,0),pt(x,e+.017,sign*v),.032,15+(round((x+a)*9)%2),5)
            for t in np.arange(.2,1.01,.18):
                roof.bar(pt(-a,e+(h-e)*(1-t)+.014,sign*v*t),pt(a,e+(h-e)*(1-t)+.014,sign*v*t),.016,14,4)
            roof.bar(pt(-a,e-.025,sign*v),pt(a,e-.025,sign*v),.061,3,4)
        if st['family']=='hall':
            for sign in (-1,1):
                for sg in (-1,1):
                    for j in range(5):
                        u0=sg*(a-.66+j*.17);u1=sg*(a-.66+(j+1)*.17)
                        roof.bar(pt(u0,e+.03+j*j*.012,sign*v),pt(u1,e+.03+(j+1)**2*.012,sign*v),.088,14,6)
        roof.bar(pt(-a-.05,h+.05,0),pt(a+.05,h+.05,0),.083 if st['family']=='hall' else .062,13,6)
        pos=[*b['center']];xyz=[pos[0],0,pos[1]]
        save_obj(k+'-tiles',roof,xyz,'roof',st['family'],k,b['instanceYaw'])
        for role,sg in [('front',1),('rear',-1)]:
            f=Model();z=sg*(d/2+.018);dw=p['doorWidth'];pl=p['plinth'];sparse=st['family'] in ('landing','stall')
            for x in (-w*.47,w*.47,-dw*.54,dw*.54):
                if sparse and abs(x)<w*.4:continue
                f.box(x,(pl+e)/2,z,.085,e-pl,.09,3)
            f.box(0,e-.085,z,w,.13,.11,4)
            if not sparse:
                for sign in [-1,1]:
                    xx=sign*(w*.25+dw*.18);ww=min(.75,(w-dw)*.30);yy=pl+p['windowSill']+p['windowHeight']/2
                    if role=='rear' or sign>0:
                        f.box(xx,yy,z,ww,.53,.05,11)
                        for i in range(5):f.box(xx+(i-2)*ww*.23,yy,z+sg*.035,.027,.54,.035,3)
                        for off in [-.26,0,.26]:f.box(xx,yy+off,z+sg*.038,ww,.032,.04,4)
                if st['family']=='grain':
                    for dx in np.arange(-w*.38,w*.45,.25):f.box(dx,e-.36,z,.12,.16,.055,2)
                if st['family']=='hall':
                    for side in (-1,1):
                        f.box(side*w*.32,e-.28,z+sg*.08,.34,.24,.22,3);f.box(side*w*.32,e-.41,z+sg*.08,.20,.11,.16,5)
                    if role=='front':
                        for col in (-w*.43,-w*.26,w*.26,w*.43):
                            f.bar((col,pl,z+.24),(col,e-.20,z+.24),.101,3,8,.093)
                            f.bar((col,pl,z+.24),(col,pl+.15,z+.24),.14,11,8)
                            for j in range(3):f.box(col,e-.37+j*.095,z+.23,.22+j*.15,.093,.35+j*.08,4)
                        f.box(0,e-.32,z+.27,w*.96,.17,.31,3)
                        f.box(0,pl+p['doorHeight']+.19,z+.09,dw,.25,.09,3)
                        for side in [-1,1]:jar(f,side*(dw*.5+.14),pl+p['doorHeight']-.24,z+.1,.09,.20,24)
            save_obj(k+'-'+role+'-joinery',f,xyz,role,st['family'],k,b['instanceYaw'])
    decorate()
    for key,col,hat in [('boatman',4,'straw'),('pei',25,'cap'),('de',19,'cap'),('uncle',28,'cap'),('vendor',32,'bun'),('smith',37,'bun'),('farmer',17,'straw'),('resident',27,'bun'),('instructor',12,'cap')]:rig_npc(key,col,hat)
    (OUT/'objects.json').write_text(json.dumps(objects,ensure_ascii=False,indent=1),encoding='utf8')
    def lua(o):
        import json
        if isinstance(o,dict):return '{'+','.join(k+'='+lua(v) for k,v in o.items() if k!='bounds' and v is not None)+'}'
        if isinstance(o,list):return '{'+','.join(map(lua,o))+'}'
        return json.dumps(o)
    (R/'QualityObjects.lua').write_text('return '+lua(objects),encoding='utf8')

if __name__=='__main__':
    exec(compile((R/'quality_landscape.py').read_text(encoding='utf8'),str(R/'quality_landscape.py'),'exec'))
    build()
    print('built',len(objects),'scene groups')
