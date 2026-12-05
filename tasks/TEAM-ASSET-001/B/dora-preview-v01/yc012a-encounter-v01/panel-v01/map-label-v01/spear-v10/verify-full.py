"""Validate actual frame deltas, logical-to-physical projection and real entry input traces."""
import hashlib,json,math,re,subprocess,sys
from pathlib import Path

from PIL import Image,ImageDraw,ImageFont
import numpy as np

repo,out=map(Path,sys.argv[1:])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def records(log,tag):
    return re.findall(r'\[YCFULL\] '+tag+r' ([^\r\n]+)',log)
def array(path):
    with Image.open(path) as image:
        return np.asarray(image.convert('RGB'))
def parse_labels(log):
    result={}
    for row in records(log,'LABEL'):
        tag,role,kind,rx,ry,x,y,selected,name=row.split(maxsplit=8)
        role=int(role)
        result.setdefault(tag,{})[role]={'kind':kind,'anchor':[float(rx),float(ry)],
            'top_left':[float(x),float(y)],'selected':selected=='true','name':name,
            'size':[192 if kind=='panel' else 112,29]}
    return result

file='tasks/YC-012A/march.lua'
results={}
for mode in ('fhd','hd'):
    group=out/mode
    log=(group/'DORA_FULL.txt').read_text(encoding='utf-8')
    assert re.search(r'\[YCFULL\] DONE 8',log)
    rw,rh,uw,uh,ww,wh,bw,bh=map(float,records(log,'SIZES')[0].split())
    assert (ww,wh)==(bw,bh)==(rw,rh)
    factor=np.array([rw/uw,rh/uh])
    labels=parse_labels(log)
    panel={r.split()[0]:list(map(float,r.split()[1:])) for r in records(log,'PANEL')}
    assert len(panel)==8
    commands={}
    for row in records(log,'CLICK'):
        tag,x,y,old,new,before,after=row.split()
        commands[tag]={'physical_xy':[float(x),float(y)],'selection':[int(old),int(new)],'orders':[int(before),int(after)]}
    guard,pick,order=(commands[k] for k in ('PANEL_GUARD_55','PICK_SPEAR_105','ORDER_WATER_55'))
    assert guard['selection']==[1,1] and guard['orders']==[2,2]
    vx,vy=np.array(guard['physical_xy'])/factor
    ux,uy,uxw,uyh=panel['B_55_LABELS']
    assert ux<=vx<ux+uxw and uy<=vy<uy+uyh
    assert pick['selection']==[1,2] and pick['orders']==[2,2]
    assert order['selection']==[2,2] and order['orders']==[2,1]
    assert labels['C_55_SPEAR_PANEL'][2]['selected'] and labels['F_105_SPEAR_CLICK'][2]['selected']
    assert labels['C_55_SPEAR_PANEL'][2]['name'].startswith('枪队2')
    assert set(labels['F_105_SPEAR_CLICK'])==({1,2,3,4} if mode=='fhd' else {1,2,4})
    error=np.linalg.norm(np.array(labels['F_105_SPEAR_CLICK'][2]['anchor'])*factor-pick['physical_xy'])
    assert error<.01
    states={}
    for row in records(log,'STATE'):
        tag,chosen,orders,phase,clock,eta,x,z,cx,zoom=row.split()
        states[tag]={'selected':int(chosen),'orders':int(orders),'phase':phase,'clock_s':float(clock),
                     'eta_s':float(eta),'root_xz':list(map(float,(x,z))),'cam_x':float(cx),'zoom':float(zoom)}
    start,end=(states[r] for r in ('G_ROUTE_BEGIN','H_ROUTE_MOVING'))
    assert start['selected']==end['selected']==2 and start['phase']==end['phase']=='交战'
    assert start['clock_s']==0 and end['clock_s']==2.4 and abs(start['eta_s']-end['eta_s']-2.4)<1e-5
    manifest=json.loads((group/'INPUTS.json').read_bytes())
    assert len(manifest['game_files'])==262 and manifest['spearman']['sha256']==sha(repo/manifest['spearman']['source'])
    assert manifest['candidate_files']['map-selection-overlay.lua']==sha(out/'map-selection-overlay.lua')
    march=subprocess.check_output(['git','-C',str(repo),'show',manifest['game_commit']+':'+file])
    assert hashlib.sha256(march).hexdigest()==manifest['game_files']['march.lua']
    pairs=re.findall(rb'\["points"\]=\{\{([0-9.,-]+)\},\{([0-9.,-]+)\}',march)
    p=np.array(start['root_xz'])
    follow=[]
    for a,b in pairs:
        aa,bb=(np.array(list(map(float,v.decode().split(',')))) for v in (a,b))
        if np.linalg.norm(aa-p)<1e-5:
            dv=bb-aa
            follow.append(aa+dv/np.linalg.norm(dv)*2.45*end['clock_s'])
    route_error=min(np.linalg.norm(vec-end['root_xz']) for vec in follow)
    assert route_error<1e-4
    distance=math.dist(start['root_xz'],end['root_xz'])
    assert abs(distance-5.88)<1e-4
    moved=[labels[k][2]['anchor'] for k in ('G_ROUTE_BEGIN','H_ROUTE_MOVING')]
    assert math.dist(*moved)>30
    frames={}
    for tag in states:
        paths=(group/'full'/f'{tag}_FULL.tga',group/'world'/f'{tag}.png')
        frames[tag]=[{'sha256':sha(p)} for p in paths]
        assert array(paths[0]).shape[:2]==(int(rh),int(rw))
    diffs={}
    for a,b in (('A_55_BASE','B_55_LABELS'),('D_105_BASE','E_105_LABELS')):
        assert np.array_equal(array(group/'world'/f'{a}.png'),array(group/'world'/f'{b}.png'))
        x,y=(array(group/'full'/f'{t}_FULL.tga') for t in (a,b))
        changed=np.any(x!=y,axis=2)
        mask=np.zeros(changed.shape,dtype=bool)
        for label in labels[b].values():
            x0,y0=(np.array(label['top_left'])*factor).astype(int)
            width,height=np.ceil(np.array(label['size'])*factor).astype(int)
            mask[max(y0-6,0):y0+height+6,max(x0-6,0):x0+width+6]=True
        outside=np.count_nonzero(changed & ~mask)
        assert outside==0,(mode,a,b,outside)
        diffs[b]={'changed_pixels':int(changed.sum()),'outside_overlay':int(outside)}
    results[mode]={'physical_size':[int(rw),int(rh)],'logical_size':[int(uw),int(uh)],'events':commands,
        'labels':labels,'panel_bounds_logical':panel,'click_anchor_distance_px':float(error),
        'states':states,'label_anchor_travel_logical_px':math.dist(*moved),'route_distance_h':distance,
        'max_route_position_error_h':float(route_error),'overlay_only_pairs':diffs,'frames':frames}
