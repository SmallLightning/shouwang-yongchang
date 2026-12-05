"""Distinguish real intersections of ribbon panels from shared seams and corners."""
import numpy as np

def transverse_length(a,b):
    def normal(t):
        n=np.cross(t[1]-t[0],t[2]-t[0])
        return n/np.linalg.norm(n)
    def cut(tri,d,axis):
        points=[v for v,s in zip(tri,d) if abs(s)<=1e-9]
        for i in range(3):
            j=(i+1)%3
            if d[i]*d[j]<-1e-18:
                points.append(tri[i]+(tri[j]-tri[i])*d[i]/(d[i]-d[j]))
        if not points:
            return None
        values=np.asarray(points)@axis
        return float(values.min()),float(values.max())
    n,nn=normal(a),normal(b)
    axis=np.cross(n,nn)
    size=np.linalg.norm(axis)
    if size<1e-9:
        return 0.0
    axis/=size
    ca=cut(a,(a-b[0])@nn,axis)
    cb=cut(b,(b-a[0])@n,axis)
    if ca is None or cb is None:
        return 0.0
    return max(0.0,min(ca[1],cb[1])-max(ca[0],cb[0]))

def self_check(triangles,broad):
    candidates,_=broad(triangles,triangles)
    hits=[]
    touch=0
    for i,j in candidates:
        if i>=j:
            continue
        a,b=triangles[i],triangles[j]
        a_dist=np.linalg.norm(a[:,None]-b[None,:],axis=2)
        same=a[np.min(a_dist,axis=1)<1e-8]
        length=transverse_length(a,b)
        seam=float(np.linalg.norm(same[1]-same[0])) if len(same)==2 else 0.0
        if length>seam+1e-7:
            hits.append({"triangles":[int(i),int(j)],"intersection_length":float(length),"known_seam_length":seam})
        else:
            touch+=1
    return {"unintended_transverse_pairs":hits,"broad_phase_points_or_seams":touch}
