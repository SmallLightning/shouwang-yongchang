import sys,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
F=Path(sys.argv[1]); data=json.loads((F/'DISTANCE_RESULTS.json').read_bytes())
board=Image.new('RGB',(1160,540),'#f7f5ef');d=ImageDraw.Draw(board)
def txt(x,y,s,n=18,b=False): d.text((x,y),s,fill='#253932',font=ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc' if b else 'msyh.ttc'),n))
txt(29,16,'改上袖以后，指挥远景里改变了什么？',31,True);txt(30,67,'两侧均为 Dora 高度 15。每格左图保留原像素，右图最近邻放大 3 倍。',18)
for j,name in enumerate(['友军 · 首轮重导','友军 · 新上袖','基础敌兵 · 未修改']):txt(131+j*340,122,name,19,True)
for i,view in enumerate(['FAR15','FAR15_REAR']):
    y=165+i*169;txt(26,y+55,['前斜','相反侧'][i],18,True)
    for j,(mode,role) in enumerate([('BASE','3D-SOL-003'),('NEW','3D-SOL-003'),('BASE','3D-ENM-001')]):
        path=F/'frames'/f'{view}_{mode}.png';base=Image.open(path).convert('RGB');box=data['tile_crops'][f'{view}_{mode}_{role}']
        cx=(box[0]+box[2])//2;cy=(box[1]+box[3])//2;tile=base.crop((cx-16,cy-20,cx+16,cy+20));x=142+340*j
        board.paste(tile,(x,y+45));board.paste(tile.resize((96,120),Image.Resampling.NEAREST),(x+61,y+3))
txt(30,503,'固定场景中的其他角色、装备和空场保持相同。盲辨使用单独的无标签原像素板。',16)
board.save(F/'DISTANCE_COMPARISON.png')

