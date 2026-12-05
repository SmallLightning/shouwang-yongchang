from pathlib import Path
import sys,json
audit=Path(sys.argv.pop(1));p=audit.read_text(encoding='utf-8-sig')
start=p.index('def kind(');end=p.index('pairs=[',start)
func="""def kind(i,j):
 x,y=bones[i],bones[j]
 if x==y=='Head':return 'face_attachment'
 if 'Head' in (x,y):
  other=y if x=='Head' else x
  if other=='Neck':return 'neck_head'
  if other!='HairRoot':return 'head_body'
 return None
"""
exec(compile(p[:start]+func+p[end:],str(audit),'exec'))
