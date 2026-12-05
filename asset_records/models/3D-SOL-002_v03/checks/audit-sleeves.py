"""Classify the forearm cuff, upper sleeve and their neighbors in the exported-cuboid audit."""
from pathlib import Path
import sys

audit_source = Path(sys.argv.pop(1))
script = audit_source.read_text(encoding='utf-8-sig')
start, end = script.index('def kind('), script.index('pairs=[')
decision = '''
target_prefixes = ('indigo sleeve ', 'sleeve shoulder fold ', 'slanted shoulder outer panel ',
                   'grey linen lower fold ', 'linen hem seam ', 'indigo roll face ', 'linen under-sleeve ',
                   'linen cuff upper fold ', 'linen cuff rolled face ', 'linen cuff lower return ')
def side(i):
    bone = bones[i]
    return bone[-1] if bone.startswith(('Shoulder', 'UpperArm', 'Forearm', 'Hand')) else ''
def kind(i, j):
    a, b = (names[k].split('/', 1)[-1] for k in (i, j))
    t, u = a.startswith(target_prefixes), b.startswith(target_prefixes)
    if not t and not u:
        return None
    if t and u and side(i) == side(j):
        return 'same_sleeve_layer' if bones[i] == bones[j] else 'elbow_seam'
    changed, other = (i, j) if t else (j, i)
    if side(other) == side(changed):
        if bones[other].startswith('Hand'):
            return 'own_hand'
        if names[other].split('/', 1)[-1].startswith(('simple dark wrist wrap', 'linen wrist seam')):
            return 'own_wrist'
        return 'own_arm'
    if side(other):
        return 'opposite_arm'
    return 'body'
'''
exec(compile(script[:start] + decision + script[end:], str(audit_source), 'exec'))
