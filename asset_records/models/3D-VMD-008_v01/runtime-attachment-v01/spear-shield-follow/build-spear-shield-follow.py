
"""Prepare the existing long spear and round shield for isolated role-specific trials."""
import importlib.util
import sys
from pathlib import Path

here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('equipment_fixture',here.parent/'equipment-follow/build-equipment-follow.py')
fixture=importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)

CASES={
    'spear':('3D-SOL-002_v01/assembly/character.glb',{
        'source':'3D-WPN-003_v01/3D-WPN-003_spear_DRAFT_v01.glb','bone':'HandR',
        'groups':['spear_pole','spear_end_marker','spear_butt'],
        'asset_pivot':[0,1.02,0],
        'offset':[.039,-.095,-.034],'angle':[6,-38,-10],'scale':.64,
        'check_points':[[0,0,0],[0,2.59875,0],[0,-1.02,0]],
    }),
    'shield':('3D-SOL-003_v01/assembly/character.glb',{
        'source':'3D-WPN-007_v01/3D-WPN-007_shield_DRAFT_v01.glb','bone':'HandL',
        'groups':['shield_face','dark_rim','rear_straps','rear_grip'],
        'asset_pivot':[.000625,.42401875,.090625],
        'offset':[-.045,-.098,-.042],'angle':[68,-7,-6],'scale':.96,
        'check_points':[[0,0,0],[.396875,-.015,-.125],[-.04,.322,-.13]],
    }),
}

def main(models,out):
    out.mkdir(parents=True,exist_ok=False)
    for name,(actor,prop) in CASES.items():
        fixture.ACTOR=actor
        fixture.PROPS={name:prop}
        fixture.main(models,out/name)

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
