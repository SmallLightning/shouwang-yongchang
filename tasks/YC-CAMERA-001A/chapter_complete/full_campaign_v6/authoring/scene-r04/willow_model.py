"""Build the surveyed dock willow with editable white and Cycles high/low sources."""
import json
import math
from pathlib import Path
import sys
import uuid

import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lotus_model import Form, OUT, SIZE, blend, linked_form, repair_tangent_samples

BARK=((.109,.095,.065),(.237,.201,.137))
LEAF=((.068,.098,.035),(.233,.291,.103))
NEW_TIP=(.346,.362,.132)
TRUNK=(
    (0,0,-.045,.143),(-.009,-.008,.070,.118),
    (-.035,-.012,.340,.097),(-.028,.013,.660,.089),
    (.005,.021,.980,.081),(.071,.032,1.280,.068),
    (.130,.028,1.570,.050),(.092,.016,1.920,.037),
    (.005,.040,2.235,.024),(-.106,.053,2.558,.014),
    (-.127,.024,2.666,.004),
)

# bough collar, intermediate joints and tips. The lower collars lie inside wood.
BOUGHS=(
    ((.012,.025,1.18,.059),(-.224,.064,1.44,.048),(-.505,.107,1.74,.035),(-.744,.105,1.985,.021),(-.889,.177,2.129,.008)),
    ((.090,.029,1.39,.050),(.270,-.145,1.645,.041),(.539,-.354,1.940,.023),(.771,-.473,2.102,.012),(.921,-.471,2.135,.005)),
    ((.127,.017,1.54,.040),(.265,.225,1.844,.031),(.525,.543,2.018,.021),(.629,.755,2.097,.013),(.637,.856,2.113,.004)),
    ((-.404,.098,1.63,.029),(-.494,-.135,1.855,.023),(-.614,-.381,2.103,.016),(-.752,-.581,2.21,.007)),
    ((-.696,.105,1.94,.022),(-.631,.364,2.061,.017),(-.748,.578,2.168,.009),(-.790,.694,2.205,.004)),
    ((.372,-.237,1.755,.025),(.326,-.436,2.010,.022),(.277,-.674,2.24,.012),(.222,-.856,2.303,.004)),
    ((.107,.023,1.83,.028),(.334,.022,2.139,.023),(.595,.051,2.348,.013),(.772,.143,2.416,.005)),
    ((.273,.230,1.85,.023),(.077,.391,2.022,.019),(-.045,.683,2.306,.012),(-.134,.801,2.391,.004)),
    ((.063,.029,2.03,.022),(-.178,-.129,2.275,.018),(-.337,-.245,2.442,.011),(-.482,-.309,2.483,.004)),
    ((-.054,.040,2.39,.016),(.046,-.215,2.535,.012),(.204,-.307,2.638,.008),(.286,-.331,2.645,.004)),
)
ROOTS=(
    ((0,0,.090,.066),(-.091,-.024,.043,.057),(-.151,-.059,-.027,.027),(-.205,-.069,-.045,.003)),
    ((0,-.012,.073,.058),(.071,-.071,.022,.047),(.132,-.113,-.025,.026),(.163,-.163,-.052,.003)),
    ((.001,.023,.064,.058),(.062,.102,.014,.043),(.080,.165,-.026,.021),(.112,.208,-.041,.004)),
)
TIP_HEIGHT=(1.52,1.44,1.51,1.59,1.59,1.66,1.73,1.79,1.88,1.93,1.95)


def spline(points,t):
    last=len(points)-1
    u=min(t*last,last)
    i=min(int(u),last-1)
    v=u-i
    p0,p1,p2,p3=(np.asarray(points[j],dtype=float) for j in (max(0,i-1),i,i+1,min(last,i+2)))
    return .5*((2*p1)+(-p0+p2)*v+(2*p0-5*p1+4*p2-p3)*v*v+(-p0+3*p1-3*p2+p3)*v*v*v)


def unit(v):
    return v/np.linalg.norm(v)


