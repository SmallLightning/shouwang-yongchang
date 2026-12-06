"""Bake sculpted, periodic curtain masonry onto two low-texture planes."""

import argparse
import json
from pathlib import Path
import sys

import bpy
import numpy as np


def mesh_object(name, vertices, faces, group):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    group.objects.link(obj)
    return obj


def collection(name):
    group=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)
    return group


def patch(name, data, span, vertical, group):
    cols,rows=(360,182) if name=="wall" else (225,220)
    x=np.linspace(-1/cols,1+1/cols,cols+3)
    y=np.linspace(-1/rows,1+1/rows,rows+3)
    u,v=np.meshgrid(x,y)
    width,height=data.shape[1],data.shape[0]
    sx=u*width-.5
    sy=(1-v)*height-.5
    ix,iy=np.floor(sx).astype(int),np.floor(sy).astype(int)
    fx,fy=sx-ix,sy-iy
    get_y=lambda values: np.clip(values,0,height-1) if name=="wall" else values%height
    relief=(data[get_y(iy),ix%width]*(1-fx)*(1-fy) +
            data[get_y(iy), (ix+1)%width]*fx*(1-fy) +
            data[get_y(iy+1),ix%width]*(1-fx)*fy +
            data[get_y(iy+1),(ix+1)%width]*fx*fy)
    vertices=np.stack((u*span,v*vertical,relief),axis=-1).reshape(-1,3).tolist()
    stride=len(x)
    faces=[(i,i+1,i+stride+1,i+stride) for row in range(len(y)-1)
           for col in range(stride-1) for i in [row*stride+col]]
    obj=mesh_object(name+" · high stone relief",vertices,faces,group)
    for face in obj.data.polygons:
        face.use_smooth=True
    return obj


def image_map(name,w,h):
    image=bpy.data.images.new(name,width=w,height=h,alpha=False)
    image.colorspace_settings.name="Non-Color"
    return image


def save(image, path):
    image.filepath_raw=str(path)
    image.file_format="PNG"
    image.save()


def bake(work, name, span, vertical, source_group, target_group):
    relief=np.load(work/f"{name}-relief.npy")
    h,w=relief.shape
    high=patch(name,relief,span,vertical,source_group)
    low=mesh_object(name+" · low bake plane",[(0,0,0),(span,0,0),(span,vertical,0),(0,vertical,0)],
                    [(0,1,2),(0,2,3)],target_group)
    uv=low.data.uv_layers.new(name="Texel-aligned period")
    for loop in low.data.loops:
        co=low.data.vertices[loop.vertex_index].co
        uv.data[loop.index].uv=(co.x/span,co.y/vertical)
    previous=tuple(bpy.context.selected_objects)
    for obj in previous:
        obj.select_set(False)
    high.select_set(True)
    low.select_set(True)
    bpy.context.view_layer.objects.active=low
    mat=bpy.data.materials.new(name+" · bake target")
    mat.use_nodes=True
    low.data.materials.append(mat)
    node=mat.node_tree.nodes.new("ShaderNodeTexImage")
    normal=image_map(name+" · tangent bake",w,h)
    node.image=normal
    mat.node_tree.nodes.active=node
    bpy.ops.object.bake(type="NORMAL",normal_space="TANGENT",use_selected_to_active=True,
                       cage_extrusion=.047,max_ray_distance=.09,margin=0)
    out=image_map(name+" · runtime tangent normals",w,h)
    pixels=np.empty(w*h*4,dtype=np.float32)
    normal.pixels.foreach_get(pixels)
    pixels[1::4]=1-pixels[1::4]
    out.pixels.foreach_set(pixels)
    save(out,work/f"{name}-normal.png")
    out.pack()
    white=bpy.data.materials.new(name+" · projection test")
    white.use_nodes=True
    emit=white.node_tree.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value=(1,1,1,1)
    white.node_tree.links.new(emit.outputs[0],white.node_tree.nodes.get("Material Output").inputs["Surface"])
    high.data.materials.append(white)
    hit=image_map(name+" · projection coverage",w,h)
    node.image=hit
    bpy.ops.object.bake(type="EMIT",use_selected_to_active=True,
                       cage_extrusion=.047,max_ray_distance=.09,margin=0)
    values=np.empty(w*h*4,dtype=np.float32)
    hit.pixels.foreach_get(values)
    coverage=float((values[0::4]>.95).mean())
    changed=float((np.abs(pixels.reshape(-1,4)[:,:2]-.5).max(1)>.019).mean())
    assert coverage>.9995 and changed>.08,(name,coverage,changed)
    save(hit,work/f"{name}-ray-hit.png")
    high.data.materials.clear()
    node.image=normal
    normal.pack()
    high.hide_set(True)
    high.hide_render=True
    low.hide_set(True)
    low.hide_render=True
    return dict(high_quads=len(high.data.polygons),bake_triangles=2,texture=[w,h],
                projected_fraction=coverage,nonflat_normals_fraction=changed)


