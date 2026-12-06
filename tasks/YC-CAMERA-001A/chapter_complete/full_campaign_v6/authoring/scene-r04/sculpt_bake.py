"""Sculpt the named high parts and bake onto the triangulated low mesh."""

import argparse
import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"map-r02"))
from bake_layout_normals import collection, material, mesh_object


PROFILES = {
    "water-gate-pier": (.025, .0075, .16, .042, .078),
    "water-gate-coping": (.018, .005, .15, .033, .060),
    "water-gate-arch": (.014, .004, .14, .034, .070),
    "fort-torch-support": (.0040, .0007, .024, .008, .017),
    "heritage-exhibit": (.0055, .0014, .070, .012, .030),
    "landing-sleeping-mat": (.0029, .0012, .025, .004, .008),
    "worksite-marker-stakes": (.0038, .0009, .026, .006, .016),
    "landing-reed-clump": (.0020, .0006, .026, .004, .013),
}


def triangulate(data):
    result=dict(data,parts=[])
    for part in data["parts"]:
        faces,uvs=[],[]
        for face,chart in zip(part["faces"],part["uvs"]):
            for j in range(1,len(face)-1):
                faces.append((face[0],face[j],face[j+1]))
                uvs.append((chart[0],chart[j],chart[j+1]))
        result["parts"].append(dict(part,faces=faces,uvs=uvs))
    return result


def build(folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    data=json.loads((folder/"mesh.json").read_text(encoding="utf-8"))
    key=data["id"]
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    scene.render.threads_mode="FIXED"
    scene.render.threads=3
    scene.cycles.device="CPU"
    scene.cycles.samples=1
    scene.render.bake.margin_type="EXTEND"
    bpy.context.preferences.filepaths.save_version=0
    sculpt_group=collection("High · segmented worked edges")
    low_group=collection("Low · fixed triangles and UV")
    high=mesh_object(data,sculpt_group)
    low=mesh_object(triangulate(data),low_group)
    high.name=key+" High"
    low.name=key+" Low"
    edge,grain,scale,cage,distance=data["bakeProfile"] if "bakeProfile" in data else PROFILES[key]
    bevel=high.modifiers.new("Rounded and cut exposed edges","BEVEL")
    bevel.width=edge
    bevel.segments=5
    bevel.limit_method="ANGLE"
    bevel.angle_limit=.25
    relief=high.modifiers.new("Sculpt sampling grid","SUBSURF")
    relief.subdivision_type="SIMPLE"
    relief.levels=2
    relief.render_levels=2
    noise=bpy.data.textures.new("Tool marks and wear",type="CLOUDS")
    noise.noise_scale=scale
    noise.noise_depth=2
    tooling=high.modifiers.new("Carving and surface variation","DISPLACE")
    tooling.texture=noise
    tooling.strength=grain
    tooling.texture_coords="LOCAL"

    size=data["atlasSize"]
    image=bpy.data.images.new("High to low · tangent normals",width=size,height=size,alpha=False)
    image.colorspace_settings.name="Non-Color"
    mat,target=material(folder,image)
    low.data.materials.append(mat)
    saved=[]
    spacing=max(data["size"])+2
    for obj in (low,high):
        positions=[v.co.copy() for v in obj.data.vertices]
        saved.append(positions)
        for vertex in obj.data.vertices:
            group=vertex.groups[0].group
            vertex.co.x+=spacing*(group%10)
            vertex.co.y+=spacing*(group//10)
        obj.data.update()
        obj.select_set(True)
    bpy.context.view_layer.objects.active=low
    bpy.context.view_layer.update()
    eval_obj=high.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=eval_obj.to_mesh()
    high_faces=len(mesh.polygons)
    eval_obj.to_mesh_clear()
    assert high_faces>len(low.data.polygons)*5
    bpy.ops.object.bake(type="NORMAL",normal_space="TANGENT",use_selected_to_active=True,
                       cage_extrusion=cage,max_ray_distance=distance,margin=4)
    coverage=bpy.data.images.new("Projection coverage",width=size,height=size,alpha=False)
    coverage.colorspace_settings.name="Non-Color"
    source=bpy.data.materials.new("Coverage test · white emission")
    source.use_nodes=True
    nodes=source.node_tree.nodes
    color=nodes.new("ShaderNodeEmission")
    color.inputs["Color"].default_value=(1,1,1,1)
    source.node_tree.links.new(color.outputs[0],nodes.get("Material Output").inputs["Surface"])
    high.data.materials.append(source)
    target.image=coverage
    bpy.ops.object.bake(type="EMIT",use_selected_to_active=True,
                       cage_extrusion=cage,max_ray_distance=distance,margin=0)
    coverage.filepath_raw=str(folder/"ray-hit.png")
    coverage.file_format="PNG"
    coverage.save()
    high.data.materials.clear()
    target.image=image
    for obj,positions in zip((low,high),saved):
        for vertex,pt in zip(obj.data.vertices,positions):
            vertex.co=pt
        obj.data.update()
    image.filepath_raw=str(folder/"baked-normal.png")
    image.file_format="PNG"
    image.save()
    image.pack()
    node=mat.node_tree.nodes.new("ShaderNodeNormalMap")
    node.location=(-370,-250)
    mat.node_tree.links.new(target.outputs["Color"],node.inputs["Color"])
    mat.node_tree.links.new(node.outputs["Normal"],mat.node_tree.nodes.get("Principled BSDF").inputs["Normal"])
    target.name="Tangent Map"
    high.select_set(False)
    high.hide_set(True)
    high.hide_render=True
    scene["asset_id"]=key
    scene["high_faces"]=high_faces
    scene["low_triangles"]=len(low.data.polygons)
    (folder/"topology.json").write_text(json.dumps({"low_triangles":len(low.data.polygons),
        "high_polygons":high_faces,"editable_parts":len(data["parts"]),
        "cage_extrusion_H":cage,"max_ray_distance_H":distance}),encoding="utf-8")
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/(key+".blend")),compress=True)
    print(f"{key}: {high_faces} high polygons -> {len(low.data.polygons)} low triangles",flush=True)


def final_material(folder):
    path=folder/(folder.name+".blend")
    bpy.ops.wm.open_mainfile(filepath=str(path))
    bpy.context.preferences.filepaths.save_version=0
    low=bpy.data.objects[folder.name+" Low"]
    node=low.data.materials[0].node_tree.nodes["Tangent Map"]
    normal=bpy.data.images.load(str(folder/"normal.png"),check_existing=False)
    normal.colorspace_settings.name="Non-Color"
    normal.pack()
    node.image=normal
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("bake","final"))
    parser.add_argument("--work",type=Path,required=True)
    parser.add_argument("--only",nargs="+")
    options=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    for folder in sorted(options.work.iterdir()):
        if (folder/"mesh.json").exists() and (not options.only or folder.name in options.only):
            {"bake":build,"final":final_material}[options.stage](folder)
