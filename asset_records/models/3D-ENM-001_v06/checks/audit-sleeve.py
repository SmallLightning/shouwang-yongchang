"""Check the modified sleeve flanks using the native oriented-cuboid sampler."""
from pathlib import Path
import sys

base=Path(sys.argv.pop(1))
text=base.read_text(encoding='utf-8-sig')
a,b=text.index('def kind('),text.index('pairs=[')
logic='''
SLEEVE = ('upper short sleeve','sleeve side fold','shoulder upper face lap','shoulder upper outer lap',
          'shoulder lower face lap','shoulder rear overlap','sleeve folded edge','sleeve edge narrow ridge',
          'forearm volume','brown wrist layer','wide folded front','mid forearm short lap',
          'cuff front turnback','cuff rear turnback','cuff outer turnback','cuff inner turnback',
          'thin inner front fold','thin inner outer fold')
def kind(i,j):
    roles=[names[k].split('/',1)[-1].removesuffix(' L').removesuffix(' R') in SLEEVE for k in (i,j)]
    if not any(roles):return None
    x,y=bones[i],bones[j]
    if x==y:return 'same_bone_seat'
    if x[-1]==y[-1] and x.startswith(('Forearm','UpperArm','Shoulder')) and y.startswith(('Forearm','UpperArm','Shoulder')):
        return 'same_arm_seat'
    return 'protected'
'''
exec(compile(text[:a]+logic+text[b:],str(base),'exec'))
