"""Extract the pinned YC-012A game and stage the published B test models."""
import hashlib
import io
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys

BASE=Path("tasks/TEAM-ASSET-001/B/dora-preview-v01/yc012a-encounter-v01")
GAME="941f7d2aff16e2e1220f3275f335c1162150edbf"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main(repo,out,transfer):
    out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("The D-drive output must be empty")
    base="tasks/YC-012A/"
    env={**os.environ,"GIT_NO_LAZY_FETCH":"1"}
    args=["git","-C",str(repo)]
    data=subprocess.check_output([*args,"ls-tree","-r","-z",GAME,"--",base])
    records=[]
    for line in data.split(b"\0"):
        if not line:
            continue
        attrs,raw_path=line.split(b"\t",1)
        mode,kind,oid=attrs.split()
        path=raw_path.decode("UTF-8").removeprefix(base)
        if path.startswith(("models/","Script/","source/")) or ("/" not in path and (path.endswith(".lua") or path=="ASSET_CONTRACT.json")):
            assert kind==b"blob" and mode in (b"100644",b"100755")
            records.append((oid,path))
    raw=subprocess.check_output([*args,"cat-file","--batch"],input=b"".join(oid+b"\n" for oid,_ in records),env=env)
    content=io.BytesIO(raw)
    folder=out/base
    for oid,path in records:
        returned,kind,size=content.readline().split()
        assert returned==oid and kind==b"blob"
        dest=folder/path
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(content.read(int(size)))
        assert content.read(1)==b"\n"
    assert not content.read(1)
    manifest={p.relative_to(folder).as_posix():sha(p) for p in sorted(folder.rglob("*")) if p.is_file()}
    pack=runpy.run_path(str(repo/BASE/"equipped-v01/prepare-equipped-encounter.py"))
    pack["main"](repo,transfer)
    extras={}
    for name in ("3D-SOL-001","3D-SOL-002","3D-SOL-003","bow","spear","shield"):
        item=f"models/{name}.glb"
        shutil.copyfile(transfer/item,folder/item)
        extras[item]=sha(folder/item)
    for name in ("matched_view.lua","GEAR_CONFIG.lua"):
        shutil.copyfile(transfer/name,folder/name)
        extras[name]=sha(folder/name)
    special="BOW_CONFIG.lua"
    shutil.copyfile(repo/BASE/"equipped-v01/bow-readability-v01"/special,folder/special)
    extras[special]=sha(folder/special)
    text={"game_commit":GAME,"game_files":manifest,"candidate_files":extras,
          "candidate_art_commit":"5094230a73f653a0e32413176f2a62206837d970",
          "bow_candidate":"C4","camera_game_initial_zoom":55}
    (out/"PANEL_INPUTS.json").write_text(json.dumps(text,ensure_ascii=False,indent=2)+"\n",encoding="UTF-8")
    print("game files",len(manifest),"staged visuals",len(extras))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
