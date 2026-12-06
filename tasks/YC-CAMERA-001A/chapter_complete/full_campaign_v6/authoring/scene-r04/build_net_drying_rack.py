"""Generate a white model, then sculpt, unwrap and bake the riverside net rack.

Python build_net_drying_rack.py --white OUTPUT writes the Blockbench cube plan.
Blender -b --factory-startup --python build_net_drying_rack.py -- OUTPUT
writes the editable high/low project, the texture atlas and the runtime GLB.
"""
import json
import math
from pathlib import Path
import struct
import sys
import zlib


def lerp(a, b, t):
    return a + (b - a) * t


def fixtures():
    for side in (-1, 1):
        x = .363 * side
        label = "left" if side < 0 else "right"
        yield f"{label} stone shoe", (x, 0, 0), (x, 0, .045), .094, .18, .009, "stone"
        yield f"{label} post", (x, 0, .035), (x, 0, .97), .062, .072, .004, "post"
        yield f"{label} knee brace", (x, 0, .735), (.242*side, 0, .875), .044, .050, .004, "brace"
        yield f"{label} tenon peg", (x, -.060, .901), (x, .052, .901), .037, .036, .003, "end"
    yield "pegged crossbeam", (-.41, 0, .901), (.41, 0, .901), .092, .074, .005, "rail"
    for number, i in enumerate((2, 6, 10)):
        x, y, z = net_point(i, 9)
        yield f"clay sinker {number+1}", (x, y, z-.042), (x, y, z-.012), .025, .024, .005, "clay"


def net_point(i, j):
    u, v = i/12, j/9
    x = lerp(-.326, .326, u) * (1-.065*v)
    x += .005*math.sin(i*1.7+j*.85)*math.sin(math.pi*u)
    z = lerp(.856-.019*abs(math.sin(i*math.pi/3)),
             .503-.133*math.sin(math.pi*u)**1.4+.013*math.sin(i*1.38), v)
    z -= .024*math.sin(math.pi*u)*math.sin(math.pi*v)
    y = -.038-.027*math.sin(math.pi*u)*math.sin(math.pi*v)
    y += .006*math.sin(i*.8+j*.62)*math.sin(math.pi*v)
    return x, y, z


def threads():
    for i in range(13):
        yield f"warp {i:02}", [net_point(i,j) for j in range(10)], .0031 if i in (0,12) else .0020, False
    for j in range(10):
        yield f"weft {j:02}", [net_point(i,j) for i in range(13)], .0033 if j in (0,9) else .00195, False
    for i in (0,3,6,9,12):
        x,y,z=net_point(i,0)
        for turn in (-1,1):
            x1=x+turn*.006
            yield f"lash {i:02} {turn:+}", [(x1,y,z), (x1,-.044,.871), (x1,-.045,.936),
                       (x1,-.024,.949), (x1,.031,.948), (x1,.045,.931),
                       (x1,.042,.873), (x1,.022,.858), (x1,y,z)], .0037, False
    for i in (2,6,10):
        x,y,z=net_point(i,9)
        yield f"sinker tether {i:02}", [(x,y,z+.008),(x,y,z-.020)], .00335, False
    # Raised, over-and-under knots sit at the true strand crossings.
    for i in range(1,12):
        for j in range(1,10):
            if (i+2*j)%3: continue
            x,y,z=net_point(i,j)
            yield f"knot {i:02}-{j:02}", [(x+.0039*math.cos(t),y+.0027*math.sin(t),
                                           z+.0024*math.cos(t+.6))
                                          for t in (k*math.tau/5 for k in range(5))], .0017, True


