from pathlib import Path
import sys, hashlib, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
repo=Path(sys.argv[1]).resolve(); out=Path(sys.argv[2]).resolve()
assert out.drive.upper()=='D:' and out!=repo and out.exists()
A=repo/'asset_records/models/3D-SOL-003_v01'
D=repo/'tasks/TEAM-ASSET-001/B/dora-preview-v01/readability-v01/equipped-v01'
inputs={}
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def add(p):
    inputs[str(p.relative_to(repo)).replace('\\','/')]=digest(p); return p
def img(p): return Image.open(add(p)).convert('RGB')
meta=json.loads(add(D/'EQUIPPED_READABILITY.json').read_text('utf-8-sig')); inp=json.loads(add(D/'INPUTS.json').read_text('utf-8-sig'))
for role in ('3D-SOL-003','3D-ENM-001'):
    src=inp['roles'][role]; assert digest(add(repo/src['actor_repo_path']))==src['actor_sha256']
prior=repo/'tasks/TEAM-ASSET-001/B/published-review-20261205/appearance'
for name in ['REPORT.md','SOL003_DESIGN_VS_DORA.jpg','dora-frames/SOL003_FRONT_STANCE.png','CAPTURED_STANCE_POSE.json']: add(prior/name)
add(D/'REPORT.md'); add(repo/'tasks/TEAM-ASSET-001/B/PRODUCTION.md'); add(A/'REPORT.md')
ref=img(A/'REFERENCE_MAIN_DRAFT_v01.png'); cloth=img(A/'REFERENCE_DETAIL_CLOTH_CAPE_DRAFT_v01.png'); model=img(A/'assembly/R1_REST_DRAFT_v01.png')
assert ref.size==cloth.size==(1774,887) and model.size==(442,564)
def ranges(im, x0,x1,top,bottom):
    a=np.asarray(im); stats={}
    for name,f in [('左右上袖合计外跨',.37),('大腿段双腿总跨',.74),('脚段双鞋总跨',.96)]:
        y=round(top+f*(bottom-top)); st={}
        for threshold in [125,145,165]:
            xs=np.flatnonzero(a[y,x0:x1,:].mean(axis=-1)<threshold)+x0
            width=int(xs[-1]-xs[0]+1); st[threshold]={'row_y':y,'x_inclusive':[int(xs[0]),int(xs[-1])],'px':width,'share_of_full_height':round(width/(bottom-top+1),4)}
        stats[name]=st
    return stats
ratios={'reference':ranges(ref,115,380,25,491),'model':ranges(model,59,162,17,264)}
W,H=1440,1040
paper='#F7F5F0'; ink='#19302E'; accent='#0D6865'; muted='#536060'; box='#FFFFFF'
board=Image.new('RGB',(W,H),paper); dr=ImageDraw.Draw(board)
fonts={}
def f(n,b=False):
    key=n,b
    if key not in fonts: fonts[key]=ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc' if b else 'msyh.ttc'),n)
    return fonts[key]
