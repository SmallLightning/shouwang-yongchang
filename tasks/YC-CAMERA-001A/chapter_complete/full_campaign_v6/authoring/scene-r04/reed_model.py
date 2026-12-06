"""Build four sculpted and retopologized river reeds with shared Cycles textures."""
import json
import math
import uuid
import sys
from pathlib import Path

import numpy as np
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lotus_model import Form, OUT, SIZE, blend, linked_form, repair_tangent_samples


HEIGHT=(.47,.62,.76,.88)
OLIVE=(.159,.221,.083)
LEAF=(.211,.307,.112)
VANE=(.361,.388,.165)
STRAW=(.401,.274,.123)
TIP=(.680,.512,.286)


def center(t, variant):
    return (.097+.011*variant)*t**1.8, .027*math.sin(2.4*t)*t, -.084+(HEIGHT[variant]+.084)*t


def stalk(variant, detail):
    f=Form()
    sides=20 if detail else 4
    ts=[k/20 for k in range(21)] if detail else [0,.48,1]
    rows=[]
    for t in ts:
        x,y,z=center(t,variant)
        r=.016+(-.0074 if variant<2 else -.0087)*t
        color=blend(OLIVE,VANE,.58*t+.06*math.sin(48*t)**2)
        rows.append([f.point((x+r*math.cos(math.tau*i/sides),y+r*math.sin(math.tau*i/sides),z),color) for i in range(sides)])
    u0=10+variant*128
    for k,t in enumerate(ts[:-1]):
        for i in range(sides):
            j=(i+1)%sides
            u,v=u0+107*i/sides,u0+107*(i+1)/sides
            y0,y1=10+102*t,10+102*ts[k+1]
            f.face((rows[k][i],rows[k][j],rows[k+1][j],rows[k+1][i]),((u,y0),(v,y0),(v,y1),(u,y1)))
    for cap,reverse in ((0,True),(-1,False)):
        c=f.point(center(ts[cap],variant),blend(OLIVE,VANE,ts[cap]*.58))
        x=u0+9+(0 if reverse else 25);y=130
        for i in range(sides):
            j=(i+1)%sides
            angles=(math.tau*i/sides,math.tau*j/sides)
            face=(c,rows[cap][i],rows[cap][j])
            coords=((x,y),*((x+6*math.cos(a),y+6*math.sin(a)) for a in angles))
            f.face(face[::-1] if reverse else face,coords[::-1] if reverse else coords)
    return f


def blade(variant, branch, detail):
    f=Form()
    start=.33+.28*branch
    a=(.38+variant*.45)+math.pi*branch
    ca,sa=math.cos(a),math.sin(a)
    x,y,z=center(start,variant)
    along=(.19+.018*variant)*(1-.14*branch)
    width=.036-.007*branch+.002*variant
    def vertex(t,s):
        radial=along*(.29*t+.71*t*t)
        envelope=(math.sin(math.pi*t)**.75)
        lateral=s*width*envelope+.014*math.sin(t*math.pi)*t
        h=z+(.105+.007*variant)*math.sin(1.73*t)-.052*t**3
        h+=.012*s*envelope+.011*(1-abs(s))*envelope
        vein=math.exp(-10*abs(s))*envelope
        texture=math.sin(43*t+4*s)*.0011*envelope if detail else 0
        tint=blend(LEAF,VANE,.26+.31*t+.32*vein)
        tint=blend(tint,STRAW,max(0,(t-.75)*1.2)*(.72+.28*abs(s)))
        return (x+ca*radial-sa*lateral,y+sa*radial+ca*lateral,h+texture),tint
    ts=[k/19 for k in range(1,19)] if detail else [.42,.76]
    across=[k/4 for k in range(-4,5)] if detail else [-1,0,1]
    base=f.point(*vertex(0,0));tip=f.point(*vertex(1,0))
    rows=[[f.point(*vertex(t,s)) for s in across] for t in ts]
    def uv(t,s):
        return (64+variant*128+49*s*math.sin(math.pi*t)**.75,151+branch*125+107*t)
    for j,(a,b) in enumerate(zip(across,across[1:])):
        f.face((base,rows[0][j],rows[0][j+1]),(uv(0,0),uv(ts[0],a),uv(ts[0],b)))
        for k in range(1,len(ts)):
            f.face((rows[k-1][j],rows[k][j],rows[k][j+1],rows[k-1][j+1]),
                   (uv(ts[k-1],a),uv(ts[k],a),uv(ts[k],b),uv(ts[k-1],b)))
        f.face((rows[-1][j],tip,rows[-1][j+1]),(uv(ts[-1],a),uv(1,0),uv(ts[-1],b)))
    return f


