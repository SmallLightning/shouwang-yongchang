"""Collect reproducible asset snapshots and exact V6 scene bindings."""
from collections import defaultdict
from hashlib import sha256
import csv
import json
from pathlib import Path
import re
import shutil
import struct
import sys

GAME = Path(__file__).resolve().parents[1]
PROJECT = GAME.parents[3]
MODELS = PROJECT / "asset_records/models"

GROUPS = {
    "arch": set("DET SHR FRT FUR RES WAT HAL TER ROD".split()),
    "life": set("NPC VEG TOL DAY TRN ENG CUL CON PRD LIF COM STG VMD".split()),
}
# Component bundles use these documented complete or principal pieces.
PRINCIPAL = {
    "FUR-001": "table-96x45x70/table-96x45x70.glb",
    "FUR-003": "bed-90x40x135/bed-90x40x135.glb",
    "FUR-004": "wardrobe-68x117x41/wardrobe-68x117x41.glb",
    "NPC-004": "variants/rolled_map/character.glb",
    "NPC-011": "variants/elder_man/character.glb",
    "NPC-012": "variants/bag/character.glb",
    "NPC-014": "variants/field/character.glb",
    "DAY-001": "bucket/bucket.glb",
    "DAY-002": "jar/jar.glb",
    "DAY-005": "pot/pot.glb",
    "DAY-006": "sack-full/sack-full.glb",
    "DAY-007": "grainbin/grainbin.glb",
    "ENG-006": "assembly/shield_damaged.glb",
}
EXTRA = {
    "arch": {
        "DET-009-panel": "3D-DET-009_v02/modules/screen_panel.glb",
        "FRT-008-frame": "3D-FRT-008_v01/modules/support_frame.glb",
        "HAL-002-wall-corner": "3D-HAL-002_v01/modules/court_wall_corner.glb",
    },
    "life": {
        "LIF-003-masonry": "3D-LIF-003_v01/modules/well_masonry_and_inner_wall.glb",
        "NPC-011-elder-woman": "3D-NPC-011_v03/variants/elder_woman/character.glb",
        "ENG-007-fragments": "3D-ENG-007_v01/modules/restricted_fragments.glb",
    },
}
REFERENCE_ONLY = {
    "SHR-003": "character assembly test for hand shape library",
    "VMD-008": "attachment markers and fit fixtures, no independent scene model",
}
FURNISH = {
    "FUR-001": {"north-court-home-01-guest-table": "table-101x45x68/table-101x45x68.glb",
                "north-house-01-table": "table-96x45x70/table-96x45x70.glb",
                "south-house-01-table": "table-96x45x70/table-96x45x70.glb"},
    "FUR-002": {f"{h}-stool-{s}": "main/model.glb" for h in ("north-house-01","south-house-01")
                for s in ("west","east")},
    "FUR-003": {"north-court-home-01-bed": "bed-87x39x138/bed-87x39x138.glb",
                "north-house-01-bed": "bed-90x40x135/bed-90x40x135.glb",
                "south-house-01-bed": "bed-90x40x135/bed-90x40x135.glb"},
    "FUR-004": {f"{h}-{f}": name for h in ("north-house-01","south-house-01") for f,name in
                (("wardrobe","wardrobe-68x117x41/wardrobe-68x117x41.glb"),
                 ("storage","storage-54x94x42/storage-54x94x42.glb"))},
    "FUR-008": {f"{h}-cookstove":"stove/stove.glb" for h in ("north-house-01","south-house-01")},
}

def documented(path):
    return not any(x in path.stem.lower() for x in ("gray","grey","fixture","preview","draft"))


def glb_info(path):
    with path.open("rb") as stream:
        head=stream.read(20)
        if len(head)!=20 or head[:4]!=b"glTF":
            return None
        chunk=struct.unpack_from("<I",head,12)[0]
        doc=json.loads(stream.read(chunk))
    return doc if doc.get("meshes") and doc.get("images") else None


