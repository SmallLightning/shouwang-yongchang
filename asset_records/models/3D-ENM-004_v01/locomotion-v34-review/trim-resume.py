"""Restore clearance in the short right-cloth turn of the first recovery."""
import json
from math import cos,pi
from pathlib import Path
import sys
p=Path(sys.argv[1])
data=json.loads((p/'resume-candidate.bbmodel').read_bytes())
clip=next(x for x in data['animations'] if x['name']=='Resume_Abort_Early_DRAFT')
track=next(x for x in clip['animators'].values() if x['name']=='SkirtR')
for key in track['keyframes']:
    fraction=(float(key['time'])/clip['length']-.077)/.018
    if key['channel']=='rotation' and abs(fraction)<1:
        u=(1+cos(pi*fraction))*.5
        values=key['data_points'][0]
        for field,angle in (('x',-.85),('z',1.75)):
            values[field]=f"{float(values[field])+u*angle:.10f}"
with (p/'resume-checked.bbmodel').open('x',encoding='utf-8') as f:
    json.dump(data,f,ensure_ascii=False,separators=(',',':'))