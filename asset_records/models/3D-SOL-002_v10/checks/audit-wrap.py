"""Audit the fitted wrap against the exported head, neck, and actor solids."""
import sys
from pathlib import Path

base = Path(sys.argv.pop(1))
text = base.read_text(encoding='utf-8-sig')
start, end = text.index('def kind('), text.index('pairs=[')
categories = '''
def kind(i,j):
    first, second = bones[i] == 'HairRoot', bones[j] == 'HairRoot'
    if first and second:
        return 'wrap_stack'
    if not (first or second):
        return None
    other = j if first else i
    bone = bones[other]
    feature = names[other].split('/',1)[-1]
    if bone == 'Head':
        shell = {'face', 'long cheek base', 'downward jaw facet', 'lower cheek bevel', 'chin wedge',
                 'chin underfold', 'crown under wrap', 'upper temple volume', 'forehead face shell'}
        if feature.removesuffix(' L').removesuffix(' R') in shell:
            return 'scalp_connection'
        return 'protected'
    return 'protected'
'''
exec(compile(text[:start] + categories + text[end:], str(base), 'exec'))
