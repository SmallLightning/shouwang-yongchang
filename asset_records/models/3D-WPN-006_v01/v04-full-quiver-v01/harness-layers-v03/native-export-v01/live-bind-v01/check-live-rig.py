"""Verify Dora's living rig against the independently evaluated native export."""
from pathlib import Path
import hashlib
import json
import math
import runpy
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

RIG=Path("asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/build-equipment-follow.py")
LOOK=Path("asset_records/models/3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py")
CONTROLS=np.asarray(((0,0,0),(.11,.02,-.04),(0,.12,-.05)))

def verify(repo,fixture,source,out):
    iface=runpy.run_path(str(repo/RIG))["fixture"]
    Model=runpy.run_path(str(repo/LOOK))["Model"]
    imported=object.__new__(Model)
    imported.doc,imported.data=iface.read_glb(source)
    imported.nodes=imported.doc["nodes"]
    imported.ids={n["name"]:i for i,n in enumerate(imported.nodes)}
    imported.parents={c:i for i,n in enumerate(imported.nodes) for c in n.get("children",[])}
    proven=json.loads((fixture/"PARTS_PROVENANCE.json").read_bytes())
    h=lambda b:hashlib.sha256(b).hexdigest()
    assert h(source.read_bytes())==proven["native_reference_sha256"]
    assert h((fixture/"reference-complete.glb").read_bytes())==proven["native_reference_sha256"]
    assert h((fixture/"live-tracks.lua").read_bytes())==proven["tracks_sha256"]
    for role,meta in proven["parts"].items():
        assert h((fixture/meta["file"]).read_bytes())==meta["sha256"]

    records={}
    frames={}
    points={}
    starts=[]
    version=None
    for line in (out/"DORA_LIVE.txt").read_text(encoding="utf-8-sig").splitlines():
        if "[LIVE] " not in line:
            continue
        tag,*items=line.split("[LIVE] ",1)[1].split()
        if tag=="VERSION":
            version=items[0]
        elif tag=="START":
            name,serial=items
            starts.append((name,int(serial)))
        elif tag=="POSE":
            key,clip,t,view,mask,serial,a,x,y,z,paused=items
            records[key]={"clip":clip,"time":float(t),"view":view,"mask":int(mask),"serial":int(serial),
                          "yaw":float(a),"position":list(map(float,(x,y,z))),"paused":paused=="true"}
        elif tag=="POINT":
            key,bone,n,*xyz=items
            points.setdefault(key,{}).setdefault(bone,{})[int(n)]=list(map(float,xyz))
        elif tag=="FRAME":
            key,t,engine_time,size=items
            assert size=="1280x720"
            path=out/"frames"/(key+".png")
            frames[key]={"callback_time":float(t),"capture_clock":float(engine_time),
                         "sha256":h(path.read_bytes())}
    assert version and len(records)==15 and records.keys()==points.keys()==frames.keys()
    assert starts==[("Idle",1),("Walk",2),("CrossArms",3),("TurnHead",4)]
    assert {k:records[k]["mask"] for k in ("ONE_REAR","EMPTY_REAR","RESTORE_REAR")}=={"ONE_REAR":27,"EMPTY_REAR":0,"RESTORE_REAR":31}
    walking=[k for k in records if k.startswith("WALK_")]
    assert len(walking)==4 and [records[k]["mask"] for k in walking]==[31,27,0,31]
    turning=[k for k in records if k.startswith("TURN_")]
    assert len(turning)==3 and records["TURN_END"]["yaw"]==105
    for collection,serial in ((walking,2),(turning,4)):
        for k in collection:
            assert records[k]["serial"]==serial and not records[k]["paused"]
            assert frames[k]["callback_time"]>records[k]["time"],k
        for a,b in zip(collection,collection[1:]):
            assert records[b]["time"]>frames[a]["callback_time"],(a,b)

    max_error=0.0
    frame_error={}
    for key,record in records.items():
        world=imported.world(imported.curves(record["clip"]),record["time"])
        angle=math.radians(record["yaw"])
        c,s=math.cos(angle),math.sin(angle)
        yaw=np.asarray(((c,0,s),(0,1,0),(-s,0,c)))
        offset=np.asarray(record["position"])
        checks={}
        for bone,measured in points[key].items():
            mat=world[imported.ids[bone]]
            exact=(CONTROLS@mat[:3,:3].T+mat[:3,3])@yaw.T+offset
            error=float(np.max(np.linalg.norm(exact-np.asarray([measured[n] for n in (1,2,3)]),axis=1)))
            checks[bone]=error
            max_error=max(max_error,error)
        assert len(checks)==2
        frame_error[key]=checks
    assert max_error<.0002,max_error

    images={key:Image.open(out/"frames"/(key+".png")).convert("RGB") for key in frames}
    def compare(a,b):
        assert records[a]["paused"] and records[a]["time"]==records[b]["time"]
        x=np.asarray(images[a],dtype=np.int16)
        y=np.asarray(images[b],dtype=np.int16)
        diff=np.max(np.abs(x-y),axis=2)
        iy,ix=np.where(diff>0)
        return {"changing_pixels":len(ix),"bbox":[int(ix.min()),int(iy.min()),int(ix.max()),int(iy.max())] if len(ix) else [],
                "peak_rgb_component":int(diff.max())}
    comparisons={a+" -> "+b:compare(a,b) for a,b in (
        ("REF_FRONT","LIVE_FRONT"),("REF_REAR","LIVE_REAR"),("LIVE_REAR","ONE_REAR"),
        ("LIVE_REAR","EMPTY_REAR"),("LIVE_REAR","RESTORE_REAR"))}
    assert comparisons["LIVE_REAR -> RESTORE_REAR"]["changing_pixels"]==0
    assert comparisons["LIVE_REAR -> ONE_REAR"]["changing_pixels"]>0
    assert comparisons["LIVE_REAR -> EMPTY_REAR"]["changing_pixels"]>0
    pixels={"engine":version,"actor_play_calls":starts,"pose":records,"frames":frames,
            "compared_world_controls":sum(len(row)*len(CONTROLS) for row in points.values()),
            "max_world_point_distance":max_error,"max_distance_by_frame":frame_error,
            "same_pose_image_compare":comparisons}
    (out/"LIVE_RESULTS.json").write_text(json.dumps(pixels,indent=2)+"\n",encoding="UTF-8")

    sheet=Image.new("RGB",(1360,922),"#f4eee4")
    d=ImageDraw.Draw(sheet)
    font=lambda n:ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",n)
    ink="#282019"
    d.text((25,17),"Dora · 单角色实例的箭槽切换与随动",font=font(32),fill=ink)
    d.text((26,61),"上排同姿切换，下排为播放中的步行和整身转向实拍",font=font(21),fill="#614b30")
    panels=(("LIVE_REAR","五箭 · 同姿"),("ONE_REAR","移除第 3 支 · 同姿"),("EMPTY_REAR","空囊 · 同姿"),("RESTORE_REAR","恢复五箭 · 同姿"),
            ("WALK_ONE","连续步行 · 四箭"),("WALK_EMPTY","连续步行 · 空囊"),("TURN_START","转向中 · 满囊"),("TURN_END","转至 105° · 满囊"))
    for i,(key,title) in enumerate(panels):
        x=13+(i%4)*337
        y=104+(i//4)*392
        d.text((x+8,y),title,font=font(21),fill=ink)
        tile=images[key].crop((414,31,855,705))
        tile.thumbnail((318,350),Image.Resampling.LANCZOS)
        sheet.paste(tile,(x+(319-tile.width)//2,y+31))
    sheet.save(out/"LIVE_RIG_COMPARE.png")
    print(json.dumps({"controls":pixels["compared_world_controls"],"max_error":max_error,"pixels":comparisons,
                      "walk":[(k,records[k]["time"],frames[k]["callback_time"]) for k in walking],
                      "turn":[(k,records[k]["time"],records[k]["yaw"]) for k in turning]},indent=2))

if __name__=="__main__":
    verify(*map(Path,sys.argv[1:]))
