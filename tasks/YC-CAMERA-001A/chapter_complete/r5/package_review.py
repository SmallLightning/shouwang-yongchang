"""Produce review artifacts exclusively from this candidate's completed Dora sessions."""
import csv
import json
import re
import sys
from pathlib import Path
from collections import Counter
import numpy as np
from PIL import Image
from inventory import R,T,A,sha

def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as stream:return list(csv.DictReader(stream))

def write(name,head,records):
    with (R/name).open('w',encoding='utf-8-sig',newline='') as stream:
        w=csv.writer(stream);w.writerow(head);w.writerows(records)

def latest(mode):
    runs=[d for d in (R/'evidence').glob(mode+'-*') if (d/'result.log').is_file() and (d/'result.log').read_text(encoding='utf-8-sig').startswith('true')]
    return max(runs,key=lambda d:(d/'result.log').stat().st_mtime_ns)

def screens():
    geom=[]
    for mode,w in [('reviewHD',1280),('reviewFHD',1920),('reviewQHD',2560)]:
        d=latest(mode); rects=rows(d/'rects.csv')
        for x in rects:
            left,top,right,bottom=map(float,[x[a] for a in ['left','top','right','bottom']])
            assert 0<=left<right<=float(x['visual_width'])+1 and 0<=top<bottom<=float(x['visual_height'])+1,(mode,x)
        print(mode,len(rects),'in viewport',d.name)
        groups={}
        for x in rects:groups.setdefault(x['screen'],[]).append(x)
        for page,items in groups.items():
            for i,a in enumerate(items):
                for b in items[i+1:]:
                    ox=min(float(a['right']),float(b['right']))-max(float(a['left']),float(b['left']))
                    oy=min(float(a['bottom']),float(b['bottom']))-max(float(a['top']),float(b['top']))
                    assert ox<1 or oy<1,(mode,page,a['control'],b['control'])
            geom.append([mode,page,len(items),d.name])
        for f in sorted([*d.glob('ui-*.tga'),d/'vfx-slash.tga']):
            with Image.open(f) as im:
                assert im.size==(w,w*9//16)
                suffix='' if w==1920 else '-'+mode[6:]
                im.save(R/'review'/(('ui-battle-live' if f.stem=='vfx-slash' else f.stem)+suffix+'.png'))
    write('viewport_checks.csv',['run_mode','screen','visible_button_rects','run'],geom)

def performance():
    d=latest('combatAudit')
    data=rows(d/'frametimes.csv');mem=rows(d/'memory.csv')
    peak=max(int(x['private_bytes']) for x in mem)/1048576
    report=[]
    for view in ('low','high'):
        q=[x for x in data if x['view']==view]
        ms=np.array([float(x['wall_ms']) for x in q])
        report.append([view,1920,1080,len(q),round(1000/ms.mean(),2),*map(lambda n:round(float(n),3),np.percentile(ms,[50,95,99])),round(float(max(ms)),3),max(int(x['draw_calls']) for x in q),max(int(x['enemies']) for x in q),max(int(x['allies']) for x in q),round(peak,1),d.name])
    write('performance.csv',['view','buffer_width','buffer_height','frames','fps','p50_ms','p95_ms','p99_ms','max_ms','peak_draw_calls','peak_live_enemies','peak_available_allies','process_peak_private_MiB','run'],report)
    print(report)

def sound():
    catalog=(A/'docs/ASSET_CATALOG.md').read_text(encoding='utf-8-sig')
    native={};cues={}
    for d in sorted((R/'evidence').glob('*')):
        if not (d/'result.log').exists() or not (d/'result.log').read_text().startswith('true'):continue
        for n in ('chapter.log','settings.log','pointer.log','engine.log'):
            p=d/n
            if not p.is_file():continue
            for line in p.read_text(encoding='utf-8',errors='replace').splitlines():
                for id in re.findall(r'audio_native ([A-Z0-9_]+) playing',line):native.setdefault(id,p.relative_to(R).as_posix())
                for id in re.findall(r'cue ([A-Z0-9_]+) (?:playing|same_theme) ',line):cues.setdefault(id,p.relative_to(R).as_posix())
    active={};out=[]
    for line in catalog.splitlines():
        parts=[p.strip().strip('`') for p in line.strip().strip('|').split('|')]
        if not parts[0].endswith('.wav') or not (A/parts[0]).exists() or 'archive/' in parts[0]:continue
        path,id,_,version=parts[:4];status='playback_verified' if id in native else 'reserved'
        if id.endswith('_DRAFT'):status='archive_excluded'
        if id=='AMB_BIRDS_NATURAL':status='disabled_by_policy'
        active[id]=(path,sha(A/path),version)
        out.append(['asset',id,id,*active[id],status,native.get(id,''),''])
    assert len(active)==59
    for old in rows(T/'r3/AUDIO_CUE_PLACEMENT.csv'):
        if old['record_type']!='chapter_event':continue
        id=old['cue_id'];asset=id if id in active else old['asset_id']
        out.append(['chapter_event',id,asset,*active.get(asset,('','','')),'playback_verified' if id in cues else 'reserved',cues.get(id,''),old['trigger']])
    write('AUDIO_CUE_PLACEMENT.csv',['record_type','cue_id','asset_id','catalog_path','sha256','asset_version','playback_status','native_evidence','trigger'],out)
    print(Counter(x[6] for x in out if x[0]=='asset'))

def hashes():
    def records():
        for p in sorted(R.rglob('*')):
            if p.is_file() and not set(p.relative_to(R).parts)&{'_runtime','__pycache__'} and p.name!='FILES_SHA256.csv':
                yield p.relative_to(R).as_posix(),p.stat().st_size,sha(p)
    write('FILES_SHA256.csv',['file','bytes','sha256'],records())

if __name__=='__main__':
    if sys.argv[-1]=='hash':hashes()
    else:screens();performance();sound()
