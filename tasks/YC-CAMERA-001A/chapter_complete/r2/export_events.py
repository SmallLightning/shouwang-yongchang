"""Export the editable event table for Lua and for art, sound and gameplay review."""
from pathlib import Path
import json,csv
root=Path(__file__).resolve().parent
events=json.loads((root/'road_events.json').read_text('utf-8'))
assert len({e[0] for e in events})==len(events)
(root/'RoadData.lua').write_text('return {\n'+'\n'.join('{'+','.join(json.dumps(v,ensure_ascii=False) for v in row)+'},' for row in events)+'\n}',encoding='utf-8')
with (root/'WORLD_EVENT_MANIFEST.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['event_id','activity','route_x','route_z','day_from','day_to','actor','feedback','inspect_action','silent_cue','pose','base_x','base_z','sight_radius_H','use_radius_H','skippable','repeat_policy','reward','replacement'])
 for e in events:w.writerow(e+[round(e[2]+.56,4),round(e[3]+.64,4),4.3,2.65,'yes','sight/day; inspect/save','grain+1' if e[0]=='sack' else 'information',f'quality_models/{e[6]}-body.glb'])
