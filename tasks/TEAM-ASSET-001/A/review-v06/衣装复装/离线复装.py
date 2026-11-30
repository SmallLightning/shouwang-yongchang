
"""Rebuild an outfit review candidate with the bundled, variant-fitted R1 tools."""
import argparse
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("tag",choices=("003","004","004map"))
parser.add_argument("output",type=Path,help="A new directory for the assembled BBMODEL, atlas and packing list.")
args=parser.parse_args()
root=Path(__file__).resolve().parent
variant_paths = {'003': '../../../../../asset_records/models/3D-NPC-003_v03/variants/uncle', '004': '../../../../../asset_records/models/3D-NPC-004_v02/variants/rolled_map', '004map': '../../../../../asset_records/models/3D-NPC-004_v02/variants/spread_map'}
src = (root / variant_paths[args.tag]).resolve()
assert not args.output.exists(),"Use a new output directory"
read=lambda p:json.loads(p.read_bytes())
def write(p,m):
    p.write_text(json.dumps(m,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf8")
new_module=next((src/"modules").glob("*/2"))
descriptor=read(new_module/"module.json")
selected=read(src/"packing.json")["inputs"]
checked=read(src/"model.bbmodel")
with tempfile.TemporaryDirectory(prefix="yongchang-r1-outfit-") as tmp:
    work=Path(tmp)
    for f in ("templates","tools","modules"):
        shutil.copytree(src/"R1离线复装"/f,work/f)
    editable=read(new_module/"model.bbmodel")
    masks={e["uuid"]:{k:v for k,v in e["faces"].items() if v["texture"] is None} for e in editable["elements"]}
    for e in editable["elements"]:
        e["faces"]={k:v for k,v in e["faces"].items() if v["texture"] is not None}
    write(work/"modules"/descriptor["id"]/"2"/"model.bbmodel",editable)
    subprocess.run([sys.executable,"-B",str(work/"tools/lint.py")],check=True)
    subprocess.run([sys.executable,"-B",str(work/"tools/build.py"),"--name",args.tag,"--modules",*selected],check=True)
    built=work/"assembled"/args.tag
    final=read(built/"model.bbmodel")
    for e in final["elements"]:
        e["faces"].update(masks.get(e["uuid"],{}))
    final["animations"]=copy.deepcopy(checked["animations"])
    assert final==checked
    write(built/"model.bbmodel",final)
    shutil.copytree(built,args.output)
print("R1 assembly, restored face slots and approved animation data match",src/"model.bbmodel")
