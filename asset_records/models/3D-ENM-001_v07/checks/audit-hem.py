"""Audit actual exported short skirt parts and their neighboring animated geometry."""
from pathlib import Path
import sys

base=Path(sys.argv.pop(1))
text=base.read_text(encoding='utf-8-sig')
a,b=text.index('def kind('),text.index('pairs=[')
logic='''
def kind(i,j):
    x,y=bones[i],bones[j]
    if x not in ('SkirtL','SkirtR') and y not in ('SkirtL','SkirtR'):
        return None
    if x==y:return 'panel_layers'
    parts=[names[k].split('/',1)[-1] for k in (i,j)]
    if any(p in ('dark hip lining','main waist belt','rear belt line','belt face pipe',
                 'belt folded wrap at left hip') for p in parts):
        return 'waist_contact'
    return 'protected'
'''
exec(compile(text[:a]+logic+text[b:],str(base),'exec'))
