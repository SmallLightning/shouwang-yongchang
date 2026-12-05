"""Build a chamfered linen knot using the existing attachment and atlas."""
from pathlib import Path
import argparse,json,math
from hashlib import sha256

parser=argparse.ArgumentParser()
parser.add_argument("neutral",type=Path)
parser.add_argument("peak",type=Path)
parser.add_argument("out_neutral",type=Path)
parser.add_argument("out_peak",type=Path)
parser.add_argument("record",type=Path)
parser.add_argument("--size",choices=("fitted","strong","lowered"),default="fitted")
parser.add_argument("--fitted-profile",type=Path)
args=parser.parse_args()
profiles={
    "fitted":[(-2.01,.62,.53,15.55,.045),(-2.60,.765,.645,15.48,.088),(-2.79,.685,.567,15.49,.074)],
    "lowered":[(-2.01,.59,.36,15.377,.045),(-2.59,.676,.548,15.215,.080),(-2.82,.642,.514,15.232,.067)],
    "strong":[(-2.01,.62,.53,15.55,.045),(-2.63,.83,.70,15.46,.095),(-2.88,.735,.61,15.47,.075)],
}
profile=[[*line,0.0] for line in profiles[args.size]]
if args.fitted_profile:
    profile=json.loads(args.fitted_profile.read_bytes())["selected_sections"]
name="front fabric knot"

def octagon(w,h,c):
    return [(-w+c,-h),(w-c,-h),(w,-h+c),(w,h-c),(w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c)]

def make(doc):
    labels={v["name"]:i for i,v in enumerate(doc["elements"])}
    raw=doc["elements"][labels[name]]
    assert raw["type"]=="cube"
    origin=raw["origin"]
    knot={"name":name,"uuid":raw["uuid"],"origin":origin,"rotation":[0,0,0],
          "type":"mesh","color":raw.get("color",0),"export":True,"visibility":True,
          "render_order":"default","vertices":{},"faces":{}}
    src=raw["faces"]
    fields=knot["vertices"]
    for i,(z,w,h,y,bevel,offset) in enumerate(profile):
        for j,(x,dy) in enumerate(octagon(w,h,bevel)):
            # This pre-existing off-center anchor is shared by the two cloth tabs.
            fields[f"ring-{i}-{j}"]=[round(x+offset,6),round(y+dy-origin[1],6),round(z-origin[2],6)]
    def triangle(tag,names,face):
        x,y,U,V=src[face]["uv"]
        # Reuse the six atlas swatches of the linen knot without editing the atlas.
        corners=[(x+.6,y+.6),(U-.6,y+.6),(U-.6,V-.6)]
        knot["faces"][tag]={"vertices":names,"uv":dict(zip(names,[list(v) for v in corners],strict=True)),"texture":src[face]["texture"]}
    fields["cap-back"]=[profile[0][5],round(profile[0][3]-origin[1],6),round(profile[0][0]-origin[2],6)]
    fields["cap-front"]=[profile[-1][5],round(profile[-1][3]-origin[1],6),round(profile[-1][0]-origin[2],6)]
    for j in range(8):
        k=(j+1)%8
        triangle(f"back-{j}",["cap-back",f"ring-0-{j}",f"ring-0-{k}"],"south")
        triangle(f"front-{j}",["cap-front",f"ring-2-{k}",f"ring-2-{j}"],"north")
    bands=("down","east","east","up","up","up","west","down")
    for i in range(2):
        for j,face in enumerate(bands):
            k=(j+1)%8
            va,vb,vc,vd=(f"ring-{layer}-{side}" for layer,side in ((i,j),(i+1,j),(i+1,k),(i,k)))
            triangle(f"side-{i}-{j}-a",[va,vb,vc],face)
            triangle(f"side-{i}-{j}-b",[va,vc,vd],face)
    doc["elements"][labels[name]]=knot
    return raw,knot

out={}
for source,dst in ((args.neutral,args.out_neutral),(args.peak,args.out_peak)):
    doc=json.loads(source.read_bytes())
    old,new=make(doc)
    dst.write_text(json.dumps(doc,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    out[dst.name]={"sha256":sha256(dst.read_bytes()).hexdigest(),"previous_type":old["type"],"source":source.name}
args.record.write_text(json.dumps({"mesh_name":name,"control_sections":profile,"anchor":old["origin"],
    "vertices":len(new["vertices"]),"triangles":len(new["faces"]),"sources":out},indent=2)+"\n",encoding="utf-8")

