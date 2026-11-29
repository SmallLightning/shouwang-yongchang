"""Verify the delivered pair and bake the chapter's joint-origin camera lookup at 30 Hz."""
from pathlib import Path
import json,hashlib
r=Path(__file__).resolve().parent
model=r/'motion/GuSuchuan-ACT-R2.glb'
sha=hashlib.sha256(model.read_bytes()).hexdigest()
events=json.loads((r/'motion/CLIPS.json').read_bytes())
assert sha=='1f6d49dc891518b283116649259a7d4b768789302a4afa16b9c51f95221e3226' and all(c['sha256']==sha for c in events)
rows=['return {']
for clip in events:
 items=','.join('{%d,"%s"}'%(int(frame),event) for frame,event in sorted(clip['events'].items(),key=lambda x:int(x[0])))
 rows.append(' ["%s"]={seconds=%s,loop="%s",events={%s}},'%(clip['clip'],clip['seconds'],clip['loop'],items))
(r/'ClipEvents.lua').write_text('\n'.join(rows+['}']),encoding='utf-8')
# Use the same source sampler as R1, redirecting only input and output into this directory.
template=(r.parent/'bake_anchors.py').read_text('utf-8').replace("'hero/GuSuchuan-ACT-R1.glb'","'motion/GuSuchuan-ACT-R2.glb'").replace('ACT-R1 source joints','ACT-R2 source joints')
exec(compile(template,'bake_anchors.py','exec'),{'__file__':str(r/'import_actor.py')})
print(sha,len(events),'clips')
