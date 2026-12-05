
"""Extract the full quiver for the B-package isolated wear-pose trial."""
import importlib.util
import json
import sys
from pathlib import Path

here=Path(__file__).resolve().parent
fixture_path=here.parent.parent/'3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/build-equipment-follow.py'
spec=importlib.util.spec_from_file_location('attachment_fixture',fixture_path)
fixture=importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)

BODY='3D-SOL-001_v01/assembly/character.glb'
ASSEMBLY='3D-WPN-006_v01/full-quiver-check-v02/quiver-full-spaced.glb'
ACTS=('Idle','Walk','RaiseHand','CrossArms','TurnHead')
RATE=120
PIVOT=[0,.355,0]
POINTS=[[0,0,0],[0,.4,.05],[-.03,-.31,-.06]]
SETUP={'offset':[.065,-.035,.250], 'angle':[0,-4,28], 'scale':.92}

def main(models,out):
    out.mkdir(parents=True,exist_ok=False)
    actor,source=models/BODY,models/ASSEMBLY
    props=['quiver_body','linen_harness']+[f'arrow_slot_{n}' for n in range(1,6)]
    fixture.isolate_prop(source,out/'wear-quiver.glb',props,PIVOT)
    character,body_data=fixture.fixture.read_glb(actor)
    clips={a['name']:a for a in character['animations']}
    chain=fixture.chain_for(character,'Chest')
    values={}
    axes=fixture.rotation_yxz(*SETUP['angle'])
    local_points=[fixture.add(SETUP['offset'],fixture.fixture.rotate(axes,[n*SETUP['scale'] for n in point]))
                  for point in POINTS]
    for act in ACTS:
        curves=fixture.channels(character,body_data,clips[act],chain)
        series=[]
        prev=None
        for index in range(RATE+1):
            now=fixture.sample_chain(character['nodes'],chain,curves,index/RATE)
            pos=fixture.point_world(now,SETUP['offset'])
            rotation=(0,0,0,1)
            for _,q in now:
                rotation=fixture.product(q,rotation)
            if prev is not None and fixture.fixture.dot(rotation,prev)<0:
                rotation=tuple(-x for x in rotation)
            prev=rotation
            controls=tuple(v for point in local_points for v in fixture.point_world(now,point))
            series.append((*pos,*rotation,*controls))
        values[act]=series
    def row(xs):
        return '{'+','.join(f'{n:.9f}' for n in xs)+'}'
    text=['return {rate=120,',f"scale={SETUP['scale']},",f"angle={row(SETUP['angle'])},",
          'points={'+','.join(row(p) for p in POINTS)+'},','tracks={']
    for name,series in values.items():
        text.append(name+'={')
        text.extend('  '+row(v)+',' for v in series)
        text.append('},')
    text+=['}', '}']
    lua=out/'wear-track.lua'
    lua.write_text('\n'.join(text)+'\n',encoding='utf8')
    info={'body':BODY,'quiver':ASSEMBLY,'source_checksums':{BODY:fixture.digest(actor),ASSEMBLY:fixture.digest(source)},
          'bound_bone':'Chest','prop_pivot':PIVOT,'setup':SETUP,'props':props,'controls':POINTS,'rate':RATE,'clips':ACTS,
          'outputs':{'wear-quiver.glb':fixture.digest(out/'wear-quiver.glb'),'wear-track.lua':fixture.digest(lua)}}
    (out/'INPUTS.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