def label(x,y,s,n=17,color=ink,b=False): dr.text((x,y),s,fill=color,font=f(n,b))
def card(boxxy): dr.rounded_rectangle(boxxy,radius=12,fill=box,outline='#CFD5CF',width=1)
def cropfit(im,src,ctr,height,filter,limit):
    tile=im.crop(src)
    scale=min(height/tile.height,limit/tile.width)
    tile=tile.resize((round(scale*tile.width),round(scale*tile.height)),filter)
    board.paste(tile,(ctr[0]-tile.width//2,ctr[1]-tile.height//2))
label(35,18,'刀盾兵的宽稳轮廓在远景里还剩多少？',33,ink,True)
label(36,70,'3D-SOL-003　/　设计候选 v01、R1 装配实拍、Dora 双机位取证　/　首轮角色外观诊断',18,muted)
for x,w in [(32,325),(372,325),(712,325),(1052,356)]:card((x,116,x+w,541))
label(49,130,'01　设计总览 · 正面',19,accent,True)
label(389,130,'02　R1 装配 · 正面',19,accent,True)
label(729,130,'03　服装板 · 肩袖',19,accent,True)
label(1069,130,'04　R1 装配 · 斜侧',19,accent,True)
near_crops={'reference_front':[110,14,382,504],'R1_front':[56,10,166,272],'cloth_shoulder':[338,551,592,817],'R1_three_quarters':[55,310,170,554]}
L=Image.Resampling.LANCZOS;N=Image.Resampling.NEAREST
cropfit(ref,near_crops['reference_front'],(194,336),319,L,291)
cropfit(model,near_crops['R1_front'],(534,336),319,N,291)
cropfit(cloth,near_crops['cloth_shoulder'],(874,336),284,L,287)
cropfit(model,near_crops['R1_three_quarters'],(1230,336),313,N,300)
for x,s in [(49,'展开的袖、裤和双鞋'),(389,'同图高展示，姿势有别'),(729,'短褐袖分层外展'),(1069,'方直袖缘和细长裤腿')]:label(x,498,s,16,muted)
label(34,558,'15 档指挥远景',24,ink,True)
label(243,564,'每格都取自对应原始 GEAR 帧。左图为 1∶1 裁片，右图为 5 倍最近邻放大。',17,muted)
measurement={}
for vi,view in enumerate(['FAR15','FAR15_REAR']):
    entry=meta['measurements'][view]
    frames={}
    for st in ['EMPTY','BARE','GEAR']:
        key=view+'_'+st; p=D/'frames'/(key+'.png'); assert digest(p)==meta['frames'][key]['sha256']
        frames[st]=np.asarray(img(p))
    def mask(st):return np.abs(frames[st].astype('i2')-frames['EMPTY'].astype('i2')).max(axis=2)>=meta['threshold']
    bare, gear=mask('BARE'),mask('GEAR')
    xs=np.flatnonzero(bare.any(axis=0)); spans=np.split(xs,np.flatnonzero(np.diff(xs)>5)+1);assert len(spans)==4
    splits=[0,*[(int(l[-1])+int(r[0]))//2 for l,r in zip(spans,spans[1:])],bare.shape[1]]
    sectors=dict(zip(entry['order'],zip(splits[:-1],splits[1:])))
    for ri,role in enumerate(['3D-SOL-003','3D-ENM-001']):
        col=vi*2+ri; x=32+344*col
        card((x,613,x+333,905))
        l,r=sectors[role]; ys,xs=np.where(gear[:,l:r]); xs=xs+l
        bounds=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)]
        w,h=bounds[2]-bounds[0],bounds[3]-bounds[1]; assert [w,h]==entry['by_role'][role]['equipped_w_h_px']
        # Make crops equal in size and center on bounding box; ensure no neighboring actors.
        cx=(bounds[0]+bounds[2])//2; cy=(bounds[1]+bounds[3])//2
        crop=(cx-18,cy-20,cx+18,cy+20); ax,ay,bx,by=crop
        all_mask=gear[ay:by,ax:bx]; assert int(all_mask.sum())==len(xs)
        tile=Image.fromarray(frames['GEAR'][ay:by,ax:bx,:]); assert tile.size==(36,40)
        left=(x+22,734);right=(x+116,674)
        board.paste(tile,left);board.paste(tile.resize((180,200),N),right)
        assert np.array_equal(np.asarray(board.crop((left[0],left[1],left[0]+36,left[1]+40))),np.asarray(tile))
        assert np.array_equal(np.asarray(board.crop((right[0],right[1],right[0]+180,right[1]+200)))[::5,::5],np.asarray(tile))
        label(x+15,624,('前斜' if vi==0 else '相反侧')+' · '+('持盾友军' if ri==0 else '空手敌兵'),19,accent,True)
        label(x+19,784,'原像素',14,muted);label(x+17,874,f'{w} × {h} 像素轮廓',15,muted)
        measurement[view+'_'+role]={'source_bbox_xyxy_exclusive':bounds,'native_crop_xyxy_exclusive':crop,'bbox_w_h':[w,h],'source_frame_sha256':meta['frames'][view+'_GEAR']['sha256'],'placement_original_xy':left,'placement_5x_xy':right}
label(36,934,'可见差异',20,accent,True)
label(160,934,'设计稿的短袖外展、宽裤和鞋距在当前装配上明显收窄。优先在同姿正视复核下身和袖层。',19)
label(160,980,'已有远景盲辨未稳定分出友敌。画面不能证明问题唯一来自肩部，也不能据此推定物理重心。',17,muted)
board.save(out/'DISTANCE_COMPARISON.png')
result={'inputs_sha256':inputs,'source_commit_of_far_render_inputs':inp['published_head'],'dora':meta['engine'],'fixed_idle_seconds':meta['frozen_idle_seconds'],'near_crops_xyxy':near_crops,'manual_headtop_to_sole_inclusive':{'reference':[25,491],'model':[17,264]},'screen_spans_thresholds_arithmetic_mean_rgb':ratios,'far_crops':measurement,'output_sha256':digest(out/'DISTANCE_COMPARISON.png')}
(out/'EVIDENCE.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
# Same file for the two dimensional source mask results, no subjective labeling is used.
print(json.dumps({'ratios145':{k:{n:vals[145]['share_of_full_height'] for n,vals in v.items()} for k,v in ratios.items()},'bounds':{k:v['bbox_w_h'] for k,v in measurement.items()},'out':result['output_sha256']},ensure_ascii=False))