def select(asset,roots):
    for root in roots:
        preferred=PRINCIPAL.get(asset[3:])
        files=sorted(root.rglob("*.glb"))
        files=[p for p in files if documented(p) and not any(part in ("camera","dora","previews","validation")
                for part in p.relative_to(root).parts[:-1])]
        def rank(p):
            return (p.relative_to(root).as_posix()!=preferred,
                    not p.stem.upper().endswith("_DORA"),
                    p.parent!=root,
                    p.parent.name!="assembly",
                    len(p.relative_to(root).parts),p.name)
        for file in sorted(files,key=rank):
            if glb_info(file):
                return file,root
    return None,None


def copy(source,target):
    payload=source.read_bytes()
    if target.exists() and target.read_bytes()!=payload:
        raise ValueError(f"Existing catalog entry differs from selected input: {target}")
    if not target.exists():
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source,target)
    assert sha256(target.read_bytes()).digest()==sha256(payload).digest()
    return sha256(payload).hexdigest()


def run(batch):
    catalog=GAME/f"catalog_{batch}"
    catalog.mkdir(exist_ok=True)
    candidates=defaultdict(list)
    for p in sorted(MODELS.iterdir(),reverse=True):
        match=re.fullmatch(r"(3D-([A-Z]+)-\d+)_v(\d+)",p.name)
        if p.is_dir() and match and match[2] in GROUPS[batch]:
            candidates[match[1]].append((int(match[3]),p))

    registry=PROJECT/"tasks/YC-012A/registry_data.lua"
    regex=r'\{\["id"\]="([^"]+)",\["asset_id"\]="([^"]+)",\["variant"\]="([^"]+)"'
    slots={k:a for _,a,k in re.findall(regex,registry.read_text(encoding="utf-8"))}
    rows=[]
    bindings={}
    for asset,versions in sorted(candidates.items()):
        roots=[p for _,p in sorted(versions,reverse=True)]
        status=REFERENCE_ONLY.get(asset[3:])
        if status:
            rows.append([asset,"","","",status])
            continue
        source,root=select(asset,roots)
        if not source:
            rows.append([asset,"","","","no eligible colored runtime GLB"])
            continue
        target=catalog/(asset+".glb")
        rows.append([asset,source.relative_to(PROJECT).as_posix(),target.relative_to(GAME).as_posix(),
                     copy(source,target),"principal"])
        for variant,expected_asset in slots.items():
            if expected_asset!=asset or variant.endswith("_floor"):
                continue
            component=FURNISH.get(asset[3:],{}).get(variant)
            part=root/component if component else next(
                (p for p in (root/"parts"/(variant+".glb"),root/"modules"/(variant+".glb")) if p.is_file()),
                None)
            if part is None or not part.is_file() or not glb_info(part):
                continue
            target=catalog/"parts"/(variant+".glb")
            rows.append([asset,part.relative_to(PROJECT).as_posix(),target.relative_to(GAME).as_posix(),
                         copy(part,target),variant])
            bindings[variant]=target.relative_to(GAME).as_posix()

    for label,name in EXTRA[batch].items():
        source=MODELS/name
        if not glb_info(source):
            raise ValueError(f"Missing texture in {source}")
        target=catalog/"parts"/(label+".glb")
        rows.append(["3D-"+label[:7],source.relative_to(PROJECT).as_posix(),target.relative_to(GAME).as_posix(),
                     copy(source,target),"scene component"])
    with (catalog/"sources.csv").open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["asset_id","source","local","sha256","purpose"])
        writer.writerows(rows)
    text="return {\n"+"".join(f' [{json.dumps(k)}]={json.dumps(v)},\n' for k,v in sorted(bindings.items()))+"}\n"
    (catalog/"bindings.lua").write_text(text,encoding="utf-8",newline="\n")
    selected=sum(row[-1]=="principal" for row in rows)
    print(batch,len(candidates),selected,len(bindings))


if __name__=="__main__":
    run(sys.argv[1])
