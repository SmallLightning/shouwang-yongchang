"""Create river lotus meshes and selected-to-active maps in Blender.

blender -b --factory-startup --python lotus_model.py -- OUTPUT
"""
import json
import math
from pathlib import Path
import sys
import uuid

import bmesh
import bpy
import numpy as np


SIZE=512
OUT=Path(sys.argv[sys.argv.index("--")+1]).resolve()
OUT.mkdir(parents=True,exist_ok=True)
TAU=math.tau
LEAF=(.154,.242,.109)
VEIN=(.299,.354,.164)
STEM=(.105,.191,.077)
PINK=(.568,.260,.238)
TIP=(.798,.491,.446)


def blend(a,b,t):
    return tuple(u+(v-u)*t for u,v in zip(a,b))


class Form:
    def __init__(self):
        self.points=[]
        self.colors=[]
        self.faces=[]
        self.uv=[]

    def point(self, position, color):
        idx=len(self.points)
        self.points.append(position)
        self.colors.append(color)
        return idx

    def face(self, ids, uv):
        self.faces.append(tuple(ids))
        self.uv.append(tuple(uv))


def leaf(cx,cy,rx,ry,height,angle,variant,detail):
    form=Form()
    sides=64 if detail else (12 if variant==0 else 10)
    fractions=(.12,.23,.37,.50,.64,.77,.87,.95,1) if detail else (.47,1)
    ux,uy=(68,196) if variant==0 else (323,447)
    def leaf_vertex(r,a,lower):
        ray=r*(1+.042*math.sin(5*a+.5)+.032*math.cos(3*a))
        x=rx*ray*math.cos(a)
        y=ry*ray*math.sin(a)
        curl=max(0,math.cos(a-.76+variant*.87))**5
        ripple=.006*math.sin(a*3+.53)+.004*math.cos(a*7+.4)
        vein=max(0,1-5.3*abs(math.sin(6*a+r*.57)))*r
        seed=(.0035*vein+.0009*math.sin(53*x+101*y)*math.cos(93*x-122*y)) if detail else 0
        upper=height+.003+.010*r*r+(.012+.012*variant)*r**4*curl+r*r*r*r*ripple+seed
        z=upper-.009-.004*(1-r) if lower else upper
        r1=.12+.23*r+.19*(.5+.5*math.sin(a*3+r*2.5))+.43*vein
        color=blend(LEAF,VEIN,r1)
        if lower: color=blend((.068,.117,.055),color,.32)
        return (cx+x*math.cos(angle)-y*math.sin(angle),cy+x*math.sin(angle)+y*math.cos(angle),z),color
    def uv(r,a,lower):
        mx=uy if lower else ux
        return mx+50*r*math.cos(a),65+50*r*math.sin(a)*(-1 if lower else 1)

    rings=[]
    for lower in (False,True):
        radial=fractions if not lower else (1,)
        center=form.point(*leaf_vertex(0,0,lower))
        rows=[]
        for radius in radial:
            rows.append([form.point(*leaf_vertex(radius,TAU*j/sides,lower)) for j in range(sides)])
        for j in range(sides):
            nxt=(j+1)%sides
            a,b=TAU*j/sides,TAU*(j+1)/sides
            ids=[center,rows[0][j],rows[0][nxt]]
            tex=[uv(0,0,lower),uv(radial[0],a,lower),uv(radial[0],b,lower)]
            form.face(ids[::-1] if lower else ids,tex[::-1] if lower else tex)
            for q in range(1,len(rows)):
                form.face([rows[q-1][j],rows[q][j],rows[q][nxt],rows[q-1][nxt]],
                          [uv(radial[q-1],a,lower),uv(radial[q],a,lower),
                           uv(radial[q],b,lower),uv(radial[q-1],b,lower)])
        rings.append(rows[-1])
    for j in range(sides):
        nxt=(j+1)%sides
        x=12+variant*254+(228*j/sides)
        x1=x+228/sides
        form.face([rings[0][j],rings[1][j],rings[1][nxt],rings[0][nxt]],[(x,135),(x,148),(x1,148),(x1,135)])
    return form


FLOWER_X,FLOWER_Y,FLOWER_Z=.159,.187,.201
BUD_X,BUD_Y,BUD_Z=.342,.062,.142


