"""Use the project's exported-cuboid audit with this headwrap's protected regions."""
from pathlib import Path
import sys

base = Path(sys.argv.pop(1))
text = base.read_text(encoding='utf-8-sig')
start, end = text.index('def kind('), text.index('pairs=[')
categories = '''
def kind(i,j):
    is_hair = bones[i] == 'HairRoot', bones[j] == 'HairRoot'
    if all(is_hair):
        return 'hair_hair'
    if not any(is_hair):
        return None
    other = j if is_hair[0] else i
    bone = bones[other]
    feature = names[other].split('/', 1)[-1]
    if bone == 'Head':
        protected = ('straight brow', 'white ', 'iris ', 'nose', 'mouth', 'ear ', 'soft stubble')
        return 'hair_face_feature' if feature.startswith(protected) else 'hair_scalp_underlay'
    if bone == 'Neck':
        return 'hair_neck'
    if bone.startswith(('Hand', 'Forearm', 'UpperArm', 'Shoulder')):
        return 'hair_arm'
    return 'hair_body'
'''
exec(compile(text[:start] + categories + text[end:], str(base), 'exec'))
