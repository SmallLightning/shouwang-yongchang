"""Show measured full-shoe entry into the first uphill contact in Dora."""
import json
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

folder=Path(sys.argv[1])
live=json.loads((folder/"reactive/LIVE_SUPPORT_SAMPLES.json").read_bytes())["live_capsule"]
metrics=json.loads((folder/"reactive/NATIVE_LIVE_FOOT_METRICS.json").read_bytes())
canvas=Image.new("RGB",(1140,528),"#f7f4ee")
pen=ImageDraw.Draw(canvas)
heading,label,tick=[ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",n) for n in (27,18,15)]
ink,old,new="#28241d","#a14023","#0f6068"
pen.text((34,16),"Dora 实跑 · 脚相探测与胶囊识坡时点",font=heading,fill=ink)
pen.text((34,55),"较低鞋顶点距坡面（Dora 单位）。负值表示低于坡面。",font=label,fill=ink)
for j,(case,title) in enumerate((("RAMP","14° 坡面"),("RAMP_RESTART","长坡"))):
    x0,y0,w,h=76+j*555,145,458,254
    rows=[r for r in metrics[case]["visible_rows"] if 22<=r["frame"]<=85]
    def position(frame,value):
        return x0+w*(frame-22)/63,y0+h*(.024-value)/.066
    pen.text((x0,y0-34),title,font=label,fill=ink)
    for v in (-.04,-.03,-.02,-.01,0,.01,.02):
        _,y=position(22,v)
        pen.line((x0,y,x0+w,y),fill="#bc836f" if v==-.01 else "#ded9d0")
        pen.text((x0-48,y-10),f"{v:.2f}",font=tick,fill=ink)
    for frame in (22,35,45,55,65,75,85):
        x,_=position(frame,0)
        pen.text((x,y0+h+9),str(frame),anchor="mt",font=tick,fill=ink)
    for id_, color in (("old",old),("new",new)):
        pen.line([position(r["frame"],r[id_]) for r in rows],fill=color,width=3)
    for key,text,color in (("first_current_foot_slope_frame","脚相探测","#286457"),
                            ("first_capsule_slope_frame","胶囊识坡","#6d4d73")):
        frame=live[case][key]
        x,_=position(frame,0)
        for y in range(y0+1,y0+h,10):
            pen.line((x,y,x,min(y+5,y0+h)),fill=color,width=1)
        pen.text((x,y0-16),f"{text} {frame}",anchor="ms",font=tick,fill=color)
    pen.text((x0+w,y0+h+35),"Dora 采样帧",anchor="ra",font=tick,fill=ink)
for x,color,text in ((35,old,"同一姿态未抬升"),(215,new,"原生实时抬升后")):
    pen.line((x,485,x+29,485),fill=color,width=3)
    pen.text((x+39,474),text,font=tick,fill=ink)
pen.text((413,474),"两条曲线沿用同一次试跑的胶囊轨迹和动画相位。",font=tick,fill=ink)
canvas.save(folder/"LIVE_SUPPORT_COMPARISON.png",optimize=True)

