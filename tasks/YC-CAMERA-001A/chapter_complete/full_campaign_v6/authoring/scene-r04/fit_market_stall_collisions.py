"""Align only the registered market stall post footprints to their rendered footings."""

import argparse
import json
from pathlib import Path
import re

import numpy as np

from build_market_stall_frames import STRUCTURES
from build_north_residence_walls import paths, source_triangles, transform


def ring_limits(ring):
    arr=np.array(ring)
    return arr.min(axis=0),arr.max(axis=0)


def fitted_footprints(root, original, name):
    anchor,rot=transform(name,STRUCTURES)
    feet=[]
    for path in paths(name).values():
        xyz=source_triangles(root/path)@rot+anchor
        feet.append((xyz.min((0,1))[[0,2]],xyz.max((0,1))[[0,2]]))
    swapped=[]
    used=set()
    for polygon in original["coordinates"]:
        [ring]=polygon
        low,high=ring_limits(ring)
        center=(low+high)/2
        distances=[np.linalg.norm(center-(lo+hi)/2) for lo,hi in feet]
        index=int(np.argmin(distances))
        assert index not in used and distances[index]<.6,(name,ring,distances)
        used.add(index)
        lo,hi=feet[index]
        fitted=np.where(np.asarray(ring)<center,lo,hi).round(5).tolist()
        swapped.append((ring,fitted))
    assert len(used)==4
    return swapped


def lua_ring(ring):
    return "{"+",".join("{%.6f,%.6f}"%(x,z) for x,z in ring)+"}"


def edit_planar(text,changes):
    for pairs in changes.values():
        for before,after in pairs:
            old=lua_ring(before)
            assert text.count(old)==1,old
            text=text.replace(old,lua_ring(after),1)
    return text


def edit_native(text,changes):
    for name,footprints in changes.items():
        replacement={}
        for before,after in footprints:
            low,high=ring_limits(before)
            new_low,new_high=ring_limits(after)
            replacement[tuple(np.round((low+high)/2,5))]=(new_low,new_high)
        pattern=r'\{"'+re.escape(name)+r'",([^}\r\n]+)\}'
        def replace(match):
            x,y,z,w,h,d=map(float,match.group(1).split(","))
            assert abs(w-.12)<1e-6 and abs(d-.12)<1e-6
            low,high=replacement.pop((round(x,5),round(z,5)))
            cx,cz=(low+high)/2
            width,depth=high-low
            return '{"'+name+'",'+",".join(format(v,".8g") for v in (cx,y,cz,width,h,depth))+"}"
        text,count=re.subn(pattern,replace,text)
        assert count==4 and not replacement
    return text


def edit_contract(text,document,changes):
    decoder=json.JSONDecoder()
    edits=[]
    for row in document["structures"]:
        name=row["id"]
        if name not in changes:
            continue
        old=row["collisionH"]
        positions=[]
        for item in re.finditer(r'"collisionH"\s*:\s*',text):
            value,end=decoder.raw_decode(text,item.end())
            if value==old:
                positions.append((item.end(),end))
        [(a,b)]=positions
        new=dict(old,coordinates=[[after] for _,after in changes[name]])
        row["collisionH"]=new
        indent=re.match(r"\s*",text[text.rfind("\n",0,a)+1:]).group(0)
        content=json.dumps(new,ensure_ascii=False,indent=2)
        edits.append((a,b,content.replace("\n","\n"+indent)))
    for a,b,content in sorted(edits,reverse=True):
        text=text[:a]+content+text[b:]
    assert json.loads(text)==document
    return text


def build(root):
    baseline=root/"before-assets"
    target=root/"candidate-assets"
    source=(baseline/"MAP007.json").read_text(encoding="utf8")
    document=json.loads(source)
    changes={row["id"]:fitted_footprints(target,row["collisionH"],row["id"])
             for row in document["structures"] if row["id"] in STRUCTURES}
    inputs={"village_data.lua":edit_planar,"solids3d.lua":edit_native}
    for filename,edit in inputs.items():
        content=(baseline/filename).read_text(encoding="utf8")
        (target/filename).write_text(edit(content,changes),encoding="utf8",newline="\n")
    contract=edit_contract(source,document,changes)
    (target/"MAP007.json").write_text(contract,encoding="utf8",newline="\n")
    (root/"collision-fit.json").write_text(json.dumps(changes,indent=2)+"\n",encoding="utf8")
    print("Aligned",sum(len(pairs) for pairs in changes.values()),"stall post footprints")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review",type=Path,required=True)
    build(parser.parse_args().review.resolve())
