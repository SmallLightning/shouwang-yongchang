from pathlib import Path
import sys,json
from PIL import Image, ImageDraw, ImageFont

root, ref=map(Path,sys.argv[1:])
phase=json.loads((root/"FOLLOW_CAPTURES.json").read_bytes())["same_pose"]
font=lambda size: ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",size)
def make(name, rows):
    canvas=Image.new("RGB",(1160,128+224*len(rows)),"#eee8df")
    draw=ImageDraw.Draw(canvas)
    draw.text((30,18),"守望·永昌 / 3D-SOL-001  固定上沿的右前摆形变",font=font(29),fill="#242827")
    draw.text((30,65),"同一镜头、动画与时间点的 Dora 截图。腰部局部等比例裁切。",font=font(17),fill="#4f5552")
    for x,title in [(220,"v15 · 原右前摆"),(675,"v16 · 前摆下段随动")]:
        draw.text((x,97),title,font=font(20),fill="#242827")
    for j,(key,title,sub,rect) in enumerate(rows):
        y=128+224*j
        draw.line((29,y,1117,y),fill="#a5a39a")
        draw.text((30,y+27),title,font=font(23),fill="#242827")
        draw.text((30,y+63),f"{phase[key]['pose']['clip']} · {phase[key]['pose']['t']:.3f} s",font=font(15),fill="#555951")
        for x,variant in [(220,"OLD"),(675,"NEW")]:
            with Image.open(root/"frames"/f"{key}_{variant}.png") as im:
                k=im.width/1280
                tile=im.crop(tuple(round(n*k) for n in rect))
                tile.thumbnail((430,205),Image.Resampling.LANCZOS)
                canvas.paste(tile,(x,y+10))
    canvas.save(root/name,optimize=True)
make("FOLLOW_COMPARE.png",[
  ("DEEP_HIGH","深屈膝 · 俯视","DeepBend",(416,265,870,490)),
  ("DEEP_R","深屈膝 · 右侧","DeepBend · 0.497 s",(416,270,871,484)),
  ("DEEP_FRONT","深屈膝 · 正面","DeepBend · 0.497 s",(416,270,871,484)),
  ("DEEP_RETURN","回位 · 右侧","DeepBend · 0.750 s",(421,269,876,483)),
])
with Image.open(ref) as im:
    tile=im.crop((666,555,979,807))
    tile.thumbnail((326,263), Image.Resampling.LANCZOS)
with Image.open(root/"frames/IDLE_NEW.png") as im:
    k=im.width/1280
    live=im.crop(tuple(round(n*k) for n in (530,273,750,500)))
    live.thumbnail((305,263),Image.Resampling.LANCZOS)
canvas=Image.new("RGB",(788,390),"#eee8df")
draw=ImageDraw.Draw(canvas)
draw.text((25,16),"设计参考与站姿实拍  /  腰线、侧开弧和层次",font=font(27),fill="#242827")
draw.text((28,65),"项目布料细化参考稿",font=font(19),fill="#424644")
draw.text((431,65),f"v16 · Idle {phase['IDLE']['pose']['t']:.3f} s",font=font(19),fill="#424644")
canvas.paste(tile,(28,95))
canvas.paste(live,(431,95))
draw.text((28,359),"参考为斜侧视角，实拍为正面。对照服装特征，不以此图量化轮廓误差。",font=font(14),fill="#424644")
canvas.save(root/"FOLLOW_REFERENCE.png",optimize=True)

