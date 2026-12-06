"""Author three grounded small-voxel broadleaf trees with a common baked atlas."""
import json
import math
from pathlib import Path
import sys
import uuid

import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lotus_model import Form, OUT, SIZE, blend, linked_form, repair_tangent_samples
from willow_model import closed, spline

CROWNS=(
    ((-.03,.05,3.16,.54,.46,.27),(-.65,.37,2.80,.56,.48,.28),(.70,.19,2.75,.54,.49,.27),
     (-.58,-.48,2.40,.58,.45,.27),(.49,-.50,2.53,.53,.48,.28),(-.10,.64,2.37,.51,.47,.27),
     (.91,.43,2.12,.43,.34,.25),(-.93,.05,1.99,.40,.33,.24)),
    ((.23,.17,3.28,.49,.45,.26),(-.36,-.32,2.83,.48,.46,.26),(.68,.51,2.75,.55,.41,.28),
     (.85,-.33,2.51,.56,.43,.26),(-.60,.24,2.41,.46,.40,.26),(.17,-.54,2.26,.48,.39,.25),
     (.68,.75,2.26,.42,.33,.23),(-.89,-.18,2.01,.38,.30,.22)),
    ((-.07,.01,3.04,.40,.37,.25),(-.35,.31,2.64,.40,.36,.26),(.40,.28,2.57,.44,.37,.27),
     (-.44,-.36,2.51,.41,.34,.25),(.34,-.33,2.23,.41,.36,.23),(-.44,.33,2.12,.34,.36,.24),
     (.15,.55,1.91,.31,.31,.22),(-.58,-.05,1.82,.33,.30,.21)),
)
NAMES=("Mature", "Bank leaning", "Open young")
BOTTOM=-.067
TOP_COLORS=((.240,.286,.101),(.291,.311,.122),(.211,.275,.091))
INNER=(.070,.109,.039)