def write_white(out):
    out.mkdir(parents=True, exist_ok=True)
    shapes, groups = [], {"Frame and feet": [], "Net and ties": []}

    def box(name, a, b, w, d, group):
        # Use the front projection for loose net strands in the Blockbench white model.
        ax, ay, az = a
        bx, by, bz = b
        cx, cy, cz = (ax+bx)*8, (az+bz)*8, -(ay+by)*8
        length = max(.001,math.hypot(bx-ax,bz-az))*16
        angle = -math.degrees(math.atan2(bx-ax,bz-az))
        if abs(bx-ax)+abs(bz-az)<.00001:
            length, d = w*16, math.dist(a,b)
        else:
            d+=abs(by-ay)
        width, depth = w*16,d*16
        shapes.append({"name":name, "from":[cx-width/2,cy-length/2,cz-depth/2],
                       "to":[cx+width/2,cy+length/2,cz+depth/2],
                       "origin":[cx,cy,cz], "rotation":[0,0,angle],
                       "faces":{face:{"uv":[0,0,16,16], "texture":0}
                                for face in ("north","south","west","east","up","down")}})
        groups[group].append(name)

    for name,a,b,w,d,_,_ in fixtures():
        box(name,a,b,w,d,"Frame and feet")
    for name, points, radius, closed in threads():
        if closed or name.startswith("lash") and "+" in name: continue
        for i,(a,b) in enumerate(zip(points,points[1:])):
            box(f"{name} {i:02}",a,b,radius*2,radius*2,"Net and ties")
    plan={"name":"Fishing net rack - White", "model_identifier":"yongchang:net_drying_rack",
          "target_size":{"blockbench_units":[13.12,15.52,2.88]},
          "texture_width":16, "texture_height":16,
          "textures":[{"name":"White clay","path":"white.png","width":16,"height":16}],
          "cubes":shapes,"groups":[{"name":name,"children":ids} for name,ids in groups.items()]}
    (out/"white-plan.json").write_text(json.dumps(plan,indent=2)+"\n",encoding="utf-8")
    def chunk(kind, data):
        return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data))
    (out/"white.png").write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",16,16,8,2,0,0,0))+
                                  chunk(b"IDAT",zlib.compress((b"\x00"+bytes([216,216,216])*16)*16))+chunk(b"IEND",b""))