def plume(variant,detail):
    f=Form()
    x,y,z=center(1,variant)
    for i in range(4):
        rise=(.067,.118,.163,.143)[i]
        spread=(.063,.055,.041,.078)[i]
        width=(.013,.010,.010,.009)[i]
        yaw=(.48,2.23,3.43,5.34)[i]+.12*variant
        a,b=math.cos(yaw),math.sin(yaw)
        ts=[v/12 for v in range(1,12)] if detail else [.48]
        ss=[v/3 for v in range(-3,4)] if detail else [-1,0,1]
        def tip(t,s):
            cross=width*math.sin(math.pi*t)**.64*s
            bend=spread*t*t
            fluff=.0021*math.sin(44*t+5*s)*math.sin(math.pi*t) if detail else 0
            return ((x+a*bend-b*cross,y+b*bend+a*cross,
                    z-.007+i*.011+rise*t+.015*math.sin(math.pi*t)*(1-abs(s))+fluff),
                    blend(STRAW,TIP,.29+.67*t+.05*math.sin(17*t+6*s)))
        def uv(t,s):
            return 18+variant*128+i*30+10*s*math.sin(math.pi*t)**.64,408+92*t
        base=f.point(*tip(0,0)); end=f.point(*tip(1,0))
        rings=[[f.point(*tip(t,s)) for s in ss] for t in ts]
        for k,(l,r) in enumerate(zip(ss,ss[1:])):
            f.face((base,rings[0][k],rings[0][k+1]),(uv(0,0),uv(ts[0],l),uv(ts[0],r)))
            for j,t in enumerate(ts[1:],1):
                f.face((rings[j-1][k],rings[j][k],rings[j][k+1],rings[j-1][k+1]),
                       (uv(ts[j-1],l),uv(t,l),uv(t,r),uv(ts[j-1],r)))
            f.face((rings[-1][k],end,rings[-1][k+1]),(uv(ts[-1],l),uv(1,0),uv(ts[-1],r)))
    return f


def forms(detail):
    for i in range(4):
        yield i,"stem",stalk(i,detail)
        for branch in range(2):
            yield i,f"blade_{branch+1}",blade(i,branch,detail)
        if i>=2:
            yield i,"panicles",plume(i,detail)


def white(sculpted):
    elements=[]
    for i,name,m in sculpted:
        key=str(uuid.uuid5(uuid.NAMESPACE_URL,f"yongchang/reed/{i}/{name}"))
        coords={f"v{j:03}":[round(x*18,5),round(z*18,5),round(-y*18,5)]
                for j,(x,y,z) in enumerate(m.points)}
        fs={}
        for j,(face,texture) in enumerate(zip(m.faces,m.uv)):
            keys=[f"v{k:03}" for k in face]
            fs[f"f{j:03}"]={"vertices":keys,"uv":dict(zip(keys,texture))}
        elements.append({"type":"mesh","name":f"{i+1}_{name}","uuid":key,
                         "vertices":coords,"faces":fs,"origin":[i*8.4,0,0]})
    model={"meta":{"format_version":"4.10","model_format":"free","box_uv":False},
           "name":"Yongchang — Reeds at the bank","resolution":{"width":512,"height":512},
           "elements":elements,"outliner":[i["uuid"] for i in elements],"textures":[]}
    (OUT/"reed-white.bbmodel").write_text(json.dumps(model,indent=2,ensure_ascii=False)+"\n",encoding="utf8")


def fill_raster_pinholes(image, items):
    """Close isolated sub-texel gaps using baked pixels from the same UV island."""
    buffer=np.empty(SIZE*SIZE*4,dtype=np.float32)
    image.pixels.foreach_get(buffer)
    rgb=buffer.reshape(SIZE,SIZE,4)[:,:,:3]
    filled=0
    for obj in items:
        mesh=obj.data
        mesh.calc_loop_triangles()
        coords=mesh.uv_layers.active.data
        occupied=np.zeros((SIZE,SIZE),dtype=bool)
        for tri in mesh.loop_triangles:
            a,b,c=(np.asarray(coords[i].uv)*SIZE for i in tri.loops)
            ab,ac=b-a,c-a
            det=ab[0]*ac[1]-ab[1]*ac[0]
            yy,xx=np.mgrid[int(min(a[1],b[1],c[1])):int(max(a[1],b[1],c[1]))+1,
                           int(min(a[0],b[0],c[0])):int(max(a[0],b[0],c[0]))+1]
            dx,dy=xx+.5-a[0],yy+.5-a[1]
            t=(dx*ac[1]-dy*ac[0])/det;s=(ab[0]*dy-ab[1]*dx)/det
            interior=(t>1e-5)&(s>1e-5)&(t+s<1-1e-5)
            occupied[yy[interior],xx[interior]]=True
        good=occupied&(rgb.max(2)>.005)
        holes=np.argwhere(occupied&~good)
        assert len(holes)<=8, obj.name
        for y,x in holes:
            row=slice(max(0,y-3),min(SIZE,y+4))
            col=slice(max(0,x-3),min(SIZE,x+4))
            use=good[row,col]
            assert use.any(),obj.name
            rgb[y,x]=rgb[row,col][use].mean(0)
            filled+=1
    image.pixels.foreach_set(buffer)
    return filled



