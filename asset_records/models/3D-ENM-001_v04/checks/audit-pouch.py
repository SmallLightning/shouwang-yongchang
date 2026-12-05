"""Classify clearance around the ENM-001 left hip pouch and its belt."""
from pathlib import Path
import sys

base=Path(sys.argv.pop(1))
s=base.read_text(encoding='utf-8-sig')
a,b=s.index('def kind('),s.index('pairs=[')
rules='''
ACCESSORIES = {'belt folded wrap at left hip','small left pouch core','left pouch flap',
               'left tool tag one','left tool tag two','fastening patch','left plain loop side','left waist fastening dot','left tool loop belt strap'}
def kind(i,j):
    p=[names[k].split('/',1)[-1] in ACCESSORIES for k in (i,j)]
    if all(p): return 'pouch_stack'
    if not any(p): return None
    other=j if p[0] else i
    bone=bones[other]
    if bone.startswith(('Hand','Forearm','UpperArm','Shoulder')):
        return 'arm_clearance'
    if bone.startswith(('Thigh','Shin','Foot')):
        return 'leg_clearance'
    return 'belt_attachment'
'''
exec(compile(s[:a]+rules+s[b:],str(base),'exec'))
