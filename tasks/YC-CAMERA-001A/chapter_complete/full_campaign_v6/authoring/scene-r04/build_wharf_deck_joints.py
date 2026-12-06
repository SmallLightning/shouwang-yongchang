"""Fit the timber deck joints to the active wharf planks and retire the overlapping flat pad."""
import argparse
from pathlib import Path

import numpy as np

from build_granary_shell import write_closed_white
from build_market_stall_frames import join_rings
from build_north_residence_walls import source_triangles
from build_props import Asset, finish, maps, surface
from build_road_props import pack_charts

KIT="wharf-deck-joints"
MODEL="scene_new/wharf-under-planks.glb"
OUT={KIT:MODEL}
ORIGIN=(51.18,0,53.48)
PLANKS="scene_new/03-wharf-color.glb"

surface.MATERIALS.update({
    "wharf-seam":((113,83,57),.97,"wood"),
    "wharf-bearer":((129,88,55),.92,"wood"),
    "wharf-return":((115,76,48),.91,"wood"),
    "wharf-peg":((156,115,73),.86,"wood"),
    "wharf-bed":((106,99,85),.98,"stone"),
    "wharf-stone-grey":((139,132,114),.97,"stone"),
    "wharf-stone-ochre":((150,136,111),.97,"stone"),
})

def front(x): return -1.547-.028*x

def bank(x): return 2.175-.198*x

def plank_seams(baseline):
    tris=source_triangles(baseline/PLANKS)
    top=tris[np.all(abs(tris[:,:,1]-.035)<.000001,axis=1)]
    limits=sorted((float(min(a[:,0])),float(max(a[:,0]))) for a in top)
    boards=[]
    for lo,hi in limits:
        if boards and lo<=boards[-1][1]+.00001:
            boards[-1][1]=max(hi,boards[-1][1])
        else:
            boards.append([lo,hi])
    assert len(boards)==22 and len(top)==44
    seams=[(right[0]+left[1])*.5 for left,right in zip(boards,boards[1:])]
    assert all(.0119<right[0]-left[1]<.0121 for left,right in zip(boards,boards[1:]))
    return seams

def trapezoid(a,name,left,right,front_z,back_z,low,high,material):
    points=((left,front_z(left)),(right,front_z(right)),(right,back_z(right)),(left,back_z(left)))
    lower=[(x,low,z) for x,z in points]
    upper=[(x,high,z) for x,z in points]
    join_rings(a,name,lower,upper,material)

def kit(baseline):
    a=Asset(KIT,(5.948,.466,4.365))
    seams=plank_seams(baseline)
    # The slightly recessed lips close each visual seam inside the real deck.
    for i,x in enumerate(seams,1):
        trapezoid(a,f"Plank seams::Lapped fillet {i:02d}",x-.012,x+.012,
                  lambda u:front(u)+.009,lambda u:bank(u)-.010,-.042,.020,"wharf-seam")
    trapezoid(a,"Bank edge::Continuous bedding course",-2.932,2.932,
              lambda x:bank(x)-.255,lambda x:bank(x)-.023,-.427,-.195,"wharf-bed")
    joins=(-2.946,-1.67,-.43,.85,2.12,2.946)
    for i,(lo,hi) in enumerate(zip(joins,joins[1:])):
        trapezoid(a,f"Bank edge::Ledger beam {i+1}",lo,hi,
                  lambda x:bank(x)-.203,lambda x:bank(x)-.049,-.201,-.067,"wharf-bearer")
    for k,(b,top) in enumerate(((-.402,-.298),(-.298,-.196))):
        ends=[-2.930]
        for j in range(1,12):
            ends.append(-2.93+j*.480+.205*k+((3*j+2*k)%5-2)*.024)
        ends.append(2.930)
        for i,(u,v) in enumerate(zip(ends,ends[1:])):
            trapezoid(a,f"Bank edge::Facing stone {k+1}.{i+1:02d}",u+.005,v-.005,
                      lambda x:bank(x)-.272,lambda x:bank(x)-.164,b+.004,top-.002,
                      "wharf-stone-grey" if (i+k)%3 else "wharf-stone-ochre")
    for j,x in enumerate((-2.680,-1.330,.020,1.370,2.720),1):
        end=bank(x)-.103
        trapezoid(a,f"Under floor::Seated bearer extension {j}",x-.070,x+.070,
                  lambda _:1.153,lambda u:bank(u)-.090,-.162,-.0685,"wharf-return")
        a.box(f"Under floor::Tenon key {j}",(x,-.145,end),(.068,.061,.075),"wharf-peg")
    for sign in (-1,1):
        x=sign*2.862
        trapezoid(a,f"Short end::Rim joist {sign:+d}",x-.067,x+.067,
                  lambda u:front(u)+.075,lambda u:bank(u)-.129,-.176,-.068,"wharf-return")
        for z in (-1.13,.85):
            a.box(f"Short end::Fastener {sign:+d} at {z:+.2f}",(x+sign*.067,-.120,z),
                  (.018,.038,.038),"wharf-peg")
    return a

def stage_code(baseline,target):
    scene=(baseline/"V6Scene.lua").read_bytes()
    newline=b"\r\n" if b"\r\n" in scene else b"\n"
    key=b"function Scene.install(c)"+newline+b" local g=c.g"+newline
    insert=(b" -- The old berth is a flat reference pad for the shared map registry."+newline
            +b" -- V6 renders the fitted plank deck and its bearings in this scene."+newline
            +b" g.registry.items.berth.node.visible=false"+newline)
    assert scene.count(key)==1 and b"items.berth.node.visible" not in scene
    old=(b"  if spec.fit then"+newline+b"   local range=math.max(spec.fit[1],spec.fit[2],spec.fit[3])<1 and 11 or 20")
    detail=(b"  local range=spec.detailRange"+newline+
            b"  if spec.fit then range=math.max(spec.fit[1],spec.fit[2],spec.fit[3])<1 and 11 or 20 end"+newline+
            b"  if range then")
    assert scene.count(old)==1
    (target/"V6Scene.lua").write_bytes(scene.replace(key,key+insert,1).replace(old,detail,1))
    placement=(baseline/"V6SceneData.lua").read_bytes()
    original=b'["path"]="scene_new/wharf-under-planks.glb",["pos"]={0,0,0}'
    update=b'["path"]="scene_new/wharf-under-planks.glb",["pos"]={51.18,0,53.48},["detailRange"]=18'
    assert placement.count(original)==1
    (target/"V6SceneData.lua").write_bytes(placement.replace(original,update,1))

def prepare(root):
    work=root/"work"
    baseline=root/"before-assets"
    asset=kit(baseline)
    write_closed_white(asset,work,MODEL,(.004,.0015,.033,.008,.019))
    white_path=root/"white-assets"/MODEL
    white=white_path.read_bytes()
    maps(work,(KIT,),OUT,{KIT:(1024,(82,73,65,57,51,45,40,35,30,25))},details=lambda *_:None,packer=pack_charts)
    checker=root/"checker-assets"/MODEL
    checker.parent.mkdir(parents=True,exist_ok=True)
    white_path.replace(checker)
    white_path.write_bytes(white)
    target=root/"candidate-assets"
    target.mkdir(exist_ok=True)
    stage_code(baseline,target)

def build(root):
    work=root/"work"
    finish(work,(KIT,),OUT,(768,384,512))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("prepare","finish"))
    parser.add_argument("--review",type=Path,required=True)
    args=parser.parse_args()
    {"prepare":prepare,"finish":build}[args.stage](args.review.resolve())
