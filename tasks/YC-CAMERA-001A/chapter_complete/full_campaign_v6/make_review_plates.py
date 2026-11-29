from pathlib import Path
import json, csv, hashlib
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent
review=root/'review';review.mkdir(exist_ok=True)
candidates=sorted((root/'evidence').glob('v6QHD-*'),key=lambda p:p.stat().st_mtime,reverse=True)
take=next(p for p in candidates if (p/'result.log').is_file() and (p/'result.log').read_text().startswith('true') and 'actual clip' in (p/'review.log').read_text())
font=Path('C:/Windows/Fonts/msyh.ttc')
def text(d,xy,txt,sz,col):d.text(xy,txt,font=ImageFont.truetype(str(font),sz),fill=col,stroke_width=0)
spec=[
 ('v6-duel-katana-exec-QHD','赤帜临阵','sabre','抬刀示警','头目持刀蓄势，红扇区标出攻击方向。',(730,300,1770,666),'execution','第四式破架','破架亮起金白爆星，镜头短暂转向交锋中心。',(690,435,1770,815)),
 ('v6-support-vfx-and-terrain-QHD','乡勇协同','support','守军接敌','弓箭、支援连与器械随编制进入战场。',(630,465,1910,915),'affinity','侧翼敌情','选中防区，查看本波构成及弓箭、工兵的相性。',(680,164,1715,528)),
 ('v6-atmosphere-sunset-night-QHD','从烽烟到灯火','sunset','第二章 · 烽火乡关','落日映过水乡屋脊，山脊升起烽烟。',(340,260,2170,904),'night','尾声之后 · 庭院','夜色中的廊灯、窗棂与灯影。',(490,510,1860,992)),
 ('v6-waterwalk-ripple-and-wangde-QHD','水上行旅','water','踏水轻功','左右脚交替触水，涟漪从脚边扩散。',(850,570,1750,887),'wangde','王德报讯','原始透明立绘随对白亮起，与游戏内人物共用身份。',(0,700,780,974)),
 ('v6-homestead-wenzhou-loop-QHD','永昌小馆','kitchen','乡邻点菜','四道温州乡味与家园雅致、民心、铜钱共用真实存档。',(1580,82,2530,416),'court','庭院陈设','雅致达到九点后购得荷影宫灯，摆入宅院。',(600,500,1920,964))]
manifest=[]
for name,head,*panels in spec:
 im=Image.new('RGB',(2560,1440),'#231f1c');dr=ImageDraw.Draw(im)
 dr.rectangle((0,0,2559,125),fill='#302b26');dr.rectangle((50,30,60,92),fill='#ba5542')
 text(dr,(84,22),head,56,'#f2edde');text(dr,(1920,48),'守望 · 永昌   /   V6 实机',31,'#cba87c')
 for col in range(2):
  scene,label,caption,crop=panels[col*4:col*4+4]
  source=max((p for p in (root/'evidence').glob('v6Water-*') if (p/'result.log').is_file() and (p/'result.log').read_text().startswith('true')),key=lambda p:p.stat().st_mtime) if scene=='water' else take
  file=source/(scene+'.tga');native=Image.open(file).convert('RGB');assert native.size==(2560,1440)
  x=40+col*1250
  im.paste(native.resize((1216,684),Image.Resampling.LANCZOS),(x,149))
  text(dr,(x,851),label,39,'#efdcb2');text(dr,(x,916),caption,26,'#d8d1c4')
  im.paste(native.crop(crop).resize((1216,428),Image.Resampling.LANCZOS),(x,976))
  dr.rectangle((x,964,x+1216,966),fill='#735a42')
  manifest.append([name,scene+'.tga',str(file.relative_to(root)),hashlib.sha256(file.read_bytes()).hexdigest(),crop])
 im.save(review/(name+'.png'))
with (review/'plate-sources.csv').open('w',newline='',encoding='utf-8-sig') as out:
 w=csv.writer(out);w.writerow(['plate','native_frame','source','sha256','detail_crop_pixels']);w.writerows(manifest)
print(take.name,len(spec))