def tile(variant,index):
    return (variant*168+3+(index%4)*41,3+(index//4)*72,39,69)


def trunk_spec(v):
    lean=(.045,.23,-.075)[v]
    return ((0,0,BOTTOM,.152),(0,0,.08,.127),(0,.012,.42,.108),
            (.17*lean,.005,.88,.101),(.43*lean,-.014,1.34,.079),
            (.68*lean,.012,1.86,.058),(.77*lean,.052,2.37,.036),
            (lean,.045,CROWNS[v][0][2]-.08,.017))


def wood(curve,v,i,level):
    def profile(t):
        x,z,y,r=spline(curve,t)
        return np.array((x,z,y)),max(.003,r),max(.003,r*.90)
    if level=="high":
        sides,steps=20,32 if i==0 else 22
    elif level=="near":
        sides,steps=(8,9) if i==0 else ((6,5) if i<8 else (5,4))
    else:
        sides,steps=(6,8) if i==0 else (3,3)
    form=closed(profile,np.linspace(0,1,steps),sides,tile(v,i),"bark",v*47+i,
                level=="high",np.array((1.,0.,0.)) if i==0 or i>=8 else np.array((0.,1.,0.)))
    form.colors=[(r*1.27,g*1.04,b*.78) for r,g,b in form.colors]
    return form


def cluster(v,index,spec,level,accent=False):
    f=Form()
    cx,cz,y,w,d,height=spec
    rng=v*13.7+index*1.87
    phase=.17+index*.83
    start=12+index if not accent else 20+index
    tx,ty,tw,th=tile(v,start)
    if level=="high":
        sides=36
        shapings=((-.81,.30),(-.64,.57),(-.41,.82),(-.17,1.0),(.04,.96),
                  (.24,.92),(.48,.79),(.66,.61),(.85,.41),(.94,.25))
    elif level=="near":
        sides=6 if accent else 9
        shapings=((-0.55,.61),(.04,1.0),(.62,.58)) if accent else ((-.67,.57),(-.22,.98),(.25,.91),(.72,.48))
    else:
        sides=6
        shapings=((-0.55,.68),(-.04,1.0),(.55,.68))
    rows=[]
    for k,(j,r) in enumerate(shapings):
        row=[]
        for i in range(sides):
            a=math.tau*i/sides
            rad=r*(1+.14*math.sin(3*a+phase)+.11*math.cos(5*a-phase*1.17)+.037*math.sin(8*a+j*5.1))
            z=j+.16*math.sin(4*a+.9*j+phase)*r+.065*math.cos(7*a+phase)*r
            char=.45+.38*math.sin(6*a+j*3.8+rng)*math.sin(4.7*j+phase)
            if level=="high":
                vein=math.sin(19*a+j*17)*math.cos(j*21+a*8.8)
                rad+=.035*vein*r
                z+=.092*vein
                char+=.13*vein
            top=.22+.51*(j+1)*.5+.15*char+.042*math.sin(rng)
            col=blend(INNER,TOP_COLORS[v],top)
            p=(cx+w*(math.cos(a)*rad+.07*j),cz+d*(math.sin(a)*rad+.05*j),y+height*z)
            row.append(f.point(p,col))
        rows.append(row)

    base=ty+1
    section=th-17
    for i in range(sides):
        j=(i+1)%sides
        u0=tx+1+(tw-2)*i/sides
        u1=tx+1+(tw-2)*(i+1)/sides
        for k in range(len(rows)-1):
            a=base+section*k/(len(rows)-1)
            b=base+section*(k+1)/(len(rows)-1)
            f.face((rows[k][i],rows[k][j],rows[k+1][j],rows[k+1][i]),
                   ((u0,a),(u1,a),(u1,b),(u0,b)))
    for sign,k in ((-1,0),(1,-1)):
        endpoint=f.point((cx+sign*.065*w,cz+sign*.052*d,y+sign*height),
                         blend(INNER,TOP_COLORS[v],.31 if sign<0 else .80))
        x0=tx+(8 if sign<0 else 24)
        y0=ty+th-8
        for i in range(sides):
            j=(i+1)%sides
            angle=(math.tau*i/sides,math.tau*(i+1)/sides)
            uv=((x0,y0),*((x0+5*math.cos(a),y0+5*math.sin(a)) for a in angle))
            ids=(endpoint,rows[k][i],rows[k][j])
            f.face(ids if sign>0 else ids[::-1],uv if sign>0 else uv[::-1])
    return f


def raw_forms(v,lod):
    trunk=trunk_spec(v)
    yield "trunk",wood(trunk,v,0,lod)
    shapings=((.83,.84,1.28,1.29),(.90,.78,1.27,1.24),(.86,.91,1.18,1.22))
    fx,fz,spread,depth=shapings[v]
    forms=[]
    for i,(x,z,y,w,d,h) in enumerate(CROWNS[v]):
        if 0<i<6:
            y+=.10 if i in (3,4,5) else -.09
        forms.append((x*fx,z*fz,y,w*spread,d*spread,h*depth))
    for i,(x,z,y,w,d,h) in enumerate(forms[1:],1):
        origin=(.64,.57,.52,.50,.48,.40,.38)[i-1]
        sx,sz,sy,r=spline(trunk,origin)
        spine=((sx,sz,sy,.067 if i<=3 else .049),
               (sx+.35*(x-sx),sz+.33*(z-sz),sy+.44*(y-sy),.052 if i<5 else .032),
               (sx+.75*(x-sx),sz+.72*(z-sz),sy+.81*(y-sy),.032 if i<4 else .022),
               (x,z,y-.065,.013))
        yield f"bough_{i}",wood(spine,v,i,lod)
    roots=() if lod=="overview" else (.25,2.18,4.21)
    for i,a in enumerate(roots,8):
        x,z=math.cos(a+.29*v),math.sin(a+.29*v)
        root=((0,0,.092,.061),(.104*x,.104*z,.023,.055),(.174*x,.174*z,-.042,.031),(.216*x,.216*z,-.075,.007))
        yield f"buttress_{i-7}",wood(root,v,i,lod)
    for i,spec in enumerate(forms):
        yield f"crown_{i}",cluster(v,i,spec,lod)
        if lod!="overview" and i<6:
            x,z,y,w,d,h=spec
            phase=i*2.13+v
            small=(x+math.cos(phase)*w*.57,z+math.sin(phase)*d*.56,y+h*.36,
                   w*.49,d*.53,h*.74)
            yield f"leaf_ledge_{i}",cluster(v,i,small,lod,True)


def export_white(data):
    parts=[]
    groups=[]
    for v,entries in enumerate(data):
        members=[]
        for name,m in entries:
            uid=str(uuid.uuid5(uuid.NAMESPACE_URL,f"yc/v6/broadleaf/{v}/{name}"))
            keys=[f"v{i:03}" for i in range(len(m.points))]
            offset=4.6*(v-1)
            ps=dict(zip(keys,([round((x+offset)*18,5),round(y*18,5),round(-z*18,5)] for x,z,y in m.points)))
            faces={}
            for i,(face,uv) in enumerate(zip(m.faces,m.uv)):
                ordered=[keys[k] for k in face]
                faces[f"f{i:03}"]={"vertices":ordered,"uv":dict(zip(ordered,uv))}
            parts.append({"type":"mesh","name":NAMES[v]+" "+name,"uuid":uid,"origin":[offset*18,0,0],"vertices":ps,"faces":faces})
            members.append(uid)
        groups.append({"name":NAMES[v],"origin":[4.6*(v-1)*18,0,0],
                       "uuid":str(uuid.uuid5(uuid.NAMESPACE_URL,f"yc/v6/broadleaf/group/{v}")),
                       "children":members})
    model={"meta":{"format_version":"4.10","model_format":"free","box_uv":False},
           "name":"Village broadleaf trees","resolution":{"width":SIZE,"height":SIZE},
           "elements":parts,"outliner":groups,"textures":[]}
    (OUT/"broadleaf-white.bbmodel").write_text(json.dumps(model,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf8")


def material_setup():
    high=bpy.data.materials.new("Sculpt pigment")
    high.use_nodes=True
    col=high.node_tree.nodes.new("ShaderNodeVertexColor");col.layer_name="BakeColor"
    high.node_tree.links.new(col.outputs["Color"],high.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
    mat=bpy.data.materials.new("Broadleaf | weathered bark and layered green")
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    albedo=bpy.data.images.new("Broadleaf albedo",SIZE,SIZE,alpha=False)
    normal=bpy.data.images.new("Broadleaf normal",SIZE,SIZE,alpha=False)
    normal.colorspace_settings.name="Non-Color"
    diffuse=nodes.new("ShaderNodeTexImage");diffuse.image=albedo
    norm=nodes.new("ShaderNodeTexImage");norm.image=normal
    return high,mat,diffuse,norm


def build_objects(data,mat,detail,prefix):
    output=[]
    for v,variant in enumerate(data):
        rows={}
        for name,mesh in variant:
            obj=linked_form(f"{prefix}{v}_{name}",mesh,detail)
            obj.data.materials.append(mat)
            if not detail and (name.startswith("crown") or name.startswith("leaf_ledge")):
                for poly in obj.data.polygons:
                    poly.use_smooth=False
            rows[name]=obj
        output.append(rows)
    return output


def write_library(groups,name):
    merged=[]
    for i,group in enumerate(groups):
        bpy.ops.object.select_all(action="DESELECT")
        for obj in group.values():
            obj.select_set(True)
        bpy.context.view_layer.objects.active=group["trunk"]
        bpy.ops.object.join()
        ob=bpy.context.object
        ob.name=f"broadleaf_{i}"
        merged.append(ob)
    bpy.ops.object.select_all(action="DESELECT")
    for obj in merged:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(OUT/name),export_format="GLB",use_selection=True,
                              export_tangents=True,export_yup=True)
    return [len(obj.data.polygons) for obj in merged]


def main():
    from willow_model import auditable_islands
    near=[list(raw_forms(i,"near")) for i in range(3)]
    export_white(near)
    if "--white-only" in sys.argv[sys.argv.index("--")+1:]:
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.engine="CYCLES"
    bpy.context.scene.cycles.samples=2
    bpy.context.scene.render.threads_mode="FIXED"
    bpy.context.scene.render.threads=7
    pigment,mat,diffuse,norm=material_setup()
    high=build_objects([list(raw_forms(i,"high")) for i in range(3)],pigment,True,"Sculpt_")
    low=build_objects(near,mat,False,"Retopo_")
    occupied=np.zeros((SIZE,SIZE),dtype=np.uint8)
    islands=[]
    index=0
    detail_faces=[sum(len(x.data.polygons) for x in group.values()) for group in high]
    for v,variant in enumerate(near):
        for name,form in variant:
            selected=auditable_islands(form)
            occupied+=selected
            islands.append(selected>0)
            bpy.ops.object.select_all(action="DESELECT")
            sculpt,retopo=high[v][name],low[v][name]
            sculpt.select_set(True);retopo.select_set(True)
            bpy.context.view_layer.objects.active=retopo
            for kind,item in (("DIFFUSE",diffuse),("NORMAL",norm)):
                mat.node_tree.nodes.active=item
                args={"type":kind,"use_selected_to_active":True,"normal_space":"TANGENT","margin":2,
                      "use_clear":index==0,"cage_extrusion":.083,"max_ray_distance":.218}
                if kind=="DIFFUSE":
                    args["pass_filter"]={"COLOR"}
                assert bpy.ops.object.bake(**args)=={"FINISHED"},(v,name)
            index+=1
    assert occupied.max()==1
    def pixels(image):
        rgba=np.empty(SIZE*SIZE*4,dtype=np.float32)
        image.pixels.foreach_get(rgba)
        return rgba.reshape(SIZE,SIZE,4)
    a=pixels(diffuse.image)
    missed=0
    for island in islands:
        valid=island&(a[:,:,:3].max(2)>.005)
        for y,x in np.argwhere(island&~valid):
            sy,sx=slice(max(0,y-4),min(SIZE,y+5)),slice(max(0,x-4),min(SIZE,x+5))
            weights=valid[sy,sx]
            assert weights.any(),(y,x,"Unfilled atlas island")
            a[y,x,:3]=a[sy,sx,:3][weights].mean(0)
            missed+=1
    diffuse.image.pixels.foreach_set(a.ravel())
    normal_stats={"empty":int(np.sum((occupied>0)&(pixels(norm.image)[:,:,:3].max(2)<.005))),
                  "repaired_tangent_samples":int(repair_tangent_samples(norm.image))}
    for item,name in ((diffuse,"broadleaf-basecolor.png"),(norm,"broadleaf-normal.png")):
        item.image.filepath_raw=str(OUT/name)
        item.image.file_format="PNG"
        item.image.save();item.image.pack()
    links,nodes=mat.node_tree.links,mat.node_tree.nodes
    shader=nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value=.91
    links.new(diffuse.outputs["Color"],shader.inputs["Base Color"])
    n=nodes.new("ShaderNodeNormalMap")
    n.inputs["Strength"].default_value=.55
    links.new(norm.outputs["Color"],n.inputs["Color"])
    links.new(n.outputs["Normal"],shader.inputs["Normal"])

    for groups,tag in ((high,"Sculpt"),(low,"Retopology")):
        for i,group in enumerate(groups):
            collection=bpy.data.collections.new(f"{NAMES[i]} {tag}")
            bpy.context.scene.collection.children.link(collection)
            for item in group.values():
                for old in tuple(item.users_collection):
                    old.objects.unlink(item)
                collection.objects.link(item)
                item.location.x=4.6*(i-1)
                if tag=="Sculpt":
                    item.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"broadleaf-high-low.blend"))
    for group in low:
        for item in group.values():
            item.location.x=0
    counts=write_library(low,"broadleaf-near.glb")
    far=build_objects([list(raw_forms(i,"overview")) for i in range(3)],mat,False,"Overview_")
    far_counts=write_library(far,"broadleaf-overview.glb")
    result={"atlas_size":SIZE,"uv_texels":int((occupied>0).sum()),"duplicate_texels":0,
            "albedo_samples_recovered_in_island":missed,"corrected_albedo_empty":int(np.sum((occupied>0)&(a[:,:,:3].max(2)<.005))),
            "normal":normal_stats,"high":detail_faces,"near":counts,"overview":far_counts}
    (OUT/"art-statistics.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    print(result,flush=True)


if __name__=="__main__":
    main()
