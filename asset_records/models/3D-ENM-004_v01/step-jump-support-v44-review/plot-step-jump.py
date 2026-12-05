"""Draw the measured low-step gap and the airborne handoff."""
import json
import re
from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont

asset,folder=map(Path,sys.argv[1:])
baseline=(asset/"live-foot-support-v43-review/reactive/DORA_LIVE_SUPPORT.txt").read_text(encoding="utf-8")
old_jump={int(frame):float(lift) for frame,lift in re.findall(r"\[SUPPORT\] SLOPE_JUMP (\d+) [01] [01] ([-.\d]+)",baseline)}
m=json.loads((folder/"NATIVE_LIVE_FOOT_METRICS.json").read_bytes())
canvas=Image.new("RGB",(1130,505),"#f7f4ee")
pen=ImageDraw.Draw(canvas)
title,label,tick=[ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",n) for n in (26,18,15)]
ink,base,candidate="#2d251c","#a14328","#11656a"
pen.text((29,16),"Dora 实跑 · 低台阶鞋底与坡面起跳",font=title,fill=ink)
pen.text((29,52),"左图显示较低鞋底距地面，右图显示模型相对胶囊的竖向偏移（Dora 单位）",font=label,fill=ink)
for i,(case,limits,range_,name) in enumerate((("LOW_STEP",(62,85),(-.035,.083),"低台阶跨越"),
       ("SLOPE_JUMP",(39,55),(-.002,.020),"坡面跳跃"))):
    x,y,w,h=83+i*551,137,451,243
    begin,end=limits
    low,high=range_
    def pixel(t,v):
        return x+(t-begin)*w/(end-begin),y+(high-v)*h/(high-low)
    for v in ((-.025,-.01,0,.01,.025,.05,.075) if i==0 else (0,.005,.01,.015,.020)):
        _,py=pixel(begin,v)
        pen.line((x,py,x+w,py),fill="#c38473" if i==0 and abs(v)==.01 else "#ded9d0")
        pen.text((x-58,py-10),f"{v:.3f}",font=tick,fill=ink)
    for t in range(begin,end+1,4):
        px,_=pixel(t,0)
        pen.text((px,y+h+8),str(t),anchor="mt",font=tick,fill=ink)
    pen.text((x,y-36),name,font=label,fill=ink)
    pen.text((x+w,y+h+32),"Dora 采样帧",anchor="ra",font=tick,fill=ink)
    rows=[r for r in m[case]["visible_rows"] if begin<=r["frame"]<=end]
    if i==0:
        for key,color in (("old",base),("new",candidate)):
            pen.line([pixel(r["frame"],r[key]) for r in rows],fill=color,width=3)
    else:
        pen.line([pixel(r["frame"],old_jump[r["frame"]]) for r in rows],fill=base,width=3)
        pen.line([pixel(r["frame"],r["lift"]) for r in rows],fill=candidate,width=3)
        px,_=pixel(43,0)
        pen.text((px+6,y+15),"离地 43",font=tick,fill="#634a73")
for x,c,s in ((34,base,"原版对照"),(179,candidate,"v44")):
    pen.line((x,468,x+28,468),fill=c,width=3)
    pen.text((x+37,457),s,font=tick,fill=ink)
pen.text((302,457),"左：同次实跑有／无视觉修正　右：v43／v44 原生读回",font=tick,fill=ink)
canvas.save(folder/"STEP_JUMP_COMPARISON.png",optimize=True)



