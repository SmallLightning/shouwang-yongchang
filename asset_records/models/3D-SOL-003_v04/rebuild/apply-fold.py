"""Apply the locally fitted clothing-aware idle-to-fold pose as an independent action."""
import sys,json,copy,uuid,hashlib
from pathlib import Path
src,dest=map(Path,sys.argv[1:3]);assert dest.resolve().drive.upper()=='D:'
doc=json.loads(src.read_bytes());name='CrossArmsDressedDraft';assert all(a['name']!=name for a in doc['animations'])
orig=next(a for a in doc['animations'] if a['name']=='CrossArms')
new=copy.deepcopy(orig);new['name']=name
uid=lambda n:str(uuid.uuid5(uuid.NAMESPACE_URL,'yongchang/sol003/dressed-cross-v04/'+n))
new['uuid']=uid(name)
pose=json.loads(Path(__file__).with_name('motion-angles.json').read_bytes())
nn=len(pose['L']);assert nn==len(pose['R'])
phase=[(.43*i/(nn-1),i) for i in range(nn)]+[(.57+.43*i/(nn-1),nn-i-1) for i in range(nn)]
for z in new['animators'].values():
 side=z['name'][-1];lo=0 if z['name'].startswith('UpperArm') else 3
 z['keyframes']=[dict(uuid=uid(z['name']+str(round(t,9))),time=round(t,8),channel='rotation',interpolation='linear',data_points=[{a:str(q) for a,q in zip('xyz',pose[side][i][lo:lo+3])}]) for t,i in phase]
doc['animations'].append(new);dest.parent.mkdir(parents=True,exist_ok=True)
dest.write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
