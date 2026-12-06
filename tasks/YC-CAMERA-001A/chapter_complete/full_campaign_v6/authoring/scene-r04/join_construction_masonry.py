"""Join the fitted construction sections and release an editable Blender source."""
import argparse
import json
from pathlib import Path
import sys

import bmesh
import bpy
import numpy as np


def make_mesh(part, collection):
    mesh = bpy.data.meshes.new(part["name"])
    mesh.from_pydata(part["vertices"], [], part["faces"])
    mesh.update()
    obj = bpy.data.objects.new(part["name"],mesh)
    collection.objects.link(obj)
    return obj


def boolean(target, other, operation):
    modifier=target.modifiers.new("Fit surveyed wall junction","BOOLEAN")
    modifier.operation=operation
    modifier.solver="EXACT"
    modifier.object=other
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(other,do_unlink=True)


def clear_aisles(parts):
    """Clear the inboard curb only where adjacent equal-height runs turn."""
    ends=[]
    for item in parts:
        x,z,c,s,low,high=item["line"]
        for edge,direction in ((low,1),(high,-1)):
            contact=np.array([x+s*edge,z+c*edge])
            ends.append((item,contact,edge,direction))
    for item,contact,edge,direction in ends:
        h=item["deck"]
        x,z,c,s,_,_=item["line"]
        equal=any(other is not item and other["deck"]==h and np.linalg.norm(contact-p)<.07
                  for other,p,_,_ in ends)
        if not equal:
            continue
        low,high=sorted((edge-direction*.027,edge+direction*1.18))
        vertices=[(x+c*u+s*v,y,z-s*u+c*v) for y in (h,h+.225)
                  for u,v in ((-1.349,low),(-1.349,high),(1.349,high),(1.349,low))]
        faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        yield dict(name="Clear walkway at bend",vertices=vertices,faces=faces)


def merge(works, group):
    objects=[make_mesh(p,group) for p in works]
    target=objects[0]
    bpy.context.view_layer.objects.active=target
    target.select_set(True)
    for other in objects[1:]:
        boolean(target,other,"UNION")
    for aisle in clear_aisles(works):
        boolean(target,make_mesh(aisle,group),"DIFFERENCE")
    mesh=target.data
    mm=bmesh.new()
    mm.from_mesh(mesh)
    bmesh.ops.dissolve_degenerate(mm,dist=.000005,edges=list(mm.edges))
    bmesh.ops.recalc_face_normals(mm,faces=list(mm.faces))
    nonmanifold=sum(not edge.is_manifold for edge in mm.edges)
    volume=mm.calc_volume(signed=True)
    assert nonmanifold==0 and volume>0,(target.name,nonmanifold,volume)
    mm.to_mesh(mesh)
    mm.free()
    mesh.update()
    mesh.calc_loop_triangles()
    vertices=np.array([tuple(v.co) for v in mesh.vertices],dtype=np.float32)
    triangles=vertices[[tuple(t.vertices) for t in mesh.loop_triangles]]
    assert len(triangles)>100
    return target,triangles,volume


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work",type=Path,required=True)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    work=args.work.resolve()
    data=json.loads((work/"surveyed-sections.json").read_text(encoding="utf-8"))
    bpy.context.preferences.filepaths.save_version=0
    outcomes={}
    for stage,parts in data.items():
        group=bpy.data.collections.new("Installed curtain · "+stage)
        bpy.context.scene.collection.children.link(group)
        obj,triangles,volume=merge(parts,group)
        obj.name=f"{stage} · continuous construction curtain"
        obj.hide_set(True)
        obj.hide_render=True
        np.save(work/f"{stage}-union.npy",triangles)
        outcomes[stage]=dict(spans=len(parts),triangles=len(triangles),
                             volume_H3=round(volume,5),nonmanifold_edges=0)
    (work/"union-audit.json").write_text(json.dumps(outcomes,indent=2),encoding="utf-8")
    bpy.ops.wm.save_as_mainfile(filepath=str(work/"construction-curtain.blend"),compress=True)
    print(json.dumps(outcomes),flush=True)


if __name__=="__main__":
    main()
