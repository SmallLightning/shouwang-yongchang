
"""Audit exported ENM-001 chest geometry with the shared animated OBB validator."""
from pathlib import Path
import sys

base=Path(sys.argv.pop(1))
text=base.read_text(encoding="utf-8-sig")
a,b=text.index("def kind("),text.index("pairs=[")
rules='''
def chest_panel(name):
    return name == 'broad ochre cloth support' or name.startswith('ochre chest ')
def affected(name):
    return chest_panel(name) or name=='front crossover collar'
def kind(i,j):
    a,b=[names[k].split('/',1)[-1] for k in (i,j)]
    if not (affected(a) or affected(b)): return None
    if affected(a) and affected(b): return 'front_laps'
    if affected(b): a,b=b,a; i,j=j,i
    if b=='main chest wrap': return 'chest_seat'
    if b in {'upper shoulder drape','short grey collar','inner collar inset','waist coat base',
             'front low cladding'}: return 'neighboring_cloth'
    return 'protected'
'''
exec(compile(text[:a]+rules+text[b:],str(base),"exec"))

