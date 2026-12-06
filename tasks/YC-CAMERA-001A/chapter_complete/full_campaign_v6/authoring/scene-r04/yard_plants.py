"""Build separately editable bamboo and shrub props with Cycles high-to-low bakes."""
import argparse
import json
import math
import sys
import uuid
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lotus_model import Form, OUT, SIZE, blend, linked_form, repair_tangent_samples
from willow_model import auditable_islands, closed, spline

CULMS=(
    ((-.090,-.065),(-.16,-.13),2.27,.021),
    ((-.045,.046),(-.11,.24),2.64,.027),
    ((.005,-.057),(.09,-.16),2.51,.024),
    ((.066,.023),(.24,.10),2.12,.023),
    ((.045,.071),(.15,.28),1.77,.018),
    ((-.055,-.012),(-.29,.019),1.66,.018),
    ((.017,.032),(.055,.005),2.45,.022),
)
NODE_TIMES=(.16,.30,.43,.55,.67,.78,.88)
BAMBOO_BRANCHES=((0,.43),(0,.67),(0,.88),(1,.55),(1,.78),(1,.94),
                 (2,.43),(2,.67),(2,.88),(3,.30),(3,.55),(3,.78),
                 (4,.55),(4,.78),(5,.55),(5,.78),(6,.67),(6,.88),(1,.65),(2,.80))
BAMBOO_LEAF=((.101,.171,.052),(.365,.390,.114))
SHRUB_LEAF=((.100,.151,.042),(.313,.345,.089))
EARTH=((.132,.085,.044),(.238,.166,.086))
SPECS={}
PLANES=(
    (-.42,-.27,.25),(-.37,.13,.30),(-.16,.43,.262),(.10,.44,.244),
    (.46,.24,.25),(.52,-.07,.23),(.31,-.40,.28),(-.10,-.44,.247),
    (-.18,.047,.402),(.116,-.047,.435),
)


