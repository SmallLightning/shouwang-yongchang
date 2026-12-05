import argparse
import hashlib
import importlib.metadata
import io
import json
import math
import shutil
import struct
import subprocess
import sys
from collections import Counter
from pathlib import Path

from PIL import Image


REFERENCES = ('3D-SOL-001', '3D-SOL-002', '3D-SOL-003', '3D-ENM-001')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def load_glb(path):
    raw = path.read_bytes()
    assert struct.unpack_from('<4sII', raw) == (b'glTF', 2, len(raw))
    json_length, kind = struct.unpack_from('<I4s', raw, 12)
    data_offset = 20 + json_length
    payload_size, payload_kind = struct.unpack_from('<I4s', raw, data_offset)
    assert kind == b'JSON' and payload_kind == b'BIN\0'
    return json.loads(raw[20:data_offset]), raw[data_offset+8:data_offset+8+payload_size]


def accessor(doc, data, index):
    field = doc['accessors'][index]
    buffer = doc['bufferViews'][field['bufferView']]
    assert buffer['buffer'] == 0 and not field.get('normalized') and 'sparse' not in field
    width = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[field['type']]
    fmt = {5121: 'B', 5123: 'H', 5125: 'I', 5126: 'f'}[field['componentType']]
    offset = buffer.get('byteOffset', 0) + field.get('byteOffset', 0)
    stride = buffer.get('byteStride', struct.calcsize(fmt) * width)
    return [struct.unpack_from('<'+fmt*width, data, offset + i*stride) for i in range(field['count'])]


def audit_export(archive, editor, library):
    doc, data = load_glb(archive/'character.glb')
    skin, = doc['skins']
    joint_indices = skin['joints']
    joint_names = [doc['nodes'][i]['name'] for i in joint_indices]
    editor_joints = library.skeleton(editor)
    assert len(joint_names) == len(set(joint_names)) == 27 and set(joint_names) == set(editor_joints)
    parent_nodes = {child:i for i,node in enumerate(doc['nodes']) for child in node.get('children', [])}
    max_error = 0
    for i in joint_indices:
        node = doc['nodes'][i]
        ref = editor_joints[node['name']]
        parent = doc['nodes'][parent_nodes[i]]['name'] if i in parent_nodes else None
        assert ref['parent'] == parent and ref['rotation'] == [0,0,0]
        assert node.get('rotation', [0,0,0,1]) == [0,0,0,1] and node.get('scale', [1,1,1]) == [1,1,1]
        anchor = editor_joints[parent]['origin'] if parent else [0,0,0]
        expected = [(x-y)/16 for x,y in zip(ref['origin'], anchor)]
        max_error = max(max_error,math.dist(expected,node.get('translation',[0,0,0])))
    assert max_error < 1e-7
    exported_mesh, = doc['meshes']
    primitive, = exported_mesh['primitives']
    attr = primitive['attributes']
    verts = doc['accessors'][attr['POSITION']]['count']
    assert verts == 24 * len(editor['elements'])
    indices = accessor(doc,data,primitive['indices'])
    assert len(indices) == len(editor['elements']) * 36 and all(0<=row[0]<verts for row in indices)
    exported_weights = Counter()
    joints = accessor(doc,data,attr['JOINTS_0'])
    weights = accessor(doc,data,attr['WEIGHTS_0'])
    assert len(weights) == len(joints) == verts
    for slots, influence in zip(joints, weights):
        assert sorted(influence) == [0,0,0,1] and all(0<=i<len(joint_names) for i in slots)
        exported_weights[joint_names[slots[influence.index(1)]]] += 1
    _, _, parents, owners = library.index(editor)
    assert set(owners) == {element['uuid'] for element in editor['elements']}
    source_groups = Counter(parents[name] if '~' in name else name for name in owners.values())
    assert exported_weights == {name:count*24 for name,count in source_groups.items()}
    img, = doc['images']
    assert img['mimeType'] == 'image/png'
    view = doc['bufferViews'][img['bufferView']]
    start = view.get('byteOffset',0)
    with Image.open(io.BytesIO(data[start:start+view['byteLength']])) as png, Image.open(archive/'atlas.png') as atlas:
        assert png.size == atlas.size == (256,512)
        assert png.convert('RGBA').tobytes() == atlas.convert('RGBA').tobytes()
    clips = [clip['name'] for clip in doc['animations']]
    assert clips == [clip['name'] for clip in editor['animations']]
    return {'joint_count':len(joint_names), 'vertices':verts, 'triangles':len(indices)//3,
            'maximum_joint_origin_delta_glb_units':max_error,
            'vertices_by_joint':dict(sorted(exported_weights.items())),
            'embedded_atlas_rgba_matches':True,'clips':clips,'glb_sha256':digest(archive/'character.glb')}


