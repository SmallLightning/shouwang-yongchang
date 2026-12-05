"""Describe projected lower-body widths over bands. Pixel landmarks are diagnostic only."""
from pathlib import Path
from PIL import Image
import numpy as np,json,sys,csv,statistics
repo,work=map(Path,sys.argv[1:]);ref=Image.open(repo/'asset_records/models/3D-SOL-003_v01/REFERENCE_MAIN_DRAFT_v01.png').convert('RGB')
cap=json.loads((work/'CAPTURE_EVIDENCE.json').read_bytes());modes=['BASE','POSE','PANTS','PANTSPOSE','CLOTH','BOTH']
def measure(mask,top,height,center,offset=0):
 data={}
 for fr in list(range(72,85))+list(range(92,99)):
  y=int(round(top+(height-1)*fr/100))
  inds=np.flatnonzero(mask[y]);l=inds[inds<center];r=inds[inds>=center]
  if len(l)==0 or len(r)==0:raise ValueError((fr,center))
  data[fr]=dict(y=y,outer=(r[-1]-l[0]+1)/height,left_width=(l[-1]-l[0]+1)/height,
   right_width=(r[-1]-r[0]+1)/height,inner_gap=(r[0]-l[-1]-1)/height)
 return data
reference=np.array(ref).mean(2);rows={}
for th in [125,145,165]:rows['REF'+str(th)]=measure(reference[:,115:381]<th,25,467,247-115)
empty=np.array(Image.open(work/'frames/FRONT_EMPTY.png').convert('RGB')).astype(int)
for k in modes:
 a=np.array(Image.open(work/'frames'/('FRONT_'+k+'.png')).convert('RGB')).astype(int)
 mask=np.abs(a-empty).max(2)>=16;dat=cap['front_lower_body'][k];rows[k]=measure(mask,dat['top'],dat['body_height'],540)
with (work/'SILHOUETTE_ROWS.csv').open('w',newline='',encoding='utf8') as f:
 writer=csv.writer(f);writer.writerow(['state','row_percent','y','outer_span_height','left_span_height','right_span_height','inner_gap_height'])
 for k,rr in rows.items():
  for fr,v in rr.items():writer.writerow([k,fr,*v.values()])
summ={}
for name,rr in rows.items():
 summ[name]={}
 for band,group in [('thigh',range(72,85)),('shoe',range(92,99))]:
  summ[name][band]={m:round(statistics.median(rr[i][m] for i in group),6) for m in ('outer','left_width','right_width','inner_gap')}
  if name in modes:
   summ[name][band]['outer_span_mean_absolute_error_to_REF145']=round(statistics.mean(abs(rr[i]['outer']-rows['REF145'][i]['outer']) for i in group),6)
out={'scope':'Front-camera normalized outer span across rows 72 to 84 and 92 to 98 percent of body height; bands give medians and mean absolute outer-width error to reference (different projection). Not a physical or completion threshold. Gap uses centerline; sparse breaks inside a leg not interpreted as actual gaps. Reference dark thresholds 125/145/165, runtime uses difference >=16 to empty frame.','results':summ}
(work/'SILHOUETTE_BANDS.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8');print({k:(v['thigh']['outer'],v['shoe']['outer']) for k,v in summ.items()})

