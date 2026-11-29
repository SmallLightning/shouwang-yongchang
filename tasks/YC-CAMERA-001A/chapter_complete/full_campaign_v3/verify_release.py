"""Validate native runs and publish lossless stills, performance and delivery hashes."""
import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
REVIEW = ROOT / "review"

def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def read(path):
    return path.read_text(encoding="utf-8-sig")

def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

def write_csv(path, header, data):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(data)

def latest(mode):
    done = list((ROOT / "evidence").glob(mode + "-*/result.log"))
    result = max(done, key=lambda p: p.stat().st_mtime_ns)
    assert read(result).startswith("true"), result
    return result.parent

def visual():
    REVIEW.mkdir(exist_ok=True)
    files = []
    for mode, suffix, width in (("v3FHD","FHD",1920), ("v3QHD","QHD",2560), ("v3Before","before-FHD",1920)):
        run = latest(mode)
        for source in sorted(run.glob("*.tga")):
            target = REVIEW / f"{source.stem}-{suffix}.png"
            with Image.open(source) as frame:
                assert frame.size == (width,width*9//16), source
                frame.convert("RGB").save(target)
            files.append([target.name,source.relative_to(ROOT).as_posix(),width,width*9//16])
    write_csv(REVIEW / "CAPTURES.csv", ["lossless_png","dora_framebuffer","width","height"],files)
    measure=[]
    for stem,rect in [("ui-pause-confirm-fixed",(0.37,.401,.61,.516)),("ui-map-fixed",(.758,.157,.949,.372))]:
        for suffix in ("before-FHD","FHD","QHD"):
            with Image.open(REVIEW/f"{stem}-{suffix}.png") as frame:
                w,h=frame.size
                box=tuple(round(n*s) for n,s in zip(rect,(w,h,w,h)))
                pixels=np.asarray(frame.crop(box).convert("RGB"))
                ink=(pixels[:,:,0]>179)&(pixels[:,:,1]>149)&(pixels[:,:,2]>94)
                measure.append([stem,suffix,*box,int(ink.sum()),round(ink.mean()*100,3)])
    write_csv(REVIEW/"TEXT_REGIONS.csv",["view","capture","left","top","right","bottom","warm_light_pixels","percent_of_crop"],measure)
    return files

def performance():
    bench = latest("siegeBench")
    records = rows(bench / "frametimes.csv")
    memory = rows(bench / "memory.csv")
    high_memory = max(int(x["private_bytes"]) for x in memory) / 1048576
    data = []
    for view in ("low","high"):
        view_rows = [x for x in records if x["view"]==view]
        ms = np.array([float(x["wall_ms"]) for x in view_rows])
        assert len(ms)>900 and (ms>0).all()
        data.append([view,"1920x1080",len(ms), round(1000/ms.mean(),2),
                     *np.round(np.percentile(ms,[50,95,99,100]),2),int((ms>33.333).sum()),
                     max(int(x["draw_calls"]) for x in view_rows),
                     max(int(x["enemies"]) for x in view_rows),max(int(x["allies"]) for x in view_rows),
                     round(high_memory,1),bench.name])
    write_csv(ROOT/"performance.csv",["camera","buffer","frames","mean_fps","p50_ms","p95_ms","p99_ms","max_ms","over_33ms","peak_draw_calls","peak_enemies","peak_allies","process_private_peak_mib","run"],data)
    return data

def release():
    images = visual()
    logs = []
    for mode in ("v3FHD","v3QHD","v3Rules","worldChecks","entrySmoke","journey","reload"):
        run = latest(mode)
        filename = {"entrySmoke":"entry-smoke.log","worldChecks":"world.log","journey":"journey.log","reload":"journey.log"}.get(mode,"test.log")
        lines = read(run / filename).splitlines()
        if mode in ("v3FHD","v3QHD"):
            assert any("boss dead=true escaped=false" in ln for ln in lines)
            for proof in ("stepped access","dispatch arrived","raider boat moved","captain guard broken","Rally live fire arrows"):
                assert any(proof in ln for ln in lines),proof
        elif mode=="entrySmoke": assert len([ln for ln in lines if "45 frames and exit" in ln])==8
        elif mode=="journey":
            assert any("32 nodes 18 waves" in ln for ln in lines)
            assert [ln for ln in lines if ln.startswith("read dispatch at")] == ["read dispatch at 13","read dispatch at 20","read dispatch at 30"]
        elif mode=="reload": assert any("continued earned homestead" in ln for ln in lines)
        elif mode=="v3Rules": assert any("projected desktop pointer" in ln for ln in lines)
        logs.append(run.name+" · "+read(run/"engine-version.txt").strip())
        logs.extend(ln for ln in lines if ln.startswith(("PASS","read dispatch at","Rally live","geometry:","walkable stair","3AP","fresh process")) or "45 frames and exit" in ln)
    project = ROOT.parents[3]
    for folder,index,size in [(project/"tasks/YC-AUDIO-001A","logs/SHA256SUMS.txt",59),(project/"assets/ui/icons","SHA256SUMS.txt",15)]:
        entries=read(folder/index).splitlines()
        assert len(entries)==size
        for line in entries:
            digest,name=line.split(None,1)
            assert sha(folder/name)==digest.lower(),name
        logs.append(f"PASS {folder.name} {size}/{size} source SHA-256")
    logs.append(f"Lossless PNGs from Dora native TGA: {len(images)}. Mapping in review/CAPTURES.csv.")
    for row in performance():
        logs.append(f"FHD {row[0]} {row[3]} FPS / P95 {row[5]} ms / P99 {row[6]} ms / max {row[7]} ms / {row[2]} frames")
    metadata=json.loads(read(REVIEW/"v3-showcase.json"))
    assert metadata["run"]==latest("v3Film").name and metadata["peak_pcm16"]>0
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),"-v","error","-i",str(REVIEW/"v3-showcase.mp4"),"-map","0:v:0","-map","0:a:0","-f","null","-"],check=True)
    logs.append(f"PASS H.264/AAC decoded; {metadata['run']} PID-only WASAPI; {metadata['duration_s']:.2f}s, {metadata['native_samples']} native images, PCM peak {metadata['peak_pcm16']}")
    logs.append(read(ROOT/"baseline-check.txt"))
    (ROOT/"verification.txt").write_text("\n".join(logs)+"\n",encoding="utf-8")

def manifest(check):
    path=ROOT/"FILES_SHA256.csv"
    files=sorted(p for p in ROOT.rglob("*") if p.is_file() and p!=path and not set(p.relative_to(ROOT).parts)&{"_runtime","__pycache__"})
    if check:
        expected={row["path"]:row["sha256"] for row in rows(path)}
        assert set(expected)=={p.relative_to(ROOT).as_posix() for p in files}
        for p in files:
            assert sha(p)==expected[p.relative_to(ROOT).as_posix()],p
        print(f"PASS {len(files)} files")
    else:
        write_csv(path,["path","sha256"],((p.relative_to(ROOT).as_posix(),sha(p)) for p in files))

if __name__=="__main__":
    {"release":release,"visual":visual,"perf":performance,"hash":lambda:manifest(False),"check":lambda:manifest(True)}[sys.argv[1]]()
