"""Audit head details against hair, hands, neck and other actor geometry."""
from pathlib import Path
import sys

base = Path(sys.argv.pop(1))
text = base.read_text(encoding='utf-8-sig')
start, end = text.index('def kind('), text.index('pairs=[')
logic = '''
def kind(i,j):
    head_i,head_j=bones[i]=='Head',bones[j]=='Head'
    if not (head_i or head_j):
        return None
    if head_i and head_j:
        return 'head_stack'
    local,other=(i,j) if head_i else (j,i)
    part=names[local].split('/',1)[-1]
    if bones[other]=='HairRoot':
        shell=('face','long cheek base','downward jaw facet','lower cheek bevel','chin wedge','chin underfold','crown under wrap','upper temple volume','forehead face shell')
        return 'hair_scalp' if (part.removesuffix(' L').removesuffix(' R') in shell) or part.startswith(('downward jaw','lower cheek')) else 'hair_feature'
    if bones[other]=='Neck':
        return 'neck_connection'
    return 'body_or_hand'
'''
exec(compile(text[:start]+logic+text[end:],str(base),'exec'))
