"""Track costume-specific collisions and knee/ankle joins in both animation sets."""
from pathlib import Path
import sys

base=Path(sys.argv.pop(1))
text=base.read_text(encoding='utf-8-sig')
a,b=text.index('def kind('),text.index('pairs=[')
logic='''
def kind(i,j):
    x,y=bones[i],bones[j]
    shaped=('ThighL','ThighR','ShinL','ShinR')
    if (x not in shaped and y not in shaped):return None
    if x==y:return 'same_bone_cloth'
    if x[-1]==y[-1]:
        if {x[:-1],y[:-1]}=={'Thigh','Shin'}:return 'knee_seat'
        if {x[:-1],y[:-1]}=={'Shin','Foot'}:return 'boot_seat'
    return 'protected'
'''
exec(compile(text[:a]+logic+text[b:],str(base),'exec'))
