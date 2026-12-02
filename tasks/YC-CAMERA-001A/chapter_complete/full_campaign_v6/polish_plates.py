"""Build the QHD review sheets from one successful native Dora run."""
import csv
import hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

root = Path(__file__).resolve().parent
run = max(root.glob("evidence/v6Polish-*/result.log"), key=lambda p: p.stat().st_mtime).parent
assert (run / "result.log").read_text().strip() == "true nil", run
out = root / "review"
font = "C:/Windows/Fonts/msyh.ttc"
records = []
def native(name, plate, crop=None):
    source = run / (name + ".tga")
    with Image.open(source) as img:
        assert img.size == (2560, 1440)
        im = img.convert("RGB")
    records.append([plate, source.relative_to(root).as_posix(), str(crop or "full"), hashlib.sha256(source.read_bytes()).hexdigest()])
    return im.crop(crop) if crop else im

def sheet(plate, sections):
    paper = Image.new("RGB", (2560,1440), "#26221e")
    ink = ImageDraw.Draw(paper)
    for i,(frame,label,crop) in enumerate(sections):
        w,h=1280,720
        x,y=i%2*w,i//2*h
        im = native(frame,plate,crop)
        im = ImageOps.contain(im,(w-12,h-70),method=Image.Resampling.LANCZOS)
        paper.paste(im,(x+(w-im.width)//2,y+7+(h-70-im.height)//2))
        ink.text((x+25,y+h-52),label,font=ImageFont.truetype(font,29),fill="#f1eee4")
    paper.save(out/(plate+".png"))

name="v6p-mouse-skills-hud-QHD"
native("skills",name).save(out/(name+".png"))
sheet("v6p-intel-icons-and-zxc-QHD",[
    ("intel","水关 · 来敌构成与推荐兵种",(750,135,1805,520)),
    ("guide","布阵引导 · Z / X / C 选择，G 复核",(716,160,2030,805)),
    ("alt","跟拍引导 · 按住 Alt 操作界面",(716,160,2030,805)),
    ("skills","交战中 · 键鼠与武学冷却",(860,1185,1720,1439))])
sheet("v6p-no-clip-wall-and-torch-QHD",[
    ("riverside","第三章 · 运料河岸驻军", (140,300,1550,1380)),
    ("warning","第三章 · 梯口标记贴合当期墙冠",(650,220,1840,1020)),
    ("lit","第四章 · 点燃的墙顶火把",(680,230,1840,1120)),
    ("riverside","第三章 · 驻防全景",None)])
sheet("v6p-ledge-jump-down-QHD",[
    ("edge","第四章 · 城墙边缘准备起跳",(680,310,1850,1120)),
    ("air","同一次连续操作 · 越过城墙外沿",(680,310,1850,1120)),
    ("land","同一次连续操作 · 落到低处草地",(680,310,1850,1120)),
    ("water","第三章探索 · 岸边跑跳落水，衔接踏水",(680,310,1850,1120))])
with (out/"polish-plate-sources.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["plate","native_source","crop_xyxy","source_sha256"]);w.writerows(records)
print(run.name, len(records), "native frame references")
