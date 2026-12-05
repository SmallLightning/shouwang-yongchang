import json,runpy,sys
from pathlib import Path
import numpy as np


def main():
    source,glb,rig,cert,oldmethod=map(Path,sys.argv[1:])
    h=runpy.run_path(str(rig)); p=runpy.run_path(str(cert)); j=runpy.run_path(str(oldmethod))
    m=h['Model'](glb); m.boxes=p['enclose_exported_cubes'](m)
    pieces={b['name']:b for b in json.loads(source.read_bytes())['elements']}
    requested={"Chest":["shoulder join left","shoulder join right"]}
    for side in "LR":
        requested["UpperArm"+side]=[f"{a} {side}" for a in ("bridging shoulder cloth","sloped ochre top",
                                         "rear sleeve crown bevel","upper short sleeve")]
    for side in "LR":
        requested["Forearm"+side]=[f"forearm volume {side}"]
    rest=m.world({},0.)
    lookup={}
    for root,parts in requested.items():
        idx=m.ids[root]
        centers=h['transform'](m.boxes[idx],rest[idx])[0]*16
        for name in parts:
            cube=pieces[name]
            low,high,pivot=(np.asarray(cube[label]) for label in ('from','to','origin'))
            angles=np.asarray(cube.get('rotation',(0,0,0)))
            c=pivot+h['rotations'](angles,'ZYX',np.ones(3))@((low+high)/2-pivot)
            errs=np.linalg.norm(centers-c,axis=1)
            k=int(errs.argmin())
            assert errs[k]<2e-5 and (idx,k) not in lookup.values(),(name,float(errs[k]))
            lookup[name]=idx,k
    attributes=m.doc["meshes"][0]["primitives"][0]["attributes"]
    points=m.acc(attributes["POSITION"])
    joints=m.acc(attributes["JOINTS_0"])[:,0]
    signs=np.asarray(p["SIGNS"])
    for label,(index,k) in lookup.items():
        center,axes,extent=(values[k] for values in h["transform"](m.boxes[index],rest[index]))
        corners=center+(signs*extent)@axes.T
        physical=points[joints==index].reshape(-1,24,3)[k]
        error=np.linalg.norm(corners[:,None,:]-physical[None,:,:],axis=-1).min(axis=1).max()
        assert error < j["GUARD"]/2, (label,error)
    pairs={
        side:((f"shoulder join {tag}",f"bridging shoulder cloth {side}"),
              (f"bridging shoulder cloth {side}",f"upper short sleeve {side}"),
              (f"bridging shoulder cloth {side}",f"sloped ochre top {side}"),
              (f"bridging shoulder cloth {side}",f"rear sleeve crown bevel {side}"),(f"upper short sleeve {side}",f"forearm volume {side}"))
        for side,tag in (("L","left"),("R","right"))
    }
    fn=j["certified_seams"]
    function_globals=fn.__globals__
    previous=m.curves
    out={}
    for clip in m.doc['animations']:
        name=clip['name']
        tracks=previous(name)
        duration=max(float(t[-1]) for group in tracks.values() for t,_ in group.values())
        normalized={node:{field:(seq/duration,values) for field,(seq,values) in slot.items()} for node,slot in tracks.items()}
        m.curves=lambda _: normalized
        details={}
        for side,seq in pairs.items():
            # Report failed contacts individually so they cannot be hidden by another passing seam.
            for first,second in seq:
                function_globals["ENDS"]=((first,second),)
                try:
                    result=fn(m,h,p,name,lookup)
                    details[(first,second)]={"intervals":len(result),"min_radius_bb":min(x[2] for x in result)}
                except RuntimeError as exc:
                    details[(first,second)]={"failed":str(exc)}
        out[name]=[{"a":a,"b":b,**r} for (a,b),r in details.items()]
    print(json.dumps(out))


if __name__=="__main__":
    main()
