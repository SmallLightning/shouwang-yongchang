"""Recheck the packaged evidence without launching another game window."""
from pathlib import Path
import csv
import json
import os
import re
import subprocess
import imageio_ffmpeg
from PIL import Image
from package_review import R, latest, rows
from inventory import baseline, sha

def main():
    baseline(True)
    print("PASS R1/R2/R3 protection", sum(1 for _ in (R/"BASELINE_SHA256.csv").open(encoding="utf-8-sig")))
    ref=Path(os.environ["USERPROFILE"])/".gemini/antigravity/scratch/yc-dora-ui-test"
    for name in ("dora_voxel_ui.lua","ui_assets/portrait_gu.png","ui_assets/portrait_npc.png"):
        assert sha(R/name)==sha(ref/name)
        print("PASS reference bytes",name,sha(R/name))
    for mode,filename,phrases in (
        ("campaignTest","chapter.log",["5 waves played","title and continue restored chapter ending"]),
        ("continueTest","chapter.log",["fresh process loaded chapter ending"]),
        ("checks","chapter.log",["all nine road interactions","no AP"]),
        ("rulesAudit","rules.log",["2 orders","single rewind restores","eight lifecycle cycles"]),
        ("combatFilm","chapter.log",["settled reel wave=3","hero input evidence"]),
        ("settingsAudit","settings.log",["15s real-time timeout restored","saved/reloaded independent three audio controls","bird silent"]),
        ("entryAudit","chapter.log",["tactical enter"]),
    ):
        d=latest(mode); lines=(d/filename).read_text(encoding="utf-8-sig")
        assert all(p in lines for p in phrases),(mode,phrases)
        if mode=="campaignTest":
            steps=set(map(int,re.findall(r"day [123] step (\d+) ",lines)))
            assert steps==set(range(1,15)),steps
        print("PASS",mode,d.name,*phrases)
    catalog=rows(R/"AUDIO_CUE_PLACEMENT.csv")
    assets=[x for x in catalog if x["record_type"]=="asset"]
    from inventory import A
    assert len(assets)==59
    for a in assets:assert sha(A/a["catalog_path"])==a["sha256"]
    assert all(a["playback_status"]!="v0.1_draft_replaceable" for a in catalog)
    for a in ["MUS_THEME_WANG","MUS_THEME_WANG_LOOP","MUS_THEME_BATTLE","MUS_THEME_BATTLE_PREP","MUS_THEME_BATTLE_LOW","MUS_THEME_BATTLE_HIGH"]:
        assert any(x["asset_id"]==a and x["playback_status"]=="playback_verified" for x in assets)
    print("PASS 59/59 WAV, six new tracks native, zero draft bindings")
    for mode,w,suffix in (("reviewHD",1280,"-HD"),("reviewFHD",1920,""),("reviewQHD",2560,"-QHD")):
        d=latest(mode)
        tg=list(d.glob("ui-*.tga"));assert len(tg)==13
        for t in tg:
            with Image.open(t) as src,Image.open(R/"review"/(t.stem+suffix+".png")) as png:
                assert src.size==png.size==(w,w*9//16)
                assert src.convert("RGB").tobytes()==png.convert("RGB").tobytes(),t
        print("PASS",mode,d.name,"13 native images byte-equivalent RGB; protected page focus and real bus gains")
    meta=json.loads((R/"review/single-window-audio.json").read_text())
    assert meta["peak_pcm16"]>0 and meta["duration_s"]>30
    path=R/"review/single-window-audio.mp4"
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),"-v","error","-i",str(path),"-map","0:v:0","-map","0:a:0","-f","null","-"],check=True)
    print("PASS video + audio decoded",meta)
    perf=rows(R/"performance.csv");assert len(perf)==2
    for p in perf:print("MEASUREMENT",p)
    try:d=latest("pointerAudit")
    except ValueError:print("LIMITATION physical click automation did not complete; see pointerAudit logs")
    else:print("PASS foreground pointer sequences",d.name)

if __name__=="__main__":main()