def petal_position(i,t,s,detail):
    inside=i>=6
    a=(TAU*(i-6)/4+.21 if inside else TAU*i/6)+.07*math.sin(i*2)
    taper=math.sin(math.pi*t)**.72
    width=(.029 if inside else .041)*taper
    radial=(.014+(.075 if inside else .111)*t+.010*math.sin(math.pi*t))
    along=width*s
    h=FLOWER_Z+(.080 if inside else .052)*t*t+.030*t+.018*abs(s)*taper
    h+=.015*math.sin(math.pi*t)
    grooves=.0014*math.sin(16*s+6*t)*taper if detail else 0
    h+=grooves
    p=(FLOWER_X+math.cos(a)*radial-math.sin(a)*along,
       FLOWER_Y+math.sin(a)*radial+math.cos(a)*along,h)
    color=blend((.396,.161,.151),blend(PINK,TIP,t*.86),.36+.64*t)
    color=blend(color,TIP,.063*abs(s)*taper+.028*math.sin(14*s+2*t))
    return p,color


def petals(detail):
    form=Form()
    along=tuple(k/18 for k in range(1,18)) if detail else (.34,.70)
    across=tuple(k/4 for k in range(-4,5)) if detail else (-1.,0.,1.)
    for i in range(10):
        x,y=10+(i%7)*72,170+(i//7)*111
        def uv(t,s):
            return x+30+s*26*(math.sin(math.pi*t)**.72),y+84*t
        rows=[]
        base=form.point(*petal_position(i,0,0,detail))
        tip=form.point(*petal_position(i,1,0,detail))
        for t in along:
            rows.append([form.point(*petal_position(i,t,s,detail)) for s in across])
        for j,(a,b) in enumerate(zip(across,across[1:])):
            form.face([base,rows[0][j],rows[0][j+1]],[uv(0,0),uv(along[0],a),uv(along[0],b)])
            for k in range(1,len(rows)):
                form.face([rows[k-1][j],rows[k][j],rows[k][j+1],rows[k-1][j+1]],
                          [uv(along[k-1],a),uv(along[k],a),uv(along[k],b),uv(along[k-1],b)])
            form.face([rows[-1][j],tip,rows[-1][j+1]],[uv(along[-1],a),uv(1,0),uv(along[-1],b)])
    return form


def lathe(points, tile, color_at, sides, detail=False):
    # Each control ring names the height, offset, and radius of a closed organic tube.
    f=Form()
    x,y,w,h=tile
    if detail:
        levels=tuple(tuple(a+(b-a)*t/5 for a,b in zip(p,q))
                     for p,q in zip(points,points[1:]) for t in range(5))+(points[-1],)
        sides*=4
    else: levels=points
    rows=[]
    z0,z1=levels[0][0],levels[-1][0]
    params=[(p[0]-z0)/(z1-z0) for p in levels]
    for param,(z,cx,cy,r) in zip(params,levels):
        rows.append([f.point((cx+r*math.cos(TAU*j/sides)*(1+(.055*math.cos(TAU*j*5/sides)*math.sin(math.pi*param) if detail else 0)),
                              cy+r*math.sin(TAU*j/sides),z),color_at(param,j/sides)) for j in range(sides)])
    for i in range(len(rows)-1):
        for j in range(sides):
            n=(j+1)%sides
            u,v=x+w*j/sides,x+w*(j+1)/sides
            b,t=y+h*params[i],y+h*params[i+1]
            f.face([rows[i][j],rows[i][n],rows[i+1][n],rows[i+1][j]],[(u,b),(v,b),(v,t),(u,t)])
    for side in (0,1):
        i=-1 if side else 0
        z,cx,cy,r=levels[i]
        center=f.point((cx,cy,z),color_at(params[i],.5))
        px,py=x+10+20*side,y+h+12
        for j in range(sides):
            n=(j+1)%sides
            angles=[TAU*k/sides for k in (j,n)]
            uv=[(px,py)]+[(px+6*math.cos(a),py+6*math.sin(a)) for a in angles]
            face=[center,rows[i][j],rows[i][n]]
            f.face(face if side else face[::-1],uv if side else uv[::-1])
    return f


def stem(cx,cy,top,tile,detail):
    return lathe(((-.055,cx-.037,cy+.016,.012),(.05,cx-.023,cy+.015,.010),
                  (top,cx,cy,.0084)),tile,lambda t,a:blend(STEM,LEAF,.29*t+.10*math.cos(a*TAU)),5,detail)


def bud(detail):
    coords=((BUD_Z-.005,BUD_X,BUD_Y,.013),(BUD_Z+.027,BUD_X+.006,BUD_Y,.038),
            (BUD_Z+.065,BUD_X+.017,BUD_Y+.003,.029),(BUD_Z+.104,BUD_X+.030,BUD_Y+.009,.004))
    return lathe(coords,(259,420,117,28),
                 lambda t,a:blend(blend(STEM,PINK,min(1,t*1.87)),TIP,.34*t+.06*math.cos(a*TAU*5)),7,detail)


def pod(detail):
    coords=((FLOWER_Z+.017,FLOWER_X,FLOWER_Y,.020),(FLOWER_Z+.059,FLOWER_X,FLOWER_Y,.043),
            (FLOWER_Z+.072,FLOWER_X,FLOWER_Y,.040))
    return lathe(coords,(389,420,105,28),
                 lambda t,a:blend((.344,.245,.066),(.618,.458,.139),.62*t+.15*math.cos(a*TAU*7)),8,detail)


BUILDERS={
    "leaf_main":lambda detail:leaf(0,0,.282,.235,.003,.12,0,detail),
    "leaf_small":lambda detail:leaf(.324,-.213,.115,.098,.009,-.42,1,detail),
    "stem_flower":lambda detail:stem(FLOWER_X,FLOWER_Y,FLOWER_Z+.019,(11,420,111,28),detail),
    "stem_bud":lambda detail:stem(BUD_X,BUD_Y,BUD_Z,(137,420,110,28),detail),
    "petals":petals,"pod":pod,"bud":bud,
}


def white_model(forms):
    elements=[]
    for name,form in forms.items():
        node_id=str(uuid.uuid5(uuid.NAMESPACE_URL,f"yongchang/river-lotus/{name}"))
        coords={f"v{i:03}":[round(x*20,5),round(z*20,5),round(-y*20,5)]
                for i,(x,y,z) in enumerate(form.points)}
        faces={}
        for i, (indices,UVs) in enumerate(zip(form.faces,form.uv)):
            names=[f"v{k:03}" for k in indices]
            faces[f"f{i:04}"]={"vertices":names,"uv":dict(zip(names,UVs))}
        elements.append({"type":"mesh","name":name,"uuid":node_id,"vertices":coords,"faces":faces,"origin":[0,0,0]})
    info={"meta":{"format_version":"4.10","model_format":"free","box_uv":False},
          "name":"Yongchang — river lotus white model","resolution":{"width":512,"height":512},
          "elements":elements,"outliner":[i["uuid"] for i in elements],"textures":[]}
    (OUT/"lotus-white.bbmodel").write_text(json.dumps(info,indent=2,ensure_ascii=False)+"\n",encoding="utf8")


def linked_form(name,form,paint):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(form.points,[],form.faces)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    if paint:
        color=mesh.color_attributes.new(name="BakeColor",type="FLOAT_COLOR",domain="POINT")
        for i,value in enumerate(form.colors):
            color.data[i].color=(*[min(1,max(0,x)) for x in value],1)
    else:
        map_layer=mesh.uv_layers.new(name="LotusAtlas")
        for face,coords in zip(mesh.polygons,form.uv):
            for loop,uv in zip(face.loop_indices,coords):
                map_layer.data[loop].uv=(uv[0]/SIZE,uv[1]/SIZE)
        # Triangulate before baking. The runtime importer receives the identical triangles.
        tri=bmesh.new()
        tri.from_mesh(mesh)
        bmesh.ops.triangulate(tri,faces=list(tri.faces),quad_method="BEAUTY")
        tri.to_mesh(mesh)
        tri.free()
    for polygon in mesh.polygons: polygon.use_smooth=True
    obj.data.update()
    return obj


def repair_tangent_samples(image):
    """Replace reversed rays at the folds of thin leaves without disturbing valid bake detail."""
    size=SIZE
    data=np.empty(size*size*4,dtype=np.float32)
    image.pixels.foreach_get(data)
    rgba=data.reshape(size,size,4)
    bad=np.flatnonzero(rgba[:,:,2].ravel()<.5)
    valid=rgba[:,:,2]>.66
    boundary=rgba[:,:,:3].copy()
    offsets=sorted(((x,y) for x in range(-8,9) for y in range(-8,9) if x*x+y*y<=64),
                   key=lambda p:p[0]**2+p[1]**2)
    for index in bad:
        y,x=divmod(int(index),size)
        hits=[]
        for dx,dy in offsets:
            i,j=x+dx,y+dy
            if 0<=i<size and 0<=j<size and valid[j,i]:
                hits.append(boundary[j,i])
                if len(hits)==4:
                    break
        normal=np.mean(hits,axis=0)*2-1 if hits else np.array([0,0,1.])
        rgba[y,x,:3]=.5+.5*normal/np.linalg.norm(normal)
    image.pixels.foreach_set(data)
    return len(bad)



def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    scene.cycles.samples=4
    scene.cycles.device="CPU"
    scene.render.threads_mode="FIXED"
    scene.render.threads=6

    sculpt=bpy.data.materials.new("Lotus sculpt pigment")
    sculpt.use_nodes=True
    s=sculpt.node_tree
    color=s.nodes.new("ShaderNodeVertexColor")
    color.layer_name="BakeColor"
    s.links.new(color.outputs["Color"],s.nodes.get("Principled BSDF").inputs["Base Color"])
    surface=bpy.data.materials.new("River lotus | wet leaf, petal and stem")
    surface.use_nodes=True
    target=surface.node_tree
    base=bpy.data.images.new("Lotus albedo atlas",SIZE,SIZE,alpha=False)
    normals=bpy.data.images.new("Lotus tangent normal atlas",SIZE,SIZE,alpha=False)
    normals.colorspace_settings.name="Non-Color"
    normals.generated_color=(.5,.5,1,1)
    base_node=target.nodes.new("ShaderNodeTexImage")
    base_node.image=base
    normal_node=target.nodes.new("ShaderNodeTexImage")
    normal_node.image=normals
    # The low contours sample the sculpt's parameterization with substantially fewer rings.
    high={name:linked_form(f"High {name}",builder(True),True) for name,builder in BUILDERS.items()}
    forms={name:builder(False) for name,builder in BUILDERS.items()}
    white_model(forms)
    low={name:linked_form(name,form,False) for name,form in forms.items()}
    for i,name in enumerate(BUILDERS):
        hi,lo=high[name],low[name]
        hi.data.materials.append(sculpt)
        lo.data.materials.append(surface)
        bpy.ops.object.select_all(action="DESELECT")
        hi.select_set(True)
        lo.select_set(True)
        bpy.context.view_layer.objects.active=lo
        for kind,texture in (("DIFFUSE",base_node),("NORMAL",normal_node)):
            target.nodes.active=texture
            opts={"type":kind,"use_selected_to_active":True,"cage_extrusion":.016,
                  "max_ray_distance":.041,"normal_space":"TANGENT","margin":5,"use_clear":i==0}
            if kind=="DIFFUSE": opts["pass_filter"]={"COLOR"}
            assert bpy.ops.object.bake(**opts)=={"FINISHED"}
    corrected=repair_tangent_samples(normals)
    for image,name in ((base,"lotus-basecolor.png"),(normals,"lotus-normal.png")):
        image.filepath_raw=str(OUT/name)
        image.file_format="PNG"
        image.save()
        image.pack()
    pbr=target.nodes.get("Principled BSDF")
    pbr.inputs["Roughness"].default_value=.77
    target.links.new(base_node.outputs["Color"],pbr.inputs["Base Color"])
    mapping=target.nodes.new("ShaderNodeNormalMap")
    mapping.inputs["Strength"].default_value=.72
    target.links.new(normal_node.outputs["Color"],mapping.inputs["Color"])
    target.links.new(mapping.outputs["Normal"],pbr.inputs["Normal"])
    bpy.ops.object.select_all(action="DESELECT")
    for obj in high.values():
        obj.hide_set(True)
        obj.hide_render=True
    for obj in low.values():
        obj.select_set(True)
    bpy.context.view_layer.objects.active=low["leaf_main"]
    bpy.ops.export_scene.gltf(filepath=str(OUT/"lotus-library.glb"),export_format="GLB",
                             use_selection=True,export_tangents=True,export_yup=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"lotus-high-low.blend"))
    stats={name:{"sculpt_faces":len(high[name].data.polygons),"low_triangles":len(low[name].data.polygons)} for name in BUILDERS}
    (OUT/"model-statistics.json").write_text(json.dumps({"pieces":stats,"tangent_ray_repairs":corrected},indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    main()
