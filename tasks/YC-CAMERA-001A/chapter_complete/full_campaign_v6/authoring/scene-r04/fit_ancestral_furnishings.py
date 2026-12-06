"""Set the existing hall furnishings on the altar deck and floor at all draw distances."""
import argparse
import json
from pathlib import Path

import numpy as np

from build_north_residence_walls import source_triangles
from build_props import GAME, surface
from align_market_shelf import replace_values


SOURCE=Path("quality_models/hall-screens-manuscripts.glb")
FILES=(SOURCE,Path("scene_new/static-decor.glb"),Path("scene_new/overview-static-decor.glb"))
ALTAR=np.array((115.43033,.27,27.47687))


def labels():
    return ("west jar","east jar",*(f"manuscript {i+1}" for i in range(5)),"screen panels")


def key(vertex):
    return tuple(np.rint(np.asarray(vertex,dtype=np.float64)*10000).astype(np.int64))


def placement(baseline):
    source=source_triangles(baseline/SOURCE).reshape(-1,3)
    xyz=np.unique(source,axis=0)
    altar=source_triangles(GAME/"models/ancestral-main-rear-table.glb")+ALTAR
    ground=ALTAR[1]
    desk=altar[:,:,1].max()
    x,y,z=xyz.T
    screens=z<27.25
    paper=np.isclose(y,.918)|np.isclose(y,.942)
    jars=~(screens|paper)
    left=jars&(x<115)
    masks=[left,jars&~left]
    masks.extend(paper&(abs(x-(113.90+.31*i))<.113) for i in range(5))
    masks.append(screens)
    assert np.stack(masks).sum(axis=0).min()==np.stack(masks).sum(axis=0).max()==1
    placement={}
    measurements={}
    for i,(label,mask) in enumerate(zip(labels(),masks,strict=True)):
        vertices=xyz[mask].astype(float)
        lo,hi=vertices.min(0),vertices.max(0)
        original=(lo+hi)*.5
        if label=="screen panels":
            shift=np.array([0,ground-lo[1],-.105])
            assert lo[2]+shift[2]>26.87687+.11 and hi[2]+shift[2]<altar[:,:,2].min()-.025
        else:
            x_offset=(-.90,.90,-.60,-.30,0,.30,.60)[i]
            shift=np.array([ALTAR[0]+x_offset-original[0],desk-lo[1],ALTAR[2]+.072-original[2]])
            assert lo[0]+shift[0]>altar[:,:,0].min()+.08
            assert hi[0]+shift[0]<altar[:,:,0].max()-.08
            assert lo[2]+shift[2]>altar[:,:,2].min()+.20
            assert hi[2]+shift[2]<altar[:,:,2].max()-.13
        placement.update((key(vertex),shift) for vertex in vertices)
        measurements[label]={"old_base_H":float(lo[1]),"supported_base_H":float(lo[1]+shift[1]),
                             "old_bounds_H":[lo.tolist(),hi.tolist()],
                             "new_bounds_H":[(lo+shift).tolist(),(hi+shift).tolist()]}
    assert len(placement)==len(xyz)==216
    return placement,measurements


def apply(root):
    baseline=root/"before-assets"
    out=root/"candidate-assets"
    positions,report=placement(baseline)
    for relative in FILES:
        source=surface.GLB(baseline/relative)
        positions_in_file=set()
        changed={}
        accessors={p["attributes"]["POSITION"] for mesh in source.d["meshes"] for p in mesh["primitives"]}
        for index in sorted(accessors):
            old=source.read(index)
            # Absolute bounds allow quick scanning of large unrelated terrain buffers.
            pick=(old[:,0]>113.7)&(old[:,0]<117.04)&(old[:,1]>=.329)&(old[:,1]<1.66)&(old[:,2]>27.1)&(old[:,2]<27.9)
            point_ids=np.flatnonzero(pick)
            update=old.copy()
            for row in point_ids:
                marker=key(old[row])
                correction=positions.get(marker)
                if correction is not None:
                    update[row]=update[row]+correction
                    positions_in_file.add(marker)
            if not np.array_equal(old,update):
                replace_values(source,index,update)
                changed[index]=update
        assert positions_in_file==positions.keys(),relative
        dest=out/relative
        dest.parent.mkdir(parents=True,exist_ok=True)
        source.save(dest)
        verified=surface.GLB(dest)
        for index,points in changed.items():
            np.testing.assert_array_equal(verified.read(index),points)
    (root/"furnishings.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review",type=Path,required=True)
    apply(parser.parse_args().review.resolve())