def build(out):
    import bmesh
    import bpy
    from mathutils import Vector, noise

    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene

    def basis(axis):
        ref=Vector((0,1,0)) if abs(axis.y)<.89 else Vector((1,0,0))
        u=ref.cross(axis).normalized()
        return u, axis.cross(u).normalized()

    def tube(points, radius, high, closed):
        points=[Vector(p) for p in points]
        if not closed and (points[0]-points[-1]).length < 1e-8:
            points.pop()
            closed=True
        if high:
            pairs=list(zip(points,points[1:]+points[:1])) if closed else list(zip(points,points[1:]))
            points=[a.lerp(b,j/3) for a,b in pairs for j in range(3)]+([] if closed else [points[-1]])
        sides=12 if high else 5
        verts=[]
        for i,p in enumerate(points):
            before=points[i-1] if i or closed else p
            after=points[(i+1)%len(points)] if i+1<len(points) or closed else p
            axis=(after-before).normalized()
            u,v=basis(axis)
            for j in range(sides):
                theta=j*math.tau/sides
                r=radius*(1+.11*math.sin(theta*3+i*.73)) if high else radius
                verts.append(p+r*(u*math.cos(theta)+v*math.sin(theta)))
        return verts, ring_faces(len(points),sides,closed), sides, closed

    def ring_faces(rings,sides,closed):
        sides_faces=[]
        for i in range(rings if closed else rings-1):
            a,b=i*sides,((i+1)%rings)*sides
            for j in range(sides):
                k=(j+1)%sides
                sides_faces.append((a+j,a+k,b+k,b+j))
        return sides_faces if closed else [tuple(reversed(range(sides))),*sides_faces,tuple(range((rings-1)*sides,rings*sides))]

    def chamfered(a,b,width,depth,bevel,tag,high):
        a,b=Vector(a),Vector(b)
        axis=(b-a).normalized()
        u,v=basis(axis)
        if tag=="end": width,depth=depth,width
        w,d=width/2,depth/2
        contour=[(w-bevel,d),(-w+bevel,d),(-w,d-bevel),(-w,-d+bevel),
                 (-w+bevel,-d),(w-bevel,-d),(w,-d+bevel),(w,d-bevel)]
        if high:
            outline=[]
            for p,q in zip(contour,contour[1:]+contour[:1]):
                n=max(1,math.ceil(math.dist(p,q)/.006))
                outline.extend((lerp(p[0],q[0],j/n),lerp(p[1],q[1],j/n)) for j in range(n))
        else:
            outline=contour
        length=(b-a).length
        end=min(.21,bevel/length)
        rings=[0,end,1-end,1]
        if high:
            divisions=max(4,math.ceil(length/.009))
            rings=sorted({0,end,1-end,1,*(i/divisions for i in range(1,divisions) if end<i/divisions<1-end)})
        vertices=[]
        for t in rings:
            center=a.lerp(b,t)
            shrink=bevel*.52 if t in (0,1) else 0
            for x,y in outline:
                px,py=x*(1-shrink/w),y*(1-shrink/d)
                vertex=center+u*px+v*py
                if high and t not in (0,1):
                    local=Vector((x*210,y*210,t*9))
                    amp=.00125 if tag=="stone" else .00085
                    bump=noise.fractal(local,1.2,2.15,3)*amp
                    vertex+=(u*x+v*y).normalized()*bump
                vertices.append(vertex)
        return vertices, ring_faces(len(rings),len(outline),False), len(outline), False

    def material(name, colors, scale, kind):
        mat=bpy.data.materials.new(name)
        mat.use_nodes=True
        nodes,links=mat.node_tree.nodes,mat.node_tree.links
        nodes.clear()
        tex=nodes.new("ShaderNodeTexCoord")
        vector=nodes.new("ShaderNodeVectorMath")
        vector.operation="MULTIPLY"
        vector.inputs[1].default_value=scale
        links.new(tex.outputs["Object"],vector.inputs[0])
        grain=nodes.new("ShaderNodeTexNoise")
        grain.inputs["Scale"].default_value=1
        grain.inputs["Detail"].default_value=2.6
        grain.inputs["Roughness"].default_value=.72
        links.new(vector.outputs["Vector"],grain.inputs["Vector"])
        ramp=nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position=.18
        ramp.color_ramp.elements[0].color=(*colors[0],1)
        ramp.color_ramp.elements[1].position=.81
        ramp.color_ramp.elements[1].color=(*colors[2],1)
        ramp.color_ramp.elements.new(.51).color=(*colors[1],1)
        links.new(grain.outputs["Fac"],ramp.inputs["Fac"])
        color=ramp.outputs["Color"]
        if kind in ("stone","post"):
            split=nodes.new("ShaderNodeSeparateXYZ")
            links.new(tex.outputs["Object"],split.inputs[0])
            line=nodes.new("ShaderNodeMapRange")
            line.inputs["From Min"].default_value=.02
            line.inputs["From Max"].default_value=.21 if kind=="post" else .052
            line.inputs["To Min"].default_value=.52
            line.inputs["To Max"].default_value=0
            links.new(split.outputs["Z"],line.inputs["Value"])
            tint=nodes.new("ShaderNodeMixRGB")
            tint.blend_type="MIX"
            tint.inputs[2].default_value=(.125,.123,.069,1) if kind=="post" else (.064,.071,.054,1)
            links.new(line.outputs[0],tint.inputs[0])
            links.new(color,tint.inputs[1])
            color=tint.outputs[0]
        emit=nodes.new("ShaderNodeEmission")
        links.new(color,emit.inputs[0])
        links.new(emit.outputs[0],nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
        return mat

    oak=((.085,.041,.021),(.236,.135,.070),(.375,.244,.136))
    mats={
        "post":material("Upright | damp oak",oak,(116,116,13),"post"),
        "rail":material("Rail | worn oak",oak,(12,135,135),"rail"),
        "brace":material("Knees | sawn oak",oak,(52,125,48),"brace"),
        "end":material("Pegs | end grain",((.085,.041,.022),(.213,.126,.062),(.40,.255,.134)),(180,45,180),"end"),
        "stone":material("Feet | river stone",((.063,.060,.051),(.142,.134,.109),(.245,.226,.182)),(65,65,65),"stone"),
        "clay":material("Sinkers | fired clay",((.084,.045,.028),(.215,.112,.067),(.37,.220,.149)),(160,160,160),"clay"),
        "rope":material("Net and lashings | flax",((.157,.097,.045),(.330,.239,.139),(.517,.389,.235)),(205,270,220),"rope"),
    }

    def model(high):
        verts,faces,tags,parts=[],[],[],[]
        for name,a,b,w,d,bevel,tag in fixtures():
            part_verts,part_faces,sides,loop=chamfered(a,b,w,d,bevel,tag,high)
            parts.append((name,part_verts,part_faces,tag,sides,loop))
        for name,path,radius,closed in threads():
            part_verts,part_faces,sides,loop=tube(path,radius,high,closed)
            parts.append((name,part_verts,part_faces,"rope",sides,loop))
        for name,points,surfaces,tag,_,_ in parts:
            start=len(verts)
            verts.extend(points)
            faces.extend(tuple(start+i for i in face) for face in surfaces)
            tags.extend([tag]*len(surfaces))
        mesh=bpy.data.meshes.new("Sculpt mesh" if high else "Runtime topology")
        mesh.from_pydata(verts,[],faces)
        mesh.update()
        ob=bpy.data.objects.new("HIGH | carved oak, fiber and stone" if high else "LOW | drying rack",mesh)
        scene.collection.objects.link(ob)
        for tag in mats: mesh.materials.append(mats[tag])
        slots={tag:i for i,tag in enumerate(mats)}
        for face,tag in zip(mesh.polygons,tags):
            face.material_index=slots[tag]
            face.use_smooth=tag=="rope"
        # Store component vertex groups so every timber and thread is editable.
        start=0
        for name,part_verts,_,_,_,_ in parts:
            group=ob.vertex_groups.new(name=name)
            group.add(list(range(start,start+len(part_verts))),1,"REPLACE")
            start+=len(part_verts)
        if not high:
            uv=mesh.uv_layers.new(name="Rack atlas")
            first=offset=0
            for _,points,surfaces,_,sides,closed in parts:
                rings=[points[i:i+sides] for i in range(0,len(points),sides)]
                centers=[sum(ring,Vector((0,0,0)))/sides for ring in rings]
                circum=[0]
                length=[0]
                mid=rings[len(rings)//2]
                for k in range(sides):
                    circum.append(circum[-1]+(mid[(k+1)%sides]-mid[k]).length)
                ends=centers[1:]+([centers[0]] if closed else [])
                for a,b in zip(centers,ends): length.append(length[-1]+(b-a).length)
                body_first=first if closed else first+1
                for i in range(len(length)-1):
                    for j in range(sides):
                        poly=mesh.polygons[body_first+i*sides+j]
                        rectangle=((circum[j],length[i]),(circum[j+1],length[i]),
                                   (circum[j+1],length[i+1]),(circum[j],length[i+1]))
                        for index,coord in zip(poly.loop_indices,rectangle): uv.data[index].uv=coord
                if not closed:
                    for index,ringIndex,sign in ((first,0,-1),(first+len(surfaces)-1,-1,1)):
                        center=centers[ringIndex]
                        other=centers[1 if ringIndex==0 else -2]
                        u,v=basis((center-other).normalized())
                        poly=mesh.polygons[index]
                        for lp in poly.loop_indices:
                            local=points[mesh.loops[lp].vertex_index-offset]-center
                            uv.data[lp].uv=(local.dot(u)+circum[-1]+.04,local.dot(v)*sign+.045)
                offset+=len(points)
                first+=len(surfaces)
        return ob

    def select(active,*others):
        bpy.ops.object.select_all(action="DESELECT")
        for ob in (active,*others): ob.select_set(True)
        bpy.context.view_layer.objects.active=active

    high,low=model(True),model(False)
    select(low)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True,rotate_method="CARDINAL",margin_method="FRACTION",
                            margin=.006,shape_method="AABB",udim_source="ACTIVE_UDIM")
    bpy.ops.mesh.quads_convert_to_tris(quad_method="BEAUTY",ngon_method="BEAUTY")
    bpy.ops.object.mode_set(mode="OBJECT")
    topology=bmesh.new()
    topology.from_mesh(low.data)
    nonmanifold=sum(not edge.is_manifold for edge in topology.edges)
    topology.free()
    assert nonmanifold==0,nonmanifold

    scene.render.engine="CYCLES"
    scene.cycles.device="CPU"
    scene.cycles.samples=2
    scene.render.threads_mode="FIXED"
    scene.render.threads=6
    scene.render.bake.margin=2
    scene.render.bake.margin_type="EXTEND"
    scene.view_settings.view_transform="Standard"
    resolution=512
    image_base=bpy.data.images.new("Net Rack | painted color",resolution,resolution,alpha=False)
    image_norm=bpy.data.images.new("Net Rack | sculpt projection",resolution,resolution,alpha=False)
    image_norm.colorspace_settings.name="Non-Color"
    image_surface=bpy.data.images.new("Net Rack | material properties",resolution,resolution,alpha=False)
    image_surface.colorspace_settings.name="Non-Color"
    image_hit=bpy.data.images.new("Net Rack | projection coverage",resolution,resolution,alpha=False)
    image_hit.colorspace_settings.name="Non-Color"

    def targets(image, materials):
        for mat in materials:
            n=mat.node_tree.nodes.new("ShaderNodeTexImage")
            n.image=image
            mat.node_tree.nodes.active=n

    targets(image_base,mats.values())
    high.hide_set(True)
    select(low)
    bpy.ops.object.bake(type="EMIT",use_selected_to_active=False)
    # Preserve different gloss across oak, dark stone, flax and unglazed clay in one draw.
    roughness={"post":(.74,.91),"rail":(.66,.87),"brace":(.72,.90),"end":(.67,.85),
               "stone":(.69,.92),"clay":(.82,.96),"rope":(.91,.99)}
    emit_inputs={}
    for tag,mat in mats.items():
        nodes,links=mat.node_tree.nodes,mat.node_tree.links
        emit=nodes.get("Emission").inputs[0]
        emit_inputs[tag]=emit.links[0].from_socket
        ramp=nodes.new("ShaderNodeMapRange")
        ramp.inputs["To Min"].default_value=roughness[tag][0]
        ramp.inputs["To Max"].default_value=roughness[tag][1]
        links.new(nodes.get("Noise Texture").outputs["Fac"],ramp.inputs[0])
        packed=nodes.new("ShaderNodeCombineColor")
        packed.inputs["Red"].default_value=1
        packed.inputs["Blue"].default_value=0
        links.new(ramp.outputs[0],packed.inputs["Green"])
        links.new(packed.outputs[0],emit)
    targets(image_surface,mats.values())
    bpy.ops.object.bake(type="EMIT",use_selected_to_active=False)
    for tag,mat in mats.items():
        mat.node_tree.links.new(emit_inputs[tag],mat.node_tree.nodes.get("Emission").inputs[0])
    final=bpy.data.materials.new("Fishing rack | oak, flax, stone and clay")
    final.use_nodes=True
    low.data.materials.clear()
    low.data.materials.append(final)
    for p in low.data.polygons: p.material_index=0
    targets(image_norm,[final])
    high.hide_set(False)
    select(low,high)
    bpy.ops.object.bake(type="NORMAL",normal_space="TANGENT",use_selected_to_active=True,
                        cage_extrusion=.00110,max_ray_distance=.00310)
    color_probe=bpy.data.materials.new("Sculpt coverage tracer")
    color_probe.use_nodes=True
    node=color_probe.node_tree.nodes.new("ShaderNodeEmission")
    node.inputs[0].default_value=(1,1,1,1)
    color_probe.node_tree.links.new(node.outputs[0],color_probe.node_tree.nodes.get("Material Output").inputs[0])
    original_slots=list(high.data.materials)
    for i in range(len(original_slots)): high.data.materials[i]=color_probe
    targets(image_hit,[final])
    bpy.ops.object.bake(type="EMIT",use_selected_to_active=True,cage_extrusion=.00110,max_ray_distance=.00310,margin=0)
    for i,mat in enumerate(original_slots): high.data.materials[i]=mat

    for img,name in ((image_base,"albedo"),(image_norm,"normal"),(image_hit,"coverage"),(image_surface,"roughness-metallic")):
        img.filepath_raw=str(out/f"{name}.png")
        img.file_format="PNG"
        img.save()
        img.pack()

    nodes, links=final.node_tree.nodes,final.node_tree.links
    for node in list(nodes):
        if node.type=="TEX_IMAGE": nodes.remove(node)
    shader=nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value=.88
    shader.inputs["Metallic"].default_value=0
    base=nodes.new("ShaderNodeTexImage")
    base.image=image_base
    links.new(base.outputs[0],shader.inputs["Base Color"])
    normal=nodes.new("ShaderNodeTexImage")
    normal.image=image_norm
    mapper=nodes.new("ShaderNodeNormalMap")
    mapper.inputs["Strength"].default_value=.68
    links.new(normal.outputs[0],mapper.inputs["Color"])
    links.new(mapper.outputs[0],shader.inputs["Normal"])
    surface=nodes.new("ShaderNodeTexImage")
    surface.image=image_surface
    split=nodes.new("ShaderNodeSeparateColor")
    links.new(surface.outputs[0],split.inputs[0])
    links.new(split.outputs["Green"],shader.inputs["Roughness"])
    links.new(split.outputs["Blue"],shader.inputs["Metallic"])
    high.hide_render=True
    high.hide_set(True)
    select(low)

    mesh=low.data
    uv=mesh.uv_layers.active
    verts=[list(v.co) for v in mesh.vertices]
    metrics={"size_h":[max(p[i] for p in verts)-min(p[i] for p in verts) for i in (0,2,1)],
             "minimum_h":min(p[2] for p in verts),
             "high_faces":len(high.data.polygons),"low_triangles":len(mesh.polygons),
             "nonmanifold_edges":nonmanifold,"uv_atlas_size":resolution,
             "uv_triangles":[[list(uv.data[i].uv) for i in f.loop_indices] for f in mesh.polygons]}
    (out/"mesh-check.json").write_text(json.dumps(metrics),encoding="utf-8")
    bpy.ops.export_scene.gltf(filepath=str(out/"net-drying-rack.glb"),export_format="GLB",
                             use_selection=True,export_normals=True,export_tangents=True,
                             export_materials="EXPORT",export_texcoords=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"net-drying-rack.blend"),compress=True)


if __name__=="__main__":
    if "--white" in sys.argv:
        write_white(Path(sys.argv[sys.argv.index("--white")+1]))
    else:
        build(Path(sys.argv[sys.argv.index("--")+1]).resolve())