def wood_tile(i):
    return (3+i%9*56,341+i//9*41,52,38)


def leaf_tile(i):
    return (3+i%15*34,3+i//15*38,32,35)


def culm_spec(i,t):
    start,run,h,w=CULMS[i]
    z0=-.057
    x=start[0]+run[0]*t**1.55
    z=start[1]+run[1]*t**1.52
    high=z0+(h-z0)*t
    node=max(max(0,1-abs(t-j)/.013) for j in NODE_TIMES)
    radius=w*(1-.61*t)*(1+.31*node)
    return np.asarray((x,z,high)),radius,radius*.91


def paint_wood(form,levels,sides,kind,index):
    for j,(level,angle) in enumerate((t, math.tau*side/sides) for t in levels for side in range(sides)):
        if kind=="culm":
            band=max(max(0,1-abs(level-k)/.013) for k in NODE_TIMES)
            look=.37+.27*math.cos(angle+index*.74)+.22*math.sin(10*level+index)
            color=blend((.084,.133,.058),(.217,.273,.105),look)
            color=blend(color,(.385,.362,.157),min(.72,band*.75))
            color=blend(color,(.267,.181,.084),.47*max(0,1-level*5))
        elif kind=="branch":
            color=blend(EARTH[0],(.190,.253,.093),.19+.48*level+.12*math.sin(angle+.2))
        else:
            color=blend(*EARTH,.39+.22*math.cos(angle+2*level)+.12*math.sin(angle*6-index))
        form.colors[j]=color
    form.colors[-2]=form.colors[0]
    form.colors[-1]=form.colors[-3]


def make_tube(profile,levels,sides,index,detail,kind,guide):
    form=closed(profile,levels,sides,wood_tile(index),"bark",index,detail,guide)
    paint_wood(form,levels,sides,kind,index)
    return form


def culm(i,detail):
    levels=sorted(set((0.,1.,.05,.96,*(q for k in NODE_TIMES for q in (k-.010,k,k+.010)))))
    if detail:
        levels=sorted(set((*levels,*np.linspace(0,1,54))))
    return make_tube(lambda t:culm_spec(i,t),levels,18 if detail else 5,i,detail,"culm",np.asarray((1.,0.,0.)))


def branch(i,detail,bamboo):
    chart=i+(7 if bamboo else 1)
    if bamboo:
        host,t=BAMBOO_BRANCHES[i]
        root=culm_spec(host,t)[0]
        theta=i*2.398+.20*host
        length=(.28,.355,.322,.382,.27,.21)[i%6]*(1-.38*max(0,t-.76))
        a=np.array([math.cos(theta),math.sin(theta),0])
        tip=root+a*length+np.array([0.,0.,.045+.075*(i%3)/2])
        elbow=root+a*length*.37+np.array([0.,0.,.072])
        bend=tip-a*length*.24+np.array([0.,0.,.035])
        coords=(root,elbow,bend,tip)
        sizes=(.010,.008,.005,.0024)
    else:
        x,z,y=PLANES[i]
        theta=math.atan2(z,x)+.11
        a=np.array([math.cos(theta),math.sin(theta),0])
        root=np.array([0.,0.,.030 if i<8 else .063])
        tip=np.array([x,z,y])
        coords=(root,root*.65+tip*.35+np.array([0.,-.018,.065]),
                root*.22+tip*.78+np.array([.019,0.,-.027]),tip)
        sizes=(.026,.020,.012,.004)
    strokes=[(*p,r) for p,r in zip(coords,sizes)]
    def profile(t):
        m=spline(strokes,t)
        return m[:3],max(m[3],.0016),max(m[3]*.82,.0016)
    count=20 if detail else 5
    levels=np.linspace(0,1,count)
    centers=np.array([profile(t)[0] for t in levels])
    f=make_tube(profile,levels,16 if detail else 5,chart,detail,
                "branch" if bamboo else "wood",np.array((-a[1],a[0],0.)))
    def leaf_socket(t):
        # Match the meshed branch centerline between rings, including at its sharp bends.
        return np.array([np.interp(t,levels,centers[:,k]) for k in range(3)])
    return f,leaf_socket,theta


def base_shrub(detail):
    stem=((-0.027,-.013,-.055,.070),(-.004,.007,.008,.058),(.006,.004,.056,.049),
          (.002,-.019,.102,.037),(.011,-.011,.14,.021))
    def profile(t):
        x,z,y,r=spline(stem,t)
        return np.array((x,z,y)),r,r*.84
    return make_tube(profile,np.linspace(0,1,22 if detail else 8),16 if detail else 7,0,detail,"wood",np.array((1.,0.,0.)))


def leaf(origin, heading, length, width, arch, index, detail, bamboo, dry=False):
    def point(t,lift,side):
        wave=max(0,math.sin(math.pi*t))**(.78 if bamboo else .62)
        curve=length*(.76*t+.24*t*t)
        pitch=arch*math.sin(math.pi*t)-length*(.23 if bamboo else .095)*t**1.35
        if bamboo and not dry:
            pitch+=side*width*wave*(.71 if index%2 else -.62)
        lateral=width*wave*side
        v=origin+tangent*curve+across*lateral
        v[2]+=pitch+(.012 if bamboo else .008)*wave*(1-abs(side))+lift
        ribs=(.72+.28*math.cos(20*t+3*side))*max(0,1-abs(side)) if detail else 0
        if detail:
            v[2]+=.0012*wave*math.sin(35*t+7*side)
        amount=.49+.21*t+.12*math.sin(index*.88)+.14*ribs-.20*(lift<0)
        color=blend(*(EARTH if dry else BAMBOO_LEAF if bamboo else SHRUB_LEAF),amount)
        return v,color

    tangent=np.array([math.cos(heading),math.sin(heading),0.])
    across=np.array([-tangent[1],tangent[0],0.])
    f=Form()
    tx,ty,tw,th=leaf_tile(index)
    samples=((.28,.64) if index%4==0 else (.47,)) if bamboo else ((.24,.55,.81) if index%4==0 else (.31,.66))
    if detail:
        samples=tuple(np.linspace(.055,.945,16))
    sides=(-1.,0.,1.) if not detail else tuple(np.linspace(-1,1,7))
    def uv(t,s,back):
        half=tw/2
        across_uv=half if back else 0
        return tx+across_uv+half*.5+(half*.5-2.5)*s*max(0,math.sin(math.pi*t))**.65,ty+2+(th-4)*t
    thickness=.0045 if bamboo else .006
    for back in (False,True):
        lift=-thickness if back else 0.
        start=f.point(*point(0,lift,0));stop=f.point(*point(1,lift,0))
        rr=[[f.point(*point(t,lift,k)) for k in sides] for t in samples]
        for j,(l,r) in enumerate(zip(sides,sides[1:])):
            triangles=[((start,rr[0][j],rr[0][j+1]),(uv(0,0,back),uv(samples[0],l,back),uv(samples[0],r,back)))]
            for k in range(1,len(rr)):
                a,b=samples[k-1],samples[k]
                triangles.append(((rr[k-1][j],rr[k][j],rr[k][j+1],rr[k-1][j+1]),(uv(a,l,back),uv(b,l,back),uv(b,r,back),uv(a,r,back))))
            triangles.append(((rr[-1][j],stop,rr[-1][j+1]),(uv(samples[-1],l,back),uv(1,0,back),uv(samples[-1],r,back))))
            for ids,coords in triangles:
                f.face(ids[::-1] if back else ids,coords[::-1] if back else coords)
        rib=([start,*[r[0] for r in rr],stop],[start,*[r[-1] for r in rr],stop])
        if not back:
            upper=rib
        else:
            lower=rib
    segments=len(samples)+1
    for side in range(2):
        a,b=upper[side],lower[side]
        for i in range(segments):
            # Two tiny side strips use the gap separating the upper and lower UV charts.
            l=tx+tw*.5+(side-.5)*1.10
            length=(th-5)/segments
            coords=((l-.26,ty+2+i*length),(l-.26,ty+2+(i+1)*length),
                    (l+.26,ty+2+(i+1)*length),(l+.26,ty+2+i*length))
            poly=(a[i],a[i+1],b[i+1],b[i])
            f.face(poly if side==1 else poly[::-1],coords if side==1 else coords[::-1])
    return f


def forms(bamboo,detail):
    if bamboo:
        for i in range(len(CULMS)):
            yield f"Culm {i+1:02}",culm(i,detail)
        size=len(BAMBOO_BRANCHES)
    else:
        yield "Root collar",base_shrub(detail)
        size=len(PLANES)
    used=0
    for i in range(size):
        wood,socket,yaw=branch(i,detail,bamboo)
        yield f"Branch {i+1:02}",wood
        levels=(.39,.53,.67,.78,.90,.981) if bamboo else (.28,.43,.60,.74,.88,.98,.995)
        for k,t in enumerate(levels):
            start=socket(t)
            flip=1 if k%2==0 else -1
            direction=yaw+flip*((1.03-.45*t) if bamboo else (1.45-.79*t))
            tone=.84+.16*math.sin(2.25*i+k*.81)
            if bamboo:
                length=(.186+.118*(1-t))*tone
                width=(.045+.035*(1-t))*tone
                raise_=.045+.017*math.cos(i*.90+k)
            else:
                length=(.198+.080*(1-t))*tone
                width=(.061+.011*(1-t))*tone
                raise_=.044+.017*math.sin(i+k*1.21)
            yield f"Branch {i+1:02} leaf {k+1:02}",leaf(start,direction,length,width,raise_,used,detail,bamboo)
            used+=1
    if bamboo:
        for i in range(5):
            origin=culm_spec(i,.046+.012*i)[0]
            yield f"Dry node sheath {i+1}",leaf(origin,.42+i*2.398,.11+.015*(i%2),.029,
                                                 .061,used+i,detail,True,dry=True)


def measured_fit(items,definition):
    stack=np.array([point for _,m in items for point in m.points])
    lo,hi=stack.min(0),stack.max(0)
    # Match the original footprint and crown height, and carry roots below the old datum.
    origin=np.asarray(definition["bound_min"])
    extent=np.asarray(definition["bound_max"])-origin
    scale=extent/(hi-lo)
    for _,mesh in items:
        mesh.points[:]=[tuple((np.array(p)-lo)*scale+origin) for p in mesh.points]
    return lo,scale,origin


def transform(items,fit):
    lo,scale,origin=fit
    for _,m in items:
        m.points[:]=[tuple((np.array(p)-lo)*scale+origin) for p in m.points]
    return items


def export_white(assets,name):
    parts=[]
    for title,shape in assets:
        uid=str(uuid.uuid5(uuid.NAMESPACE_URL,f"yc/{name}/{title}"))
        keys=[f"v{i:03}" for i in range(len(shape.points))]
        ps=dict(zip(keys,([round(x*18,5),round(y*18,5),round(-z*18,5)] for x,z,y in shape.points)))
        entries={}
        for k,(q,uv) in enumerate(zip(shape.faces,shape.uv)):
            ids=[keys[i] for i in q]
            entries[f"f{k:03}"]={"vertices":ids,"uv":dict(zip(ids,uv))}
        parts.append({"type":"mesh","name":title,"uuid":uid,"origin":[0,0,0],"vertices":ps,"faces":entries})
    model={"meta":{"format_version":"4.10","model_format":"free","box_uv":False},"name":name,
           "resolution":{"width":512,"height":512},"elements":parts,"outliner":[m["uuid"] for m in parts],"textures":[]}
    path=OUT/f"{name}-white.bbmodel"
    path.write_text(json.dumps(model,separators=(",",":"),ensure_ascii=False)+"\n",encoding="utf8")


def main():
    from broadleaf_model import material_setup, build_objects, write_library
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument("path",type=Path)
    args.add_argument("asset",choices=["bamboo","shrub"])
    args.add_argument("survey",type=Path)
    args.add_argument("--white-only",action="store_true")
    opt=args.parse_args(sys.argv[sys.argv.index("--")+1:])
    assert opt.path.resolve()==OUT
    name=opt.asset
    config=json.loads(opt.survey.read_bytes())[name]
    low=list(forms(name=="bamboo",False))
    mapping=measured_fit(low,config)
    export_white(low,name)
    if opt.white_only:
        return
    high=transform(list(forms(name=="bamboo",True)),mapping)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    scene.cycles.samples=2
    scene.render.threads_mode="FIXED";scene.render.threads=7
    paint,material,albedo,norm=material_setup()
    material.name="Old riverside " + name
    pigment=build_objects([high],paint,True,"Sculpt_")[0]
    fine=build_objects([low],material,False,"Retopo_")[0]
    raster=np.zeros((SIZE,SIZE),dtype=np.uint8)
    occupancy=[]
    total_high=sum(len(o.data.polygons) for o in pigment.values())
    for i,(key,form) in enumerate(low):
        hi,lo=pigment[key],fine[key]
        pix=auditable_islands(form)
        raster+=pix
        occupancy.append(pix!=0)
        bpy.ops.object.select_all(action="DESELECT")
        hi.select_set(True);lo.select_set(True)
        bpy.context.view_layer.objects.active=lo
        for kind,image in (("DIFFUSE",albedo),("NORMAL",norm)):
            material.node_tree.nodes.active=image
            values={"type":kind,"cage_extrusion":.032,"max_ray_distance":.067,"use_selected_to_active":True,
                    "normal_space":"TANGENT","margin":1,"use_clear":i==0}
            if kind=="DIFFUSE":
                values["pass_filter"]={"COLOR"}
            assert bpy.ops.object.bake(**values)=={"FINISHED"},key
    assert raster.max()==1
    def rgba(item):
        values=np.empty(SIZE*SIZE*4,dtype=np.float32)
        item.pixels.foreach_get(values)
        return values.reshape(SIZE,SIZE,4)
    diffuse=rgba(albedo.image)
    patched=0
    for region in occupancy:
        valid=region&(diffuse[:,:,:3].max(2)>.005)
        for y,x in np.argwhere(region&~valid):
            sy,sx=slice(max(0,y-3),min(SIZE,y+4)),slice(max(0,x-3),min(SIZE,x+4))
            same=valid[sy,sx]
            if same.any():
                diffuse[y,x,:3]=diffuse[sy,sx,:3][same].mean(0)
            else:
                neighbors=np.argwhere(valid)
                if not len(neighbors):
                    raise ValueError((x,y,"albedo piece did not project"))
                distance=np.sum((neighbors-np.array([y,x]))**2,axis=1)
                nearest=neighbors[np.argsort(distance)[:3]]
                diffuse[y,x,:3]=diffuse[nearest[:,0],nearest[:,1],:3].mean(0)
            patched+=1
    albedo.image.pixels.foreach_set(diffuse.ravel())
    check_normal=int(np.sum((raster>0)&(rgba(norm.image)[:,:,:3].max(2)<.005)))
    recovered=int(repair_tangent_samples(norm.image))
    for tex,suffix in ((albedo,"basecolor"),(norm,"normal")):
        tex.image.filepath_raw=str(OUT/f"{name}-{suffix}.png")
        tex.image.file_format="PNG";tex.image.save();tex.image.pack()
    nodes=material.node_tree.nodes
    links=material.node_tree.links
    sh=nodes.get("Principled BSDF")
    sh.inputs["Roughness"].default_value=.86 if name=="bamboo" else .89
    links.new(albedo.outputs["Color"],sh.inputs["Base Color"])
    n=nodes.new("ShaderNodeNormalMap")
    n.inputs["Strength"].default_value=.55
    links.new(norm.outputs["Color"],n.inputs["Color"]);links.new(n.outputs["Normal"],sh.inputs["Normal"])
    for o in pigment.values():
        o.hide_set(True)
        o.hide_render=True
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/f"{name}-high-low.blend"))
    # The general library writer uses the first object as the merge root.
    first=next(iter(fine.keys()))
    fine["trunk"]=fine.pop(first)
    counts=write_library([fine],config["filename"])
    stats={"editable_parts":len(low),"high_faces":total_high,"low_triangles":counts[0],
           "atlas":SIZE,"interior":int((raster>0).sum()),"overlapping":0,"albedo_fill":patched,
           "albedo_empty":int(np.sum((raster>0)&(diffuse[:,:,:3].max(2)<.005))),
           "normal_empty":check_normal,"tangent_repair":recovered}
    (OUT/f"{name}-mesh-audit.json").write_text(json.dumps(stats,indent=2)+"\n",encoding="utf8")
    print(name,stats,flush=True)


if __name__=="__main__":
    main()
