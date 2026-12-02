"""Build review tables from successful local Dora runs and the approved catalog."""
import csv,json,re,sys,hashlib
from pathlib import Path
import numpy as np
from inventory import R,T,A,digest,write
E=R/'evidence'
def latest(mode):
    candidates=sorted(E.glob(mode+'-*'),key=lambda p:(p/'result.log').stat().st_mtime_ns if (p/'result.log').exists() else 0,reverse=True)
    return next(p for p in candidates if (p/'result.log').exists() and (p/'result.log').read_text().startswith('true'))
def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def filelist():
    def files():
        for p in sorted(R.rglob('*')):
            if p.is_file() and not set(p.relative_to(R).parts).intersection({'_runtime','__pycache__'}) and p.name not in {'FILES_SHA256.csv','ProcessAudio.obj'}:
                yield p.relative_to(R).as_posix(),p.stat().st_size,digest(p)
    write('FILES_SHA256.csv',['file','bytes','sha256'],files())
def audio():
    audioRows=[];seen={};semantic={};semNative={}
    manifests={}
    for s in (A/'logs/SHA256SUMS.txt').read_text(encoding='utf-8-sig').splitlines():
        h,p=s.strip().split(None,1);manifests[p]=h.lower()
    for mode in ('filmFinal','worldFilm','combatFilm','paceTiming','checks','chapterUITest','campaignTest','cueAudit','soundAudit'):
        d=latest(mode)
        log=d/('engine.log' if mode=='soundAudit' else 'chapter.log')
        content=log.read_text(encoding='utf-8',errors='replace')
        for id,status in re.findall(r'audio_native (\w+) (\w+)',content):
            if status=='playing':seen.setdefault(id,[]).append(log.relative_to(R).as_posix())
        for id,status in re.findall(r'cue (\w+) (\w+) at',content):
            semantic.setdefault(id,set()).add(status)
            if status=='playing':semNative[id]=log.relative_to(R).as_posix()
    catalog=(A/'docs/ASSET_CATALOG.md').read_text(encoding='utf-8-sig')
    bindings=dict(re.findall(r'(\w+)="([^"]+\.wav)"',(R/'AudioBindings.lua').read_text(encoding='utf-8')))
    alias=dict(re.findall(r'(\w+)="(\w+)"',(R/'ChapterAudioRouter.lua').read_text(encoding='utf-8').split('local beds=')[0]))
    for id,p in bindings.items():
        v=re.search(re.escape('`'+p+'`')+r'.*?\| (v[\d.]+) \|',catalog)[1]
        approved='v0.1_draft_replaceable' if id in ('MUS_THEME_WANG','MUS_THEME_BATTLE') else 'approved_package'
        status='disabled_by_policy' if id=='AMB_BIRDS_NATURAL' else 'playback_verified' if id in seen else 'reserved'
        audioRows.append(['asset',id,id,p,manifests[p],v,approved,status,' | '.join(seen.get(id,[])),''])
    for old in rows(T.parent/'AUDIO_CUE_PLACEMENT.csv'):
        id=old['cue_id'];mapped=alias.get(id,id)
        if mapped.startswith('SFX_UI_') and mapped[4:] in bindings:mapped=mapped[4:]
        p=bindings.get(mapped,'')
        yes=id in semNative
        audioRows.append(['chapter_event',id,mapped if p else '',p,manifests.get(p,''),'','',('playback_verified' if yes else 'reserved'),semNative.get(id,''),old['trigger_event']])
    write('AUDIO_CUE_PLACEMENT.csv',['record_type','cue_id','asset_id','catalog_path','source_sha256','asset_version','asset_status','playback_status','native_evidence','trigger'],audioRows)
    return [x[1] for x in audioRows if x[0]=='asset' and x[7]=='reserved'],sum(x[0]=='asset' and x[7]=='playback_verified' for x in audioRows)
def pace():
    d=latest('paceTiming');old=next((T/'r2/evidence').glob('paceFinal-*/pace.csv'))
    data=[];summary=[]
    for version,p in [('R2',old),('R3',d/'pace.csv')]:
        records=rows(p);assert [int(x['step']) for x in records]==list(range(15))
        sums={k:sum(float(x[k]) for x in records) for k in ('distance_H','walking_s','cinema_s','interaction_s','battle_s','wait_s')}
        total=sum(sums.values())-sums['distance_H'];summary.append(dict(version=version,**sums,total=total,walk_pct=100*sums['walking_s']/total))
        for i,x in enumerate(records):
            leg=sum(float(x[k]) for k in ('walking_s','cinema_s','interaction_s','battle_s','wait_s'))
            data.append([version,records[i-1]['target'] if i else 'title',*x.values(),round(leg,3),round(float(x['walking_s'])/leg,5) if leg else 0,round(sums['walking_s']/total,5),0,p.relative_to(T).as_posix()])
    write('PACING_AUDIT.csv',['version','from',*records[0].keys(),'leg_s','leg_walk_share','chapter_walk_share','optional_interactions','source_in_chapter_complete'],data)
    return summary
def perf():
    d=latest('combatAudit');data=rows(d/'frametimes.csv');table=[]
    mem=rows(d/'memory.csv');peak=max(int(x['private_bytes']) for x in mem)/1048576
    for view in ('low','high'):
        q=[x for x in data if x['view']==view];ms=np.array([float(x['wall_ms']) for x in q])
        table.append([view,1920,1080,len(q),round(1000/ms.mean(),2),*map(lambda n:round(float(n),3),np.percentile(ms,[50,95,99])),round(float(ms.max()),3),min(int(x['draw_calls']) for x in q),max(int(x['draw_calls']) for x in q),max(int(x['enemies']) for x in q),max(int(x['allies']) for x in q),round(peak,1),d.name])
    write('performance.csv',['view','buffer_width','buffer_height','frames','fps','p50_ms','p95_ms','p99_ms','max_ms','min_draw_calls','max_draw_calls','peak_live_enemies','peak_available_allies','process_peak_private_MiB','run'],table)
    return table
if __name__=='__main__':
    if sys.argv[-1]=='hash':filelist()
    else:print(json.dumps(dict(audio=audio(),pace=pace(),perf=perf()),ensure_ascii=False,indent=2))