def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    scene.cycles.samples=2
    scene.cycles.device="CPU"
    scene.render.threads_mode="FIXED"
    scene.render.threads=6
    sculpt=bpy.data.materials.new("Reed pigment")
    sculpt.use_nodes=True
    color=sculpt.node_tree.nodes.new("ShaderNodeVertexColor")
    color.layer_name="BakeColor"
    sculpt.node_tree.links.new(color.outputs["Color"],sculpt.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
    material=bpy.data.materials.new("Reed | damp stem and straw plume")
    material.use_nodes=True
    material.use_backface_culling=False
    nodes,links=material.node_tree.nodes,material.node_tree.links
    albedo=bpy.data.images.new("Reed albedo",SIZE,SIZE,alpha=False)
    normals=bpy.data.images.new("Reed tangent normal",SIZE,SIZE,alpha=False)
    normals.colorspace_settings.name="Non-Color"
    normals.generated_color=(.5,.5,1,1)
    diffuse=nodes.new("ShaderNodeTexImage");diffuse.image=albedo
    normal=nodes.new("ShaderNodeTexImage");normal.image=normals

    high={f"reed_{i}_{k}":linked_form(f"High reed_{i}_{k}",item,True) for i,k,item in forms(True)}
    shapes=list(forms(False))
    white(shapes)
    low={f"reed_{i}_{k}":linked_form(f"reed_{i}_{k}",item,False) for i,k,item in shapes}
    for index,key in enumerate(low):
        hi,lo=high[key],low[key]
        hi.data.materials.append(sculpt)
        lo.data.materials.append(material)
        bpy.ops.object.select_all(action="DESELECT")
        hi.select_set(True)
        lo.select_set(True)
        bpy.context.view_layer.objects.active=lo
        for name,tex in (("DIFFUSE",diffuse),("NORMAL",normal)):
            nodes.active=tex
            opts={"type":name,"use_selected_to_active":True,"cage_extrusion":.024,
                  "max_ray_distance":.059,"normal_space":"TANGENT","margin":4,"use_clear":index==0}
            if name=="DIFFUSE": opts["pass_filter"]={"COLOR"}
            assert bpy.ops.object.bake(**opts)=={"FINISHED"}
    corrected=repair_tangent_samples(normals)
    pinholes=fill_raster_pinholes(albedo,low.values())
    for img,file in ((albedo,"reed-basecolor.png"),(normals,"reed-normal.png")):
        img.filepath_raw=str(OUT/file)
        img.file_format="PNG";img.save();img.pack()
    shader=nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value=.84
    links.new(diffuse.outputs["Color"],shader.inputs["Base Color"])
    sample=nodes.new("ShaderNodeNormalMap")
    sample.inputs["Strength"].default_value=.54
    links.new(normal.outputs["Color"],sample.inputs["Color"])
    links.new(sample.outputs["Normal"],shader.inputs["Normal"])

    bpy.ops.object.select_all(action="DESELECT")
    for item in high.values():
        item.hide_set(True)
        item.hide_render=True
    for item in low.values():
        item.select_set(True)
    bpy.context.view_layer.objects.active=next(iter(low.values()))
    bpy.ops.export_scene.gltf(filepath=str(OUT/"reed-library.glb"),export_format="GLB",
                             use_selection=True,export_tangents=True,export_yup=True)
    for key,obj in (*high.items(),*low.items()):
        obj.location.x=int(key.split("_")[1])*.79
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"reed-high-low.blend"))
    stats={"atlas":[SIZE,SIZE],"tangent_ray_repairs":int(corrected),"albedo_pinholes":pinholes,"pieces":
           {k:{"sculpt_faces":len(high[k].data.polygons),"low_triangles":len(low[k].data.polygons)} for k in low}}
    (OUT/"model-statistics.json").write_text(json.dumps(stats,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    main()
