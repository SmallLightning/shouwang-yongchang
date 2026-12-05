from pathlib import Path
import sys,json
audit=Path(sys.argv.pop(1));p=audit.read_text(encoding='utf-8-sig')
start=p.index('def kind(');end=p.index('pairs=[',start)
func="""protected=('brow','eye light','iris','mouth','nose','ear ','upper lid','lower lid','lower lip')
def kind(i,j):
 x,y=bones[i],bones[j];hx=x=='HairRoot';hy=y=='HairRoot'
 if hx and hy:return 'hair_hair'
 if not (hx or hy):return None
 other=j if hx else i
 if bones[other]=='Head':
  return 'hair_face_feature' if any(names[other].split('/',1)[-1].startswith(k) for k in protected) else 'hair_scalp_underlay'
 if bones[other]=='Neck':return 'hair_neck'
 if bones[other].startswith(('Hand','UpperArm','Forearm')):return 'hair_arm'
 return 'hair_body'
"""
exec(compile(p[:start]+func+p[end:],str(audit),'exec'))
