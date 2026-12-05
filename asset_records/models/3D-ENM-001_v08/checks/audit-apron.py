"""Classify central apron overlap against genuine animated exported geometry."""
from pathlib import Path
import sys

base=Path(sys.argv.pop(1))
text=base.read_text(encoding='utf-8-sig')
a,b=text.index('def kind('),text.index('pairs=[')
logic='''
def kind(i,j):
    p=[names[k].split('/',1)[-1] for k in (i,j)]
    apron=[part.startswith(('central front apron','central rear apron')) for part in p]
    if all(apron):return 'apron_inside'
    if not any(apron):return None
    other=j if apron[0] else i
    name=names[other].split('/',1)[-1]
    if name in ('main waist belt','belt face pipe','rear belt line','dark hip lining'):
        return 'belt_connection'
    if bones[other].startswith('Skirt'):return 'adjacent_garment'
    return 'protected'
'''
exec(compile(text[:a]+logic+text[b:],str(base),'exec'))