def main(repo, work, evidence):
    standard = repo/'asset_records'/'standards'/'ASSET-BASE-001-R1'
    work.mkdir()
    for name in ('tools','templates'):
        shutil.copytree(standard/name,work/name)
    shutil.copytree(standard/'modules'/'body',work/'modules'/'body')
    sys.path.insert(0,str(work/'tools'))
    import library
    summary = {'python':sys.version.split()[0],
               'numpy':importlib.metadata.version('numpy'),
               'pillow':importlib.metadata.version('Pillow'),'assemblies':{}}
    body = work/'modules'/'body'/'1'
    subprocess.run([sys.executable,str(work/'tools'/'lint.py'),str(body)],check=True)
    for id in REFERENCES:
        artifact = repo/'asset_records'/'models'/f'{id}_v01'
        archive = artifact/'assembly'
        packing = read(archive/'packing.json')
        archived_editor = read(archive/'model.bbmodel')
        modules = []
        for key in packing['inputs']:
            if key == 'body':
                continue
            name,_,version = key.partition('@')
            module = artifact/'modules'/name/(version or '1')
            local = work/'modules'/name/(version or '1')
            shutil.copytree(module,local)
            subprocess.run([sys.executable,str(work/'tools'/'lint.py'),str(local)],check=True)
            modules.append({'id':name,'version':local.name,
                'files':{filename:digest(local/filename) for filename in ('model.bbmodel','albedo.png','module.json')}})
        name = archived_editor['name']
        subprocess.run([sys.executable,str(work/'tools'/'build.py'),'--name',name,'--modules',*packing['inputs']],check=True)
        rebuilt_dir = work/'assembled'/name
        path = rebuilt_dir/'model.bbmodel'
        model = read(path)
        clip_addendum = None
        if id in ('3D-SOL-003','3D-ENM-001'):
            addendum = evidence/f'{id}_stance.json'
            clip = read(addendum)
            assert clip['name'] == 'StanceDraft' and 'StanceDraft' not in [c['name'] for c in model['animations']]
            model['animations'].append(clip)
            library.write(path,model)
            with path.open('a',encoding='utf-8') as output:
                output.write('\n')
            clip_addendum = {'file':addendum.name,'sha256':digest(addendum)}
        for filename in ('model.bbmodel','atlas.png','packing.json'):
            assert (rebuilt_dir/filename).read_bytes() == (archive/filename).read_bytes(), (id, filename)
        export = audit_export(archive, model, library)
        summary['assemblies'][id] = {'module_lint_count':len(modules),'modules':modules,
            'covered_regions':len(packing['removed']),'cubes':len(model['elements']),'clip_addendum':clip_addendum,
            'reproduced_files':{filename:digest(rebuilt_dir/filename) for filename in ('model.bbmodel','atlas.png','packing.json')},
            'archived_glb_audit':export}
    with (work/'R1_REPRO.json').open('x',encoding='utf-8',newline='\n') as output:
        json.dump(summary,output,indent=2)
        output.write('\n')


if __name__ == '__main__':
    if sys.flags.optimize:
        raise SystemExit('Run without -O or PYTHONOPTIMIZE so evidence checks execute.')
    parser = argparse.ArgumentParser()
    parser.add_argument('work',type=Path,help='new scratch directory for official lint and rebuild')
    args = parser.parse_args()
    location = Path(__file__).resolve()
    main(location.parents[4],args.work.resolve(),location.parent)
