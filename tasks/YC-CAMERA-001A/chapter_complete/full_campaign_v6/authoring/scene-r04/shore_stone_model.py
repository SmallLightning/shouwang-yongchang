"""Author and bake four closed riverbank stones in Blender.

Run blender -b --factory-startup --python shore_stone_model.py -- OUTPUT
"""
import json
import math
from pathlib import Path
import random
import sys
import uuid

import bmesh
import bpy
from mathutils import Vector, noise


OUT = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
ATLAS = 512
SIDES = 6


def control(seed):
    rng = random.Random(seed)
    outline = ((.48, -.24), (.50, .13), (.19, .31),
               (-.43, .27), (-.52, -.07), (-.25, -.31))
    ring = [(x+rng.uniform(-.063, .043), y+rng.uniform(-.046, .046)) for x, y in outline]
    points = []
    for level, scale in enumerate((.85, 1, .73)):
        height = (0, .53, 1)[level]
        for i, (x, y) in enumerate(ring):
            chip = .14 if level == 2 and i == seed % SIDES else 0
            points.append((scale*x+.035*level*y, scale*y+.025*level*x,
                           height-chip+(rng.uniform(-.16, .10) if level else 0)))
    faces = [tuple(reversed(range(SIDES)))]
    for level in range(2):
        for i in range(SIDES):
            a, b = level*SIDES+i, level*SIDES+(i+1)%SIDES
            faces.append((a,b,b+SIDES,a+SIDES))
    faces.append(tuple(range(2*SIDES,3*SIDES)))
    return points, faces


def white_model(rows):
    elements = []
    for slot, (points, faces) in enumerate(rows):
        key = str(uuid.uuid5(uuid.NAMESPACE_URL, f"yongchang/scene/bank-toe/stone-{slot+1}"))
        vertices = {f"v{i:02}": [round((x+slot*1.4)*9.6,5),round(z*3.25,5),round(-y*5.8,5)]
                    for i,(x,y,z) in enumerate(points)}
        surface = {}
        for i, face in enumerate(faces):
            names = [f"v{j:02}" for j in face]
            for j in range(1,len(names)-1) if len(names)>4 else [0]:
                polygon = names if j==0 else [names[0],names[j],names[j+1]]
                surface[f"f{i:02}{j}"]={"vertices":polygon,"uv":{n:[0,0] for n in polygon}}
        elements.append({"type":"mesh","name":f"Shore stone {slot+1:02}","uuid":key,
                         "origin":[slot*13.44,0,0],"vertices":vertices,"faces":surface})
        # Mesh coordinates in an editable Generic model are relative to its origin.
        for vertex in vertices.values():
            vertex[0]=round(vertex[0]-slot*13.44,5)
    project={"meta":{"format_version":"4.10","model_format":"free","box_uv":False},
             "name":"Yongchang - riverbank stones - white","resolution":{"width":16,"height":16},
             "elements":elements,"outliner":[element["uuid"] for element in elements],"textures":[]}
    (OUT/"shore-stones-white.bbmodel").write_text(json.dumps(project,indent=2)+"\n",encoding="utf8")


def mesh_object(name, points, faces, slot):
    mesh=bpy.data.meshes.new(name)
    # Local height ratio for deposition and detail authoring.
    mesh.from_pydata([(x,y,z*.32) for x,y,z in points],[],faces)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    obj.location.x=slot*1.4
    return obj


