from pathlib import Path
import json,sys,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
repo,out=map(lambda x:Path(x).resolve(),sys.argv[1:3]);assert out.drive.upper()=='D:'
A=repo/'asset_records/models/3D-SOL-003_v01'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_bytes())
meta=[load(out/(tag+'_NATIVE_SHOTS.json')) for tag in ['BASE','NEW']]
assert meta[0]['shots']==meta[1]['shots'] and all(m['version']=='5.2.2' and m['clip']=='Idle' and m['t']==.28 and m['texture']==[[256,512,256]] for m in meta)
assert meta[0]['source_sha256']==sha(A/'assembly/model.bbmodel') and meta[1]['source_sha256']==sha(out/'assembly/model.bbmodel')
refimg=[A/n for n in ['REFERENCE_MAIN_DRAFT_v01.png','REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png']]
data={'design_inputs_sha256':{p.name:sha(p) for p in refimg},'camera_parameters_and_time_verified':True,'source_asset_sha256':[m['source_sha256'] for m in meta],'views':{}}
board=Image.new('RGB',(1320,878),'#f7f5ef');d=ImageDraw.Draw(board)
def txt(x,y,s,size,ink='#273931',bold=False):d.text((x,y),s,fill=ink,font=ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc' if bold else 'msyh.ttc'),size))
txt(35,16,'刀盾兵上袖　/　同一待机姿态的四向复拍',31,'#153932',True)
txt(36,67,'上衣模块 v02　·　Blockbench 5.2.2　·　每对新旧图都在 Idle 0.28 秒，保持相同投影和图像裁框。',17)
starts=[(34,230,'设计候选图'),(295,432,'首轮装配'),(749,432,'上袖修改后')]
for x,w,name in starts:txt(x,112,name,19,'#246354',True)
boxes={'FRONT':([393,424,944,647],[105,141,389,258],0,'正面'),'THREEQ':([425,421,883,652],[1393,152,1627,272],0,'斜侧'),'REAR':([400,432,933,634],[1072,149,1351,265],0,'背面'),'SIDE':([568,428,810,695],[339,548,589,818],1,'侧面')}
for i,(key,(native,rbox,index,label)) in enumerate(boxes.items()):
    stat={};images=[]
    for tag in ['BASE','NEW']:
        ip=out/'frames'/f'{tag}_{key}.png';images.append(Image.open(ip).convert('RGBA'));stat[tag]=sha(ip)
    olds,news=[np.asarray(img).astype('i2') for img in images];difference=np.abs(olds-news).max(axis=2)
    ys,xs=np.where(difference>=8);stat['different_px_ge8']=len(xs);stat['diff_bbox_ge8_xyxy']=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)]
    stat['native_crop_xyxy']=native;stat['ref_crop_xyxy']=rbox;data['views'][key]=stat
    if key=='FRONT':
        y=548; data['silhouette_at_row_548_native_px']=[int(np.ptp(np.flatnonzero(v[y,:,3]>=128))+1) for v in [olds,news]]
    basey=151+171*i
    for j,(src,bb) in enumerate([(Image.open(refimg[index]),rbox),*[(im,native) for im in images]]):
        x,width,_=starts[j];tile=src.crop(bb).convert('RGBA')
        scale=min(width/tile.width,151/tile.height);tile=tile.resize((round(scale*tile.width),round(scale*tile.height)),Image.Resampling.LANCZOS)
        # Transparent background of the native renderer receives a uniform neutral backing; original PNGs retained.
        rect=[x,basey,x+width-1,basey+151];d.rectangle(rect,fill='#e4dfd5')
        px=x+(width-tile.width)//2;py=basey+(151-tile.height)//2;board.paste(tile,(px,py),tile)
    txt(1197,basey+61,label,18,'#256859',True)
txt(35,839,'肩线向外下斜，褐色短袖在浅色内袖上方外展。折边仍方直，侧视仍有硬角。设计稿各视角仅作外观参照。',17)
board.save(out/'SLEEVE_COMPARISON.png');data['board_sha256']=sha(out/'SLEEVE_COMPARISON.png')
(out/'CAPTURE_COMPARISON.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(data['silhouette_at_row_548_native_px'],data['board_sha256'])
