"""Assemble matched Dora actual frames and record their native animation times."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from PIL import Image,ImageDraw,ImageFont

output, raw=map(Path,sys.argv[1:])
log=(output/"DORA_STEP_CAPTURE.txt").read_text(encoding="utf-8")
assert "[error]" not in log and "[CAPTURE] DONE pairs=3 Dora=1.10.2.17" in log
sync={key:(float(t),float(u),float(a),float(b)) for key,t,u,a,b in re.findall(
    r"\[CAPTURE\] SYNC (\w+) ([\d.]+) ([\d.]+) goalOld=([\d.]+) goalNew=([\d.]+)",log)}
frames={}
for file,frame,pt,qt in re.findall(r"\[CAPTURE\] FRAME (\w+.png) (\d+) ([\d.]+) ([\d.]+) 720x540",log):
    name=file.rsplit("_",1)[0]
    p,q,wanted_p,wanted_q=sync[name]
    assert p==float(pt) and q==float(qt)
    assert abs(p-wanted_p)<.002 and abs(q-wanted_q)<.002
    with Image.open(raw/file) as im:
        assert im.size==(720,540)
    frames[file]={"source_frame":int(frame),"old_time":p,"new_time":q,
                  "sha256":sha256((raw/file).read_bytes()).hexdigest()}
canvas=Image.new("RGB",(1096,1356),"#f7f4ee")
pen=ImageDraw.Draw(canvas)
head,label=[ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",s) for s in (27,19)]
ink="#28241d"
pen.text((25,14),"敌方将领 · 低台阶两脚换支撑",font=head,fill=ink)
pen.text((25,53),"左列 v44　右列 v45 · 同一台阶、胶囊位置、动作相位和机位",font=label,fill=ink)
for i,(key,title) in enumerate((("LOWER_contact","第 68 帧 · 右脚留在下层"),("HANDOFF","第 73 帧 · 左脚进入台阶"),
                               ("UPPER_full","第 75 帧 · 左脚接过支撑"))):
    y=98+416*i
    pen.text((25,y),title,font=label,fill=ink)
    for x,rev in ((25,"V44"),(560,"V45")):
        name=f"{key}_{rev}.png"
        assert name in frames
        with Image.open(raw/name) as frame:
            canvas.paste(frame.resize((504,378),Image.Resampling.LANCZOS),(x,y+26))
canvas.save(output/"STEP_TRANSFER_CAPTURE.jpg",quality=92,optimize=True)
(output/"CAPTURE_OUTPUT_SHA256.json").write_text(json.dumps(frames,indent=2)+"\n",encoding="utf-8")