def install_uv(obj, slot):
    layer=obj.data.uv_layers.new(name="StoneAtlas")
    base_x,base_y=(slot%2)*256,(slot//2)*256
    for poly in obj.data.polygons:
        i=poly.index
        for j,loop in enumerate(poly.loop_indices):
            x,y,z=obj.data.vertices[obj.data.loops[loop].vertex_index].co
            if i==0:
                u,v=70-x*104,193+y*70
            elif i==13:
                u,v=137+x*173,51+y*117
            else:
                side=(i-1)%SIDES
                level=(i-1)//SIDES
                u=17+(side+(j in (1,2)))*37
                v=(102,127,157)[level+(j in (2,3))]
            layer.data[loop].uv=((base_x+u)/ATLAS,(base_y+v)/ATLAS)


def triangulate(obj):
    tri=bmesh.new()
    tri.from_mesh(obj.data)
    bmesh.ops.triangulate(tri,faces=list(tri.faces),quad_method="BEAUTY",ngon_method="BEAUTY")
    tri.to_mesh(obj.data)
    tri.free()
    obj.data.update()


def carve(obj, slot):
    high=bmesh.new()
    high.from_mesh(obj.data)
    bmesh.ops.subdivide_edges(high,edges=list(high.edges),cuts=16,use_grid_fill=True)
    high.normal_update()
    for v in high.verts:
        x,y,z=v.co
        # Small chips and uneven bedding sit within the low model's outline.
        broad=noise.noise_vector(Vector((x*11+slot*4,y*17,z*12))).x
        grain=noise.noise_vector(Vector((x*54,y*51+slot*17,z*78))).y
        bed=.002*math.sin(44*z+4*x+3*y)
        v.co+=v.normal*(.0032*broad+.0020*grain+bed)
    high.to_mesh(obj.data)
    high.free()
    obj.data.update()


def mat_high():
    mat=bpy.data.materials.new("Silt stained sandstone")
    mat.use_nodes=True
    n,l=mat.node_tree.nodes,mat.node_tree.links
    bsdf=n.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value=.86
    coord=n.new("ShaderNodeTexCoord")
    split=n.new("ShaderNodeSeparateXYZ")
    l.new(coord.outputs["Generated"],split.inputs[0])
    damp=n.new("ShaderNodeValToRGB")
    damp.color_ramp.elements[0].position=.07
    damp.color_ramp.elements[0].color=(.134,.132,.101,1)
    damp.color_ramp.elements[1].position=.72
    damp.color_ramp.elements[1].color=(.277,.243,.171,1)
    l.new(split.outputs["Z"],damp.inputs[0])
    coarse=n.new("ShaderNodeTexNoise")
    coarse.inputs["Scale"].default_value=8
    coarse.inputs["Detail"].default_value=3
    l.new(coord.outputs["Generated"],coarse.inputs["Vector"])
    mineral=n.new("ShaderNodeValToRGB")
    mineral.color_ramp.elements[0].color=(.78,.79,.67,1)
    mineral.color_ramp.elements[1].color=(1.23,1.14,.98,1)
    l.new(coarse.outputs["Fac"],mineral.inputs[0])
    grain=n.new("ShaderNodeMixRGB")
    grain.blend_type="MULTIPLY"
    grain.inputs[0].default_value=.54
    l.new(damp.outputs["Color"],grain.inputs[1])
    l.new(mineral.outputs["Color"],grain.inputs[2])
    l.new(grain.outputs[0],bsdf.inputs["Base Color"])
    return mat


def active_selection(high, low):
    bpy.ops.object.select_all(action="DESELECT")
    high.select_set(True)
    low.select_set(True)
    bpy.context.view_layer.objects.active=low


bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine="CYCLES"
scene.cycles.samples=4
scene.cycles.device="CPU"
scene.render.threads_mode="FIXED"
scene.render.threads=6
rows=[control(seed) for seed in (11,19,37,53)]
white_model(rows)
surface=mat_high()
target=bpy.data.materials.new("Bank stones | dry crown and wetted foot")
target.use_nodes=True
nodes=target.node_tree.nodes
links=target.node_tree.links
albedo=bpy.data.images.new("Shore stone albedo",ATLAS,ATLAS,alpha=False)
normal=bpy.data.images.new("Shore stone baked tangent normals",ATLAS,ATLAS,alpha=False)
normal.colorspace_settings.name="Non-Color"
normal.generated_color=(.5,.5,1,1)
color_node=nodes.new("ShaderNodeTexImage")
color_node.image=albedo
normal_node=nodes.new("ShaderNodeTexImage")
normal_node.image=normal
bsdf=nodes.get("Principled BSDF")
bsdf.inputs["Roughness"].default_value=.86
bsdf.inputs["Metallic"].default_value=0
lows,highs=[],[]
for slot,(points,faces) in enumerate(rows):
    low=mesh_object(f"Low_{slot+1:02}",points,faces,slot)
    install_uv(low,slot)
    triangulate(low)
    high=mesh_object(f"High_{slot+1:02}",points,faces,slot)
    # Triangulate the two caps before subdivision so the relief also exists on the crown.
    triangulate(high)
    carve(high,slot)
    high.data.materials.append(surface)
    low.data.materials.append(target)
    highs.append(high)
    lows.append(low)
    active_selection(high,low)
    for kind,node in (("DIFFUSE",color_node),("NORMAL",normal_node)):
        nodes.active=node
        opts={"type":kind,"use_selected_to_active":True,"cage_extrusion":.014,
              "max_ray_distance":.035,"normal_space":"TANGENT","margin":6,"use_clear":slot==0}
        if kind=="DIFFUSE":
            opts["pass_filter"]={"COLOR"}
        assert bpy.ops.object.bake(**opts)=={"FINISHED"}

for image,filename in ((albedo,"stone-basecolor.png"),(normal,"stone-normal.png")):
    image.filepath_raw=str(OUT/filename)
    image.file_format="PNG"
    image.save()
    image.pack()

links.new(color_node.outputs["Color"],bsdf.inputs["Base Color"])
mapping=nodes.new("ShaderNodeNormalMap")
links.new(normal_node.outputs["Color"],mapping.inputs["Color"])
links.new(mapping.outputs["Normal"],bsdf.inputs["Normal"])
mapping.inputs["Strength"].default_value=.78

bpy.ops.object.select_all(action="DESELECT")
for high in highs:
    high.hide_set(True)
    high.hide_render=True
for low in lows:
    low.select_set(True)
bpy.context.view_layer.objects.active=lows[0]
bpy.ops.export_scene.gltf(filepath=str(OUT/"shore-stone-variants.glb"),export_format="GLB",
                         use_selection=True,export_tangents=True,export_yup=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"shore-stones-high-low.blend"))
stats={"low_faces":[len(o.data.polygons) for o in lows],"high_faces":[len(o.data.polygons) for o in highs],
       "atlas_px":ATLAS,"bake":"Cycles selected-to-active tangent space, 6 px gutter"}
(OUT/"model-statistics.json").write_text(json.dumps(stats,indent=2)+"\n",encoding="utf8")
