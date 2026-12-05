"""Keep hand and forearm clearance at least at the source walk's framewise level."""
from itertools import product
import runpy
import numpy as np


def guard(asset, fit, model, base, poses):
    box=runpy.run_path(str(asset/"appearance-v18-review/verify-continuous-clearance.py"))["enclose_exported_cubes"](model)
    signed=runpy.run_path(str(asset/"appearance-v27-review/probe-drape.py"))["signed_gaps"]
    euler=runpy.run_path(str(asset/"appearance-v30-review/author-stops.py"))["euler"]
    result={}
    for side in "LR":
        upper=model.ids["UpperArm"+side]
        parent=model.parents[upper]
        segments=[model.ids[k+side] for k in ("Forearm","Hand")]
        options=np.asarray(list(product((-4,0,4),(-4,0,4),np.arange(0.,19.,1.))),dtype=float)
        options[:,2]*=-1 if side=="L" else 1
        all_rows=[]
        for i,(a,p) in enumerate(zip(base,poses)):
            def gather(names,node_matrices):
                return fit["concatenated"](fit["transform"](box[model.ids[n]],node_matrices[model.ids[n]]) for n in names)
            arms=fit["concatenated"](fit["transform"](box[n],a[n]) for n in segments)
            skirts=("SkirtL","SkirtR")
            threshold=min(.1,float(signed(arms,gather(skirts,a)).min()*16))
            local=np.linalg.inv(a[parent])@a[upper]
            relative={segments[0]:np.linalg.inv(a[upper])@a[segments[0]],
                      segments[1]:np.linalg.inv(a[segments[0]])@a[segments[1]]}
            shifts=options if 0<i<len(base)-1 else np.zeros((1,3))
            seq=np.broadcast_to(local,(len(shifts),4,4)).copy()
            seq[:,:3,:3]=fit["rotations"](euler(local[:3,:3])+shifts,"ZYX",(1,1,1))
            top=p[parent]@seq
            fore=top@relative[segments[0]]
            hand=fore@relative[segments[1]]
            sets=[fit["transform"](box[n],m) for n,m in zip(segments,(fore,hand))]
            joined=tuple(np.concatenate([pieces[j] for pieces in sets],axis=1 if j<2 else 0) for j in range(3))
            skirt_gap=signed(joined,gather(skirts,p)).min(axis=(1,2))*16
            leg_gap=signed(joined,gather(fit["LEGS"],p)).min(axis=(1,2))*16
            accepted=np.flatnonzero((skirt_gap>=threshold-1e-6)&(leg_gap>=.10))
            if not len(accepted):
                raise RuntimeError(f"{side} arm cannot retain clearance at sample {i}; best {skirt_gap.max():.5f} BB")
            directions=shifts[accepted]
            cost=np.sum(directions*directions,axis=1)
            shortlist=accepted[np.argsort(cost)[:24]]
            all_rows.append((shifts[shortlist],cost[np.argsort(cost)[:24]],top[shortlist],
                             fore[shortlist],hand[shortlist],skirt_gap[shortlist],leg_gap[shortlist],threshold))
        flow=np.asarray([0.])
        links=[]
        for i in range(1,len(all_rows)):
            now,cost,*_=all_rows[i]
            prev=all_rows[i-1][0]
            compare=flow[:,None]+5*np.sum((prev[:,None,:]-now[None,:,:])**2,axis=-1)
            parent_index=compare.argmin(axis=0)
            flow=cost+compare[parent_index,np.arange(len(now))]
            links.append(parent_index)
        path=[int(flow.argmin())]
        for link in reversed(links):
            path.append(int(link[path[-1]]))
        path.reverse()
        details=[]
        for i,(j,row) in enumerate(zip(path,all_rows)):
            shift,score,top,fore,hand,gap,leg,threshold=row
            poses[i][upper]=top[j]
            poses[i][segments[0]]=fore[j]
            poses[i][segments[1]]=hand[j]
            details.append({"rotation_offset_degrees":shift[j].tolist(),"skirt_gap_bb":float(gap[j]),
                            "leg_gap_bb":float(leg[j]),"source_narrowest_skirt_gap_threshold_bb":threshold})
        result[side]=details
    return result

