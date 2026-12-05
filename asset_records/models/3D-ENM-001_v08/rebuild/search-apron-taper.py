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

choice=json.loads((args.output.parent/'APRON_TRANSFORMS.json').read_bytes())
base_front=body(choice['front']['upper'])
base_tail=body(choice['front']['lower'])
front_shapes={}
for name, y0, y1, width_options, pocket in (
    ('top_face',14.42,15.20,(1.54,1.42,1.30,1.18,1.06,.92,.86),base_front),
    ('middle_face',13.28,14.52,(1.42,1.32,1.22,1.12,1.02,.92,.86,.76),base_tail),
):
    for width,z,angle in itertools.product(width_options,(2.30,2.38,2.43,2.49,2.53,2.58,2.66,2.7),(0,4,8,12)):
        candidate=spec(width,y0,y1,z-.22,z,angle,-1)
        part=body(candidate)
        if joined(part,pocket)>.04 and clearance(part):
            front_shapes[name]=candidate
            print(name,candidate,flush=True)
            break
    else:
        raise ValueError('No stepped face shape found for '+name)
choice['front'].update(front_shapes)
args.output.write_text(json.dumps(choice,indent=2)+'\n',encoding='utf-8')
'''
exec(compile(prefix+search,'apron-geometry-search','exec'))
