"""Verify paired Dora frames and produce side-by-side copies at a common pixel scale."""
import hashlib,json,re,sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

out=Path(sys.argv[1])
walk=out/'walk'
def parse(folder,kind,expected):
    log=(folder/'DORA_COMMAND.txt').read_text(encoding='utf-8')
    assert f'[{kind}] DONE {expected}' in log and len(list((folder/'frames').glob('*.png')))==expected
    def items(tag):
        return re.findall(rf'\[{kind}\] {tag} ([^\r\n]+)',log)
    frames={}
    for record in items('FRAME'):
        name,time,reported=record.split()
        path=folder/'frames'/f'{name}.png'
        with Image.open(path) as im:
            assert im.size==(1280,720)
            im.verify()
        frames[name]={'capture_time_s':float(time),'reported_surface':reported,'file_size_px':[1280,720],
                      'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    assert len(frames)==expected
    return items,frames

static,static_frames=parse(out,'YCS10',16)
moving,move_frames=parse(walk,'YCSW',8)
from collections import defaultdict
cam,slots,poses=defaultdict(list),defaultdict(list),defaultdict(list)
for row in static('CAMERA'):
    tag,*data=row.split()
    cam[tag]=list(map(float,data))
for row in static('SLOT'):
    tag,*data=row.split()
    slots[tag].append(tuple(map(float,data)))
for row in moving('ROOT'):
    tag,*data=row.split()
    poses[tag]=list(map(float,data))
assert len(static('HEIGHT'))==144
assert all(abs(float(row.split()[-1])-.7)<.0001 for row in static('HEIGHT'))
assert len(static('MOUNT'))==72 and len(moving('POINT'))==36
static_error=max(float(row.split()[-1]) for row in static('MOUNT'))
moving_error=max(float(row.split()[-1]) for row in moving('POINT'))
assert static_error<.0004 and moving_error<.0004
assert len(slots)==len(cam)==16 and len(poses)==8
for tag in slots:
    assert sorted(slots[tag])==sorted(slots['BASE_8_BODY'])
def img(folder,tag):
    with Image.open(folder/'frames'/f'{tag}.png') as im:
        return im.convert('RGB')
def diff(folder,a,b):
    images=(np.asarray(img(folder,k),dtype=np.int16) for k in (a,b))
    aa,bb=images
    change=np.max(np.abs(aa-bb),axis=2)
    ys,xs=np.where(change>=16)
    return {'ge16_count':len(ys),'changed_count':int((change!=0).sum()),
            'ge16_bbox_xyxy':[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1] if len(xs) else None}
visual={}
for z in (8,18,55,105):
    tags=[f'{label}_{z}_{mode}' for label in ('BASE','V10') for mode in ('BODY','GEAR')]
    assert all(cam[tag]==cam[tags[0]] for tag in tags)
    assert cam[tags[0]][-1]==z
    visual[str(z)]={'gear_baseline':diff(out,*tags[:2]),'gear_v10':diff(out,*tags[2:]),
                    'v10_geometry_delta':diff(out,tags[0],tags[2]),'camera':cam[tags[0]]}
steps={}
for i in range(1,5):
    a,b=f'P{i}_BODY',f'P{i}_GEAR'
    assert poses[a]==poses[b]
    time,x,z,eta=poses[a]
    steps[i]={'actor_time_s':time,'root_xz':[x,z],'route_eta_s':eta,'gear_delta':diff(walk,a,b)}
assert all(steps[i]['route_eta_s']>steps[i+1]['route_eta_s'] for i in range(1,4))
distance=float(np.linalg.norm(np.array(steps[4]['root_xz'])-steps[1]['root_xz']))
assert distance>1.5
(out/'RESULTS.json').write_text(json.dumps({'angles':visual,'steps':steps,'movement_span_h':distance,
    'static_point_error_h':static_error,'moving_point_error_h':moving_error,
    'static_point_reads':72,'moving_point_reads':36,'frames':{'static':static_frames,'walk':move_frames}},
    indent=2)+'\n',encoding='utf-8')
font=lambda size:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size)
def draw_text(canvas,x,y,text,size):
    ImageDraw.Draw(canvas).text((x,y),text,fill='#233834',font=font(size))
def board(folder,title,columns,labels,name):
    result=Image.new('RGB',(1194,112+202*len(labels)),'#f4eee4')
    draw_text(result,22,12,title,27)
    draw_text(result,22,52,'裁片统一放大 2 倍。原始 1280×720 帧保留在证据目录。',16)
    for col,(header,rect,tags) in enumerate(columns):
        x=107+col*270
        draw_text(result,x,83,header,17)
        for row,tag in enumerate(tags):
            shot=img(folder,tag).crop(rect).resize((256,192),Image.Resampling.NEAREST)
            result.paste(shot,(x,111+row*202))
    for row,label in enumerate(labels):
        draw_text(result,14,192+row*202,label,16)
    result.save(out/name)
def rect(change,default):
    box=change['ge16_bbox_xyxy']
    if box:
        x=(box[0]+box[2])//2
        y=(box[1]+box[3])//2
    else:
        x,y=default
    return x-64,y-48,x+64,y+48
cols=[(f'{z} 档',rect(visual[str(z)]['gear_v10'],(640,360)),
       (f'V10_{z}_BODY',f'V10_{z}_GEAR')) for z in (8,18,55,105)]
board(out,'长枪兵 v10 · 指挥镜头持具对照',cols,('空手','单手试装'),'COMMAND_COMPARE.png')
cols=[(f'{steps[i]["actor_time_s"]:.3f} s',rect(steps[i]['gear_delta'],(640,360)),(f'P{i}_BODY',f'P{i}_GEAR')) for i in range(1,5)]
board(walk,'长枪兵 v10 · 调队路线实拍',cols,('空手','单手试装'),'WALK_COMPARE.png')
print('static',[(z,visual[str(z)]['gear_v10']['ge16_count']) for z in (8,18,55,105)],
      'route span',round(distance,5),'mount errors',static_error,moving_error)
