"""Search a continuous center apron without changing the R1 animations or bindings."""
import sys
from pathlib import Path

base=Path(sys.argv.pop(1)).read_text(encoding='utf-8-sig')
prefix=base[:base.index('EPS=')]
search=r'''
import math
poses=[]
for clip in packed.doc['animations']:
    curve=packed.curves(clip['name'])
    poses.extend([[world[i] for i in sk['joints']] for time in np.linspace(0,1,args.samples)
                  for world in [packed.world(curve,time)]])
pose=np.asarray(poses)
ti=np.array([i for i,b in enumerate(bones) if b.startswith(('Thigh','Shin','Foot','Hand','Forearm','UpperArm','Shoulder'))
           or any(tag in names[i] for tag in ('pouch','tool tag','waist fastening dot','tool loop'))])
target=pose[:,joint[ti]]
tc=np.einsum('fpij,pj->fpi',target[:,:,:3,:3],c[ti])+target[:,:,:3,3]
ta=target[:,:,:3,:3]@a[ti]
thr=rad[ti]
te=np.einsum('fpij,pj->fpi',abs(ta),thr)
belt=names.index('Hips/main waist belt')
skin_index=joint[belt]
inv=bind[skin_index]
m=pose[:,skin_index]
dR=m[:,:3,:3]@inv[:3,:3]
dT=(m@inv)[:,:3,3]
def rotation(angle):
    angle=math.radians(angle); sn,cs=math.sin(angle),math.cos(angle)
    return np.array([[1,0,0],[0,cs,-sn],[0,sn,cs]])
def box(lo,hi,angle):
    low,high=np.array(lo),np.array(hi)
    return (low+high)/32,rotation(angle),(high-low)/32
def clearance(part):
    pc,pa,pr=part
    center=dR@pc+dT
    axes=dR@pa
    extent=np.einsum('fij,j->fi',abs(axes),pr)
    dx=tc-center[:,None]
    overlap=(abs(dx)<=te+extent[:,None]+.003/16).all(-1)
    f,j=np.where(overlap)
    if len(f):
        gap=sat(dx[f,j],axes[f],ta[f,j],pr,thr[j])
        if np.any(gap<.003/16):return False
    return True
def joined(left,right):
    p,A,h=left
    q,B,k=right
    return -float(sat(q-p,A,B,h,k))*16
def spec(width,low,high,surface_back,surface_front,angle,side):
    z0,z1=sorted((surface_back*side,surface_front*side))
    return {'from':[-width/2,low,z0],'to':[width/2,high,z1],'angle_deg':-side*angle}
def body(s):
    return box(s['from'],s['to'],s['angle_deg'])

seat=(c[belt],a[belt],rad[belt])
choice={}
for key,side in (('front',-1),('rear',1)):
    # Keep the upper seat flush with the belt. Extend the hanging piece only as far as clearance permits.
    for low,width in itertools.product((11.80,12.02,12.18,12.35),(1.48,1.32,1.18,1.02,.84,.68)):
        selected=None
        for outer,angle,middle in itertools.product((2.4,2.5,2.6,2.7,2.8,2.9,3.0,3.15,3.3,3.45,3.58,3.72),(0,4,8,12,16,20,24),(14.45,14.26,14.0)):
            upper=spec(width+.12,middle-.20,15.36,2.055,outer-.11,0,side)
            low_part=spec(width,low,middle,outer-.26,outer+.03,angle,side)
            up,down=body(upper),body(low_part)
            center=inv[:3,:3]@up[0]+inv[:3,3]
            at_belt=(center,inv[:3,:3]@up[1],up[2])
            if joined(at_belt,seat)<.04 or joined(up,down)<.06:
                continue
            if clearance(down) and clearance(up):
                selected=(upper,low_part)
                break
        if selected:
            choice[key]={'upper':selected[0],'lower':selected[1],'width_bb':width}
            print(key,choice[key],flush=True)
            break
    if key not in choice:
        print('no valid position',key,flush=True)
        raise ValueError('No viable panel')
args.output.write_text(json.dumps(choice,indent=2)+'\n',encoding='utf-8')
'''
exec(compile(prefix+search,'apron-geometry-search','exec'))