def tile(index):
    if index==0:
        return (5,401,174,105)
    if index<=6:
        return (181+(index-1)%3*108,406+(index-1)//3*51,103,47)
    n=index-7
    return (3+n%13*39,2+(n//13)*44,35,40)


def closed(profile,times,sides,chart,mat,seed,detail,right=None):
    form=Form()
    xx,yy,ww,hh=chart
    vb,vh=yy+1,hh-13
    rings=[]
    for t in times:
        center,rx,ry=profile(t)
        tangent=unit(profile(min(1,t+.002))[0]-profile(max(0,t-.002))[0])
        guide=right if right is not None else np.array((0.,1.,0.))
        a=unit(guide-tangent*np.dot(guide,tangent))
        b=np.cross(tangent,a)
        row=[]
        for j in range(sides):
            angle=math.tau*j/sides
            seam=.50+.25*math.sin(angle*5+1.8*t+seed)+.18*math.sin(angle*9+3.2*t+seed)
            if mat=="bark":
                ridge=(.058*math.sin(angle*7+3*t+seed)+.028*math.sin(angle*17+t*10)) if detail else .022*math.cos(angle*3+seed)
                shade=.13+.44*seam+.16*t
                color=blend(*BARK,shade)
                color=blend(color,(.131,.157,.076),.25*(1-t)**4*(.3+.7*seam))
            else:
                veins=abs(math.sin(angle*2+.39*math.sin(20*t)))**11
                packets=.5+.5*math.sin(34*t+2.4*math.cos(angle)+seed*.31)
                ridge=(.09*veins+.045*packets+.023*math.sin(23*t+2*angle)) if detail else 0
                shade=.19+.11*math.sin(seed)+.24*(.5+.5*math.cos(angle-.3))+.17*seam+.16*veins+.12*packets
                color=blend(*LEAF,min(shade,.91))
                color=blend(color,NEW_TIP,max(0,t-.62)*.70*(.55+.45*math.sin(seed)**2))
            v=center+(1+ridge)*(a*(rx*math.cos(angle))+b*(ry*math.sin(angle)))
            row.append(form.point(tuple(v),color))
        rings.append(row)

    for k,(t,u) in enumerate(zip(times,times[1:])):
        for j in range(sides):
            m=(j+1)%sides
            x0=xx+1+(ww-2)*j/sides
            x1=xx+1+(ww-2)*(j+1)/sides
            form.face((rings[k][j],rings[k][m],rings[k+1][m],rings[k+1][j]),
                      ((x0,vb+vh*t),(x1,vb+vh*t),(x1,vb+vh*u),(x0,vb+vh*u)))
    for k,reverse in ((0,True),(-1,False)):
        center = form.point(tuple(profile(times[k])[0]),form.colors[rings[k][0]])
        x,y=xx+(6 if reverse else 18),yy+hh-5
        radius=3.5
        for j in range(sides):
            m=(j+1)%sides
            a,b=(math.tau*p/sides for p in (j,j+1))
            p=(x+radius*math.cos(a),y+radius*math.sin(a))
            q=(x+radius*math.cos(b),y+radius*math.sin(b))
            face=(center,rings[k][j],rings[k][m])
            uv=((x,y),p,q)
            form.face(face[::-1] if reverse else face,uv[::-1] if reverse else uv)
    return form


def woody(label,points,index,detail):
    def profile(t):
        x,z,h,r=spline(points,t)
        return np.array((x,z,h)),max(r,.002),max(r,.002)*.89
    count=(48 if index==0 else 26) if detail else (len(points)*2-1 if index==0 else len(points)+1)
    levels=np.linspace(0,1,count)
    sides=(32 if index==0 else 20) if detail else (10 if index==0 else 7)
    guide=np.array((1.,0.,0.)) if label=="Trunk" or label.startswith("Root") else np.array((0.,0.,1.))
    return closed(profile,levels,sides,tile(index),"bark",index,detail,guide)


def frond(parent,number,index,detail):
    curve=BOUGHS[parent] if parent<len(BOUGHS) else TRUNK
    tip=number
    pick=(.73,.87,.98,.81,.91,.51,.68,.79,.86,.88)[tip]
    if parent==10:pick=(.86,.91,.96,.87,.94,.68,.73,.82,.90,.92)[tip]
    point=spline(curve,pick)
    angle=math.atan2(point[1],point[0])+(-.81,-.31,.04,.55,.95,-1.28,1.43,.23,-.68,.69)[tip]
    angle+=.11*math.sin(index*1.51)
    if parent==10:angle=math.tau*tip/10+.13
    direction=np.array((math.cos(angle),math.sin(angle),0))
    side=np.array((-direction[1],direction[0],0))
    origin=np.asarray(point[:3])
    endHeight=TIP_HEIGHT[parent]+(.045,-.055,.00,.070,-.032,.18,.22,.26,.13,.20)[tip]
    endHeight=min(float(origin[2])-.22,endHeight+.05*math.sin(index*1.74))
    travel=(.21,.29,.32,.22,.21,.13,.18,.15,.24,.24)[tip]
    span=(.091,.112,.138,.100,.096,.116,.129,.112,.066,.071)[tip]
    if parent in (8,9,10):span*=.87
    if parent==10:travel*=.81
    arc=(.043,.067,.073,.050,.060,.08,.10,.085,.079,.12)[tip]
    def profile(t):
        radial=travel*(.45*t+.55*t*t)
        curve=.029*math.sin(math.pi*t)*math.sin(index*.82)
        p=origin+radial*direction+curve*side
        p[2]=origin[2]+arc*math.sin(math.pi*t)**1.1-(origin[2]-endHeight)*t**1.62
        wave=max(0,math.sin(math.pi*t))**.75
        segmentation=.85+.15*math.sin(16*t+.65*tip)
        wide=.0026+span*wave*(.94-.29*t)*segmentation
        depth=.0018+span*wave*.18
        return p,wide,depth
    ts=np.linspace(0,1,22) if detail else (0,.28,.58,.84,1)
    if tip>=5 and not detail:
        ts=(0,.25,.55,.79,1) if tip<8 else (0,.47,.76,1)
    return closed(profile,ts,18 if detail else 4,tile(index),"leaf",index,detail,side)


def forms(detail):
    i=0
    for name,points in [("Trunk",TRUNK),*((f"Bough {i+1:02}",p) for i,p in enumerate(BOUGHS)),
                        *((f"Root {i+1:02}",p) for i,p in enumerate(ROOTS))]:
        yield name,woody(name,points,i,detail)
        i+=1
    for parent in range(11):
        for leaf in range(10):
            yield f"Curtain {parent+1:02} frond {leaf+1}",frond(parent,leaf,i,detail)
            i+=1


def write_white(forms_low):
    elements=[]
    groups={"Trunk and rooted boughs":[],"Hanging fronds":[]}
    for name,form in forms_low:
        uid=str(uuid.uuid5(uuid.NAMESPACE_URL,"yc/v6/willow/"+name))
        keys=[f"v{i:03}" for i in range(len(form.points))]
        points=dict(zip(keys,([round(x*18,5),round(y*18,5),round(-z*18,5)] for x,z,y in form.points)))
        faces={}
        for i,(face,uv) in enumerate(zip(form.faces,form.uv)):
            names=[keys[j] for j in face]
            faces[f"f{i:03}"]={"vertices":names,"uv":dict(zip(names,uv))}
        elements.append({"type":"mesh","name":name,"uuid":uid,"origin":[0,0,0],"vertices":points,"faces":faces})
        groups["Hanging fronds" if name.startswith("Curtain") else "Trunk and rooted boughs"].append(uid)
    tree=[{"name":name,"uuid":str(uuid.uuid5(uuid.NAMESPACE_URL,"yc/v6/willow/group/"+name)),
           "origin":[0,0,0],"children":children} for name,children in groups.items()]
    model={"meta":{"format_version":"4.10","model_format":"free","box_uv":False},"name":"Yongchang riverbank willow",
           "resolution":{"width":SIZE,"height":SIZE},"elements":elements,"outliner":tree,"textures":[]}
    (OUT/"willow-white.bbmodel").write_text(json.dumps(model,ensure_ascii=False,indent=2)+"\n",encoding="utf8")


def auditable_islands(form):
    ids=np.zeros((SIZE,SIZE),dtype=np.uint8)
    for face in form.uv:
        for i in range(1,len(face)-1):
            a,b,c=np.asarray([face[0],face[i],face[i+1]])
            ab,ac=b-a,c-a
            determinant=ab[0]*ac[1]-ab[1]*ac[0]
            if abs(determinant)<1e-8:
                raise ValueError("Collapsed UV triangle")
            yy,xx=np.mgrid[int(min(a[1],b[1],c[1])):int(max(a[1],b[1],c[1]))+1,
                           int(min(a[0],b[0],c[0])):int(max(a[0],b[0],c[0]))+1]
            dx,dy=xx+.5-a[0],yy+.5-a[1]
            t=(dx*ac[1]-dy*ac[0])/determinant
            s=(ab[0]*dy-ab[1]*dx)/determinant
            interior=(t>1e-5)&(s>1e-5)&(s+t<1-1e-5)
            ids[yy[interior],xx[interior]]+=1
    return ids


def main():
    white_only="--white-only" in sys.argv[sys.argv.index("--")+1:]
    low=list(forms(False))
    write_white(low)
    if white_only:
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    scene.cycles.samples=2
    scene.cycles.device="CPU"
    scene.render.threads_mode="FIXED"
    scene.render.threads=7

    highmat=bpy.data.materials.new("Willow painted sculpt")
    highmat.use_nodes=True
    paint=highmat.node_tree.nodes.new("ShaderNodeVertexColor")
    paint.layer_name="BakeColor"
    highmat.node_tree.links.new(paint.outputs["Color"],highmat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
    runtime=bpy.data.materials.new("Willow | bark and leaves")
    runtime.use_nodes=True
    nodes=runtime.node_tree.nodes
    links=runtime.node_tree.links
    color=bpy.data.images.new("Willow albedo",SIZE,SIZE,alpha=False)
    normal=bpy.data.images.new("Willow tangent normal",SIZE,SIZE,alpha=False)
    normal.colorspace_settings.name="Non-Color"
    diffuse=nodes.new("ShaderNodeTexImage");diffuse.image=color
    norm=nodes.new("ShaderNodeTexImage");norm.image=normal
    high={name:linked_form("Sculpt | "+name,form,True) for name,form in forms(True)}
    low_obj={name:linked_form(name,form,False) for name,form in low}

    seen=np.zeros((SIZE,SIZE),dtype=np.uint8)
    islands=[]
    for index,(name,form) in enumerate(low):
        hi,lo=high[name],low_obj[name]
        hi.data.materials.append(highmat)
        lo.data.materials.append(runtime)
        occupied=auditable_islands(form)
        seen+=occupied
        islands.append(occupied!=0)
        bpy.ops.object.select_all(action="DESELECT")
        hi.select_set(True)
        lo.select_set(True)
        bpy.context.view_layer.objects.active=lo
        leaf=name.startswith("Curtain")
        for kind,texture in (("DIFFUSE",diffuse),("NORMAL",norm)):
            nodes.active=texture
            opts={"type":kind,"use_selected_to_active":True,"normal_space":"TANGENT","margin":2,
                  "use_clear":index==0,"cage_extrusion":.032 if leaf else .022,
                  "max_ray_distance":.087 if leaf else .072}
            if kind=="DIFFUSE": opts["pass_filter"]={"COLOR"}
            assert bpy.ops.object.bake(**opts)=={"FINISHED"},name

    assert seen.max()==1,"overlapping low UV"
    # Validate projection before normal repair so filled pixels cannot hide a miss.
    def pixels(image):
        values=np.empty(SIZE*SIZE*4,dtype=np.float32)
        image.pixels.foreach_get(values)
        return values.reshape(SIZE,SIZE,4)
    mask=seen!=0
    albedo=pixels(color)
    initial_normal=pixels(normal)
    raw_albedo_miss=int(np.sum(mask&(albedo[:,:,:3].max(2)<.005)))
    for island in islands:
        valid=island&(albedo[:,:,:3].max(2)>=.005)
        misses=np.argwhere(island&~valid)
        for y,x in misses:
            rows=slice(max(0,y-3),min(SIZE,y+4))
            cols=slice(max(0,x-3),min(SIZE,x+4))
            neighbors=valid[rows,cols]
            assert neighbors.any(), (y,x,"unresolved bake island")
            albedo[y,x,:3]=albedo[rows,cols,:3][neighbors].mean(0)
    color.pixels.foreach_set(albedo.ravel())
    albedo_miss=int(np.sum(mask&(albedo[:,:,:3].max(2)<.005)))
    normal_miss=int(np.sum(mask&(initial_normal[:,:,:3].max(2)<.005)))
    if albedo_miss or normal_miss:
        print(f"Bake coverage: {albedo_miss=}, {normal_miss=}",flush=True)
    repair_tangent_samples(normal)
    reversed_texels=int(np.sum(mask&(pixels(normal)[:,:,2]<.5)))

    for img,filename in ((color,"willow-basecolor.png"),(normal,"willow-normal.png")):
        img.filepath_raw=str(OUT/filename)
        img.file_format="PNG"
        img.save()
        img.pack()
    shader=nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value=.88
    links.new(diffuse.outputs["Color"],shader.inputs["Base Color"])
    tangent=nodes.new("ShaderNodeNormalMap")
    tangent.inputs["Strength"].default_value=.67
    links.new(norm.outputs["Color"],tangent.inputs["Color"])
    links.new(tangent.outputs["Normal"],shader.inputs["Normal"])

    hiding=bpy.data.collections.new("High sculpt")
    final=bpy.data.collections.new("Textured game topology")
    scene.collection.children.link(hiding)
    scene.collection.children.link(final)
    bpy.ops.object.select_all(action="DESELECT")
    for collection,objects in ((hiding,high),(final,low_obj)):
        for item in objects.values():
            for old_collection in tuple(item.users_collection):
                old_collection.objects.unlink(item)
            collection.objects.link(item)
            if collection==hiding:
                item.hide_set(True)
                item.hide_render=True
            else:
                item.select_set(True)
    bpy.context.view_layer.objects.active=next(iter(low_obj.values()))
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"willow-high-low.blend"))

    for item in (*high.values(),*low_obj.values()):
        if item.name.startswith("Sculpt |"):
            continue
        assert item.select_get()
    bpy.ops.object.join()
    merged=bpy.context.object
    merged.name="Riverbank willow"
    bpy.ops.export_scene.gltf(filepath=str(OUT/"95-willow-tree-color.glb"),export_format="GLB",
                              use_selection=True,export_tangents=True,export_yup=True)
    points=np.array([tuple(v.co) for v in merged.data.vertices])
    profile={"atlas":[SIZE,SIZE],"uv_interior_texels":int(mask.sum()),"overlap_texels":int((seen>1).sum()),
             "albedo_projection_misses_before_fill":raw_albedo_miss,"albedo_uncovered_after_fill":albedo_miss,"normal_projection_misses":normal_miss,
             "reversed_normals_after_repair":reversed_texels,"sculpt_faces":sum(len(o.data.polygons) for o in high.values()),
             "low_triangles":len(merged.data.polygons),"editable_parts":len(low),"minimum":points.min(0).tolist(),
             "maximum":points.max(0).tolist()}
    (OUT/"willow-art-audit.json").write_text(json.dumps(profile,indent=2)+"\n",encoding="utf8")
    print(profile,flush=True)


if __name__=="__main__":
    main()
