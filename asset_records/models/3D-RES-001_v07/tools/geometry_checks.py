"""World-space cuboid face checks, including X/Y/Z rotated cubes."""
import itertools,math
import numpy as np

FACE_IDS={'west':(0,4,6,2),'east':(1,3,7,5),'down':(0,1,5,4),'up':(2,6,7,3),'north':(0,2,3,1),'south':(4,5,7,6)}
def vertices(c):
    lo=c['from'];hi=c['to'];p=np.array([[hi[k] if bits&(1<<k) else lo[k] for k in range(3)] for bits in range(8)],float)
    # Corner bits are X, Y, Z. Generic cubes rotate about their explicit pivot.
    origin=np.array(c.get('origin',[0,0,0]),float);angles=np.radians(c.get('rotation',[0,0,0]));mat=np.eye(3)
    for axis,angle in enumerate(angles):
        co=math.cos(angle);si=math.sin(angle)
        r=[np.array([[1,0,0],[0,co,-si],[0,si,co]]),np.array([[co,0,si],[0,1,0],[-si,0,co]]),np.array([[co,-si,0],[si,co,0],[0,0,1]])][axis]
        mat=mat@r
    return (p-origin)@mat.T+origin

def signed_area(poly):
    return .5*sum(np.cross(poly[(i+1)%len(poly)]-poly[i],poly[(i+2)%len(poly)]-poly[(i+1)%len(poly)]) for i in range(len(poly))) if len(poly)<3 else .5*sum(poly[i][0]*poly[(i+1)%len(poly)][1]-poly[(i+1)%len(poly)][0]*poly[i][1] for i in range(len(poly)))
def overlap_area(subject,clip):
    subject=[np.array(p,float) for p in subject];clip=[np.array(p,float) for p in clip]
    if signed_area(clip)<0:clip.reverse()
    for start,end in zip(clip,clip[1:]+clip[:1]):
        old=subject;subject=[]
        if not old:break
        edge=end-start
        def distance(p):return edge[0]*(p[1]-start[1])-edge[1]*(p[0]-start[0])
        previous=old[-1];dp=distance(previous)
        for point in old:
            dc=distance(point)
            if (dc>=-1e-8)!=(dp>=-1e-8):subject.append(previous+(point-previous)*(dp/(dp-dc)))
            if dc>=-1e-8:subject.append(point)
            previous=point;dp=dc
    return abs(signed_area(subject)) if len(subject)>=3 else 0

def audit(cubes):
    buckets={};bounds={};result=[]
    for c in cubes:
        points=vertices(c);bounds[c['name']]=[points.min(axis=0).tolist(),points.max(axis=0).tolist()]
        centre=points.mean(axis=0)
        for face,ids in FACE_IDS.items():
            quad=points[list(ids)];normal=np.cross(quad[1]-quad[0],quad[2]-quad[0]);normal/=np.linalg.norm(normal)
            if np.dot(normal,quad.mean(axis=0)-centre)<0:normal=-normal
            dist=np.dot(normal,quad[0]);key=tuple(np.round(np.r_[normal,dist],5))
            drop=int(np.argmax(np.abs(normal)));uv=np.delete(quad,drop,axis=1)
            for name,other_face,other in buckets.setdefault(key,[]):
                if name==c['name']:continue
                if np.any(np.minimum(uv.max(axis=0),other.max(axis=0))-np.maximum(uv.min(axis=0),other.min(axis=0))<=1e-6):continue
                area=overlap_area(uv,other)
                if area>1e-6:result.append({'first':name,'first_face':other_face,'second':c['name'],'second_face':face,'overlap_BB2':round(area,6)})
            buckets[key].append((c['name'],face,uv))
    return result,bounds