before=(out/'DORA_BEFORE.txt').read_text(encoding='utf-8')
before_pick=next(r.split() for r in records(before,'CLICK') if r.startswith('PICK_SPEAR_105'))
before_tag=parse_labels(before)['F_105_SPEAR_CLICK'][2]
before_error=math.dist([q*1.5 for q in before_tag['anchor']],list(map(float,before_pick[1:3])))
assert before_error>400
(out/'RESULTS.json').write_text(json.dumps({'before_fhd_anchor_error_px':before_error,'after':results},
    indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
font=lambda n:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
def board(items,title,destination):
    sheet=Image.new('RGB',(1326,482),'#f4eee4')
    draw=ImageDraw.Draw(sheet)
    draw.text((24,14),title,fill='#21342c',font=font(28))
    for i,(text,piece) in enumerate(items):
        at=20+i*650
        draw.text((at,70),text,fill='#21342c',font=font(18))
        with Image.open(piece) as im:
            img=im.convert('RGB')
            img.thumbnail((636,368),Image.Resampling.LANCZOS)
            sheet.paste(img,(at,100))
    sheet.save(destination)
board((('修正前 · 1920×1080',out/'FHD_BEFORE.png'),('修正后 · 1920×1080',out/'fhd/full/F_105_SPEAR_CLICK_FULL.tga')),
      '指挥全览 105 档 · 枪队标注坐标修正',out/'LABEL_CORRECTION.png')
board((('右键下达调往水岸',out/'fhd/full/G_ROUTE_BEGIN_FULL.tga'),('2.4 秒后 · 标记随队移动',out/'fhd/full/H_ROUTE_MOVING_FULL.tga')),
      '55 档 · 原调队路线与枪队提示',out/'ROUTE_COMPARE.png')
print('before error',before_error)
for key,row in results.items():
    print(key,row['click_anchor_distance_px'],row['route_distance_h'],row['overlay_only_pairs'])
