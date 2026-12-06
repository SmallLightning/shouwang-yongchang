"""Blender background entry point for the seven independent r02 assets."""

import argparse
import json
from pathlib import Path
import sys

import bpy


def mesh_object(data,collection):
    vertices,faces,groups = [],[],[]
    for part in data["parts"]:
        start=len(vertices)
        groups.append((part["name"],list(range(start,start+len(part["vertices"])))))
        vertices.extend((x,-z,y) for x,y,z in part["vertices"])
        faces.extend([i+start for i in face] for face in part["faces"])
    mesh=bpy.data.meshes.new(data["id"]+" Mesh")
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    obj=bpy.data.objects.new(data["id"],mesh)
    collection.objects.link(obj)
    for name,indices in groups:
        obj.vertex_groups.new(name=name).add(indices,1,"REPLACE")
    layer=mesh.uv_layers.new(name="Packed UV")
    pairs = (uv for part in data["parts"] for uv in part["uvs"])
    for poly,uvs in zip(mesh.polygons,pairs):
        for loop,(u,v) in zip(poly.loop_indices,uvs):
            layer.data[loop].uv=(u,1-v)
    return obj


def collection(name):
    value = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(value)
    return value


def image_node(nodes,image,name,position):
    node=nodes.new("ShaderNodeTexImage")
    node.label=name
    node.location=position
    node.image=image
    node.interpolation="Closest"
    return node


def material(folder,bake):
    mat=bpy.data.materials.new("Painted and baked")
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    links=mat.node_tree.links
    surface=nodes.get("Principled BSDF")
    base=bpy.data.images.load(str(folder/"basecolor.png"),check_existing=True)
    orm=bpy.data.images.load(str(folder/"orm.png"),check_existing=True)
    orm.colorspace_settings.name="Non-Color"
    for source in (base,orm):
        source.pack()
    color=image_node(nodes,base,"Base Color",(-660,250))
    resistance=image_node(nodes,orm,"Occlusion / Roughness / Metallic",(-660,0))
    extract=nodes.new("ShaderNodeSeparateColor")
    extract.location=(-395,0)
    links.new(color.outputs["Color"],surface.inputs["Base Color"])
    links.new(resistance.outputs["Color"],extract.inputs[0])
    links.new(extract.outputs["Green"],surface.inputs["Roughness"])
    links.new(extract.outputs["Blue"],surface.inputs["Metallic"])
    normal=image_node(nodes,bake,"Selected to active",(-660,-260))
    nodes.active=normal
    return mat,normal


def bake_asset(folder,out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    data=json.loads((folder/"mesh.json").read_text(encoding="utf-8"))
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU"
    scene.cycles.samples=2
    low_group=collection("Low | named parts and locked UV")
    high_group=collection("High | chamfered woodwork and roof edges")
    low=mesh_object(data,low_group)
    low.name=data["id"]+" Low"
    high=low.copy()
    high.data=low.data.copy()
    high_group.objects.link(high)
    high.name=data["id"]+" High"
    bevel=high.modifiers.new("Worked edges","BEVEL")
    bevel.width=.012 if data["id"]=="C-SHED" else .007
    bevel.segments=5
    bevel.affect="EDGES"
    bevel.limit_method="ANGLE"
    bevel.angle_limit=.26
    bake=bpy.data.images.new("Baked tangent normals",width=512,height=512,alpha=False)
    bake.colorspace_settings.name="Non-Color"
    low_material,target=material(folder,bake)
    low.data.materials.append(low_material)
    # Pull neighboring parts apart during the bake so that a shelf cannot
    # project onto its legs, or a roof tile onto the next row.
    original_positions=[]
    for obj in (low,high):
        original_positions.append([vertex.co.copy() for vertex in obj.data.vertices])
        for vertex in obj.data.vertices:
            part=vertex.groups[0].group
            vertex.co.x += 7*(part%8)
            vertex.co.y += 7*(part//8)
        obj.data.update()
    high.select_set(True)
    low.select_set(True)
    view=bpy.context.view_layer
    view.objects.active=low
    view.update()
    evaluated=high.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=evaluated.to_mesh()
    high_faces=len(mesh.polygons)
    evaluated.to_mesh_clear()
    low_faces=len(low.data.polygons)
    if high_faces<=low_faces:
        raise RuntimeError(f"{data['id']} high mesh did not refine the low silhouette")
    low.data.calc_loop_triangles()
    bpy.ops.object.bake(type="NORMAL",normal_space="TANGENT",use_selected_to_active=True,
                        cage_extrusion=.012,max_ray_distance=.042,margin=3)
    for obj,positions in zip((low,high),original_positions):
        for vertex,position in zip(obj.data.vertices,positions):
            vertex.co=position
        obj.data.update()
    bake.filepath_raw=str(folder/"baked-normal.png")
    bake.file_format="PNG"
    bake.save()
    bake.pack()
    nodes=low_material.node_tree.nodes
    nm=nodes.new("ShaderNodeNormalMap")
    nm.location=(-370,-250)
    links=low_material.node_tree.links
    links.new(target.outputs["Color"],nm.inputs["Color"])
    links.new(nm.outputs["Normal"],nodes.get("Principled BSDF").inputs["Normal"])
    high.select_set(False)
    high.hide_set(True)
    high.hide_render=True
    scene["asset_id"]=data["id"]
    scene["low_faces"]=low_faces
    scene["high_faces"]=high_faces
    scene["low_triangles"]=len(low.data.loop_triangles)
    scene["UV_pixels_per_H"]=data["uvPixelsPerH"]
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(data["id"]+".blend")),compress=True)
    print(f"MAP_FINISH {data['id']} {low_faces} low faces, {high_faces} high faces",flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    args.output.mkdir(parents=True,exist_ok=True)
    for source in sorted(args.work.glob("*/mesh.json")):
        bake_asset(source.parent,args.output)


if __name__=="__main__":
    main()
