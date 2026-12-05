from pathlib import Path
import sys
p=Path(sys.argv.pop(1));s=p.read_text(encoding='utf8');a=s.index('def kind(');b=s.index('pairs=[',a)
patch="""def kind(i,j):
 if bones[i]==bones[j] and bones[i] in ('Chest','Spine','ForearmL','ForearmR'):
  return 'same_bone_coat_support'
 return None
"""
exec(compile(s[:a]+patch+s[b:],str(p),'exec'))
