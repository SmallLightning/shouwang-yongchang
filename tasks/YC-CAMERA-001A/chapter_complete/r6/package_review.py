"""Produce review artifacts exclusively from this candidate's completed Dora sessions."""
import csv
from pathlib import Path
import numpy as np
from inventory import R,T,A,sha

def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as stream:return list(csv.DictReader(stream))

def write(name,head,records):
    with (R/name).open('w',encoding='utf-8-sig',newline='') as stream:
        w=csv.writer(stream);w.writerow(head);w.writerows(records)

def latest(mode):
    runs=[d for d in (R/'evidence').glob(mode+'-*') if (d/'result.log').is_file() and (d/'result.log').read_text(encoding='utf-8-sig').startswith('true')]
    return max(runs,key=lambda d:(d/'result.log').stat().st_mtime_ns)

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

def hashes():
    def records():
        for p in sorted(R.rglob('*')):
            if p.is_file() and not set(p.relative_to(R).parts)&{'_runtime','__pycache__'} and p.name!='FILES_SHA256.csv':
                yield p.relative_to(R).as_posix(),p.stat().st_size,sha(p)
    write('FILES_SHA256.csv',['file','bytes','sha256'],records())

