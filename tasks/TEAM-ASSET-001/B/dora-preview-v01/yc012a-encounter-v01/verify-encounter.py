"""Verify native YC-012A slot and frame readback and compare the three model scales."""
from itertools import combinations
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont


MODES = ("baseline", "raw", "matched")
SHOTS = ("BOW", "SPEAR", "SHIELD", "OVERVIEW", "MARCH")
FONT = "C:/Windows/Fonts/msyh.ttc"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse(log):
    models, slots, states, frames = {}, {}, {}, {}
    for line in log.splitlines():
        if "[YCTEST] " not in line:
            continue
        kind, *args = line.split("[YCTEST] ", 1)[1].split()
        if kind == "MODEL":
            mode, group, index, *values = args
            models[(mode, int(group), int(index))] = [float(v) for v in values]
        elif kind == "SLOTS":
            shot, mode, *values = args
            old = slots.setdefault((shot, mode), values)
            assert values == old
        elif kind == "STATE":
            shot, mode, *values = args
            states[(shot, mode)] = values
        elif kind == "FRAME":
            tag, clock, dims = args
            frames[tag] = {"clock": float(clock), "callback_dimensions": dims}
    assert len(models) == 36 and len(slots) == len(states) == len(frames) == 15
    for shot in SHOTS:
        assert len({tuple(slots[(shot, mode)]) for mode in MODES}) == 1
        assert len({tuple(states[(shot, mode)]) for mode in MODES}) == 1
    assert states[("BOW", "baseline")][1:] == ["2", "0.000000", "0.000000"]
    assert states[("MARCH", "baseline")][1:3] == ["1", "1.600000"]
    assert slots[("BOW", "baseline")][0] != slots[("MARCH", "baseline")][0]
    return models, slots, states, frames


def measures(repo, fixture, models):
    records = repo/"asset_records/models"
    replay = runpy.run_path(str(records/"3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py"))
    check = runpy.run_path(str(records/"3D-VMD-008_v01/runtime-attachment-v01/equipped-walk-v04/check-equipped-crossings.py"))
    check["positive_control"]()
    model_defs = {i: replay["Model"](fixture/f"models/3D-SOL-00{i}.glb") for i in (1, 2, 3)}
    triangles = {i: check["pose_triangles"](check["skinned_triangles"](model), model.world({}, 0))
                 for i, model in model_defs.items()}
    result = {}
    for mode in MODES:
        result[mode] = {}
        for group in range(1, 5):
            rows = [models[(mode, group, j)] for j in range(1,4)]
            r = rows[0]
            scales = {a[6] for a in rows}
            assert len(scales) == 1
            size = (np.asarray(r[3:6])-np.asarray(r[0:3]))*r[6]
            out = {"world_bounds_extent": size.round(7).tolist(), "render_scale": r[6],
                   "yaw_degrees": r[7], "local_offsets": [a[8:] for a in rows]}
            if group <= 3 and mode != "baseline":
                source = triangles[group]
                flat = source.reshape(-1,3)
                assert np.max(np.abs(np.r_[flat.min(axis=0),flat.max(axis=0)]-r[:6]))<2e-6
                assert r[7] == 180
                copies = [(source*np.array([-1,1,-1])*a[6])+np.asarray(a[8:]) for a in rows]
                out["surface_pairs"] = {f"{i+1}-{j+1}": int(len(check["overlaps"](copies[i],copies[j])[0]))
                                        for i,j in combinations(range(3),2)}
            result[mode][str(group)] = out
    for group in range(1,5):
        assert abs(result["matched"][str(group)]["world_bounds_extent"][1]-.7)<1e-6
    return result


def pictures(folder, frames):
    pictures, diffs = {}, {}
    for tag, info in frames.items():
        path = folder/"frames"/(tag+".png")
        view = Image.open(path).convert("RGB")
        info["png_dimensions"] = list(view.size)
        info["sha256"] = sha(path)
        pictures[tag] = view
    for shot in SHOTS:
        views = [pictures[f"{shot}_{mode.upper()}"] for mode in MODES]
        compared = {}
        for mode, other in zip(MODES[1:],views[1:]):
            mask=np.any(np.asarray(views[0])!=np.asarray(other),axis=2)
            bbox=Image.fromarray(mask).getbbox()
            assert bbox
            compared[mode]={"changed_pixels":int(mask.sum()),"bbox":bbox}
        diffs[shot]=compared
    return pictures,diffs


def board(out, pictures, diffs):
    canvas=Image.new("RGB",(1280,960),"#f4f0e8")
    d=ImageDraw.Draw(canvas)
    f=lambda n:ImageFont.truetype(FONT,n)
    d.text((31,20),"YC-012A 指挥镜头实拍 · 三种编队外观",font=f(34),fill="#27231d")
    d.text((33,73),"原槽位与相机均来自灰模候选。下方三行对实拍做相同局部裁切。",font=f(21),fill="#574938")
    labels=("原通用占位","B 包直接代入 0.7 倍","B 包等高 0.70H")
    for k,label in enumerate(labels):
        d.text((167+k*365,111),label,font=f(23),fill="#27231d")
    for row,(shot,label) in enumerate(zip(SHOTS,("弓队","枪队","刀盾队","远景","调队"))):
        if row >=3:
            break
        y=153+row*259
        d.text((27,y+13),label,font=f(24),fill="#27231d")
        bounds=[v["bbox"] for v in diffs[shot].values()]
        x=(min(v[0] for v in bounds)+max(v[2] for v in bounds))//2
        cy=(min(v[1] for v in bounds)+max(v[3] for v in bounds))//2
        for col,mode in enumerate(MODES):
            im=pictures[f"{shot}_{mode.upper()}"]
            crop=im.crop((x-104,cy-75,x+104,cy+75)).resize((332,240),Image.Resampling.NEAREST)
            canvas.paste(crop,(165+col*365,y))
    canvas.save(out)


def main(repo, fixture, out):
    log=(out/"DORA_ENCOUNTER.txt").read_text(encoding="utf-8-sig")
    version=re.search(r"\[YCTEST\] BOOT (\S+)",log).group(1)
    assert "[YCTEST] DONE 15" in log and "[runtime error]" not in log
    models, slots, states, frames=parse(log)
    size=measures(repo,fixture,models)
    images,diffs=pictures(out,frames)
    result={"engine":version, "scene_slots":{s:slots[(s,"baseline")] for s in SHOTS},
            "battle_state":{s:states[(s,"baseline")] for s in SHOTS},
            "models":size, "frames":frames, "image_differences":diffs}
    (out/"RESULTS.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    board(out/"ENCOUNTER_COMPARE.png",images,diffs)
    print(json.dumps({"sizes":{m:{i:d["world_bounds_extent"] for i,d in v.items()} for m,v in size.items()},
                      "surface_pairs":{m:{i:d.get("surface_pairs") for i,d in v.items()} for m,v in size.items()},
                      "changes":diffs},ensure_ascii=False))


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