def preview(work):
    scene=bpy.context.scene
    group=collection("Editable curtain module · surveyed profile")
    data=json.loads((work/"curtain-module-white.json").read_text(encoding="utf-8"))
    materials={}
    for name in ("wall","deck"):
        mat=bpy.data.materials.new("Dressed masonry · "+name)
        mat.use_nodes=True
        tree=mat.node_tree
        shader=tree.nodes.get("Principled BSDF")
        shader.inputs["Roughness"].default_value=.91
        color=tree.nodes.new("ShaderNodeTexImage")
        color.image=bpy.data.images.load(str(work/f"{name}-basecolor.png"),check_existing=True)
        color.image.pack()
        tree.links.new(color.outputs["Color"],shader.inputs["Base Color"])
        norm=tree.nodes.new("ShaderNodeTexImage")
        # Blender and the game use opposite V directions for their tangent normals.
        norm.image=bpy.data.images[name+" · tangent bake"]
        standard=tree.nodes.new("ShaderNodeNormalMap")
        tree.links.new(norm.outputs["Color"],standard.inputs["Color"])
        tree.links.new(standard.outputs["Normal"],shader.inputs["Normal"])
        materials[name]=mat
    for part in data["parts"]:
        vertices=[(x,-z,y) for x,y,z in part["vertices"]]
        obj=mesh_object(part["name"],vertices,part["faces"],group)
        uv=obj.data.uv_layers.new(name="Installed masonry period")
        for mat in materials.values():
            obj.data.materials.append(mat)
        for face in obj.data.polygons:
            deck=face.normal.z>.63
            face.material_index=1 if deck else 0
            along=abs(face.normal.x)>=abs(face.normal.y)
            for index in face.loop_indices:
                p=obj.data.vertices[obj.data.loops[index].vertex_index].co
                uv.data[index].uv=((p.y/2.70,p.x/2.64) if deck
                                  else ((p.y if along else p.x)/5.60,max(0,p.z/2.82)))
    scene["revision"]="Surveyed curtain wall. In-game vertices are preserved."


if __name__=="__main__":
    parse=argparse.ArgumentParser(description=__doc__)
    parse.add_argument("--work",type=Path,required=True)
    args=parse.parse_args(sys.argv[sys.argv.index("--")+1:])
    work=args.work
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU"
    scene.cycles.samples=1
    scene.render.threads_mode="FIXED"
    scene.render.threads=3
    scene.render.bake.margin_type="EXTEND"
    source=collection("High · dressed stone relief")
    target=collection("Low · periodic bake surfaces")
    rows={name:bake(work,name,span,vertical,source,target)
          for name,span,vertical in (("wall",5.60,2.82),("deck",2.70,2.64))}
    preview(work)
    (work/"bake-summary.json").write_text(json.dumps(rows,indent=2),encoding="utf-8")
    bpy.ops.wm.save_as_mainfile(filepath=str(work/"fort-curtain-wall.blend"),compress=True)
    print(json.dumps(rows),flush=True)
