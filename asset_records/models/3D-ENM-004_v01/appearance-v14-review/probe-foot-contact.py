import argparse
import bisect
import hashlib
import json
import math
import struct
from pathlib import Path

import numpy as np


ACTORS = ('3D-SOL-001', '3D-SOL-002', '3D-SOL-003', '3D-ENM-001')
SCALE = 16 / 33.585
RATE = 120


def glb(path):
    raw = path.read_bytes()
    assert struct.unpack_from('<4sII', raw) == (b'glTF', 2, len(raw))
    size, kind = struct.unpack_from('<I4s', raw, 12)
    start = 20 + size
    data_size, data_kind = struct.unpack_from('<I4s', raw, start)
    assert kind == b'JSON' and data_kind == b'BIN\0'
    return json.loads(raw[20:start]), raw[start+8:start+8+data_size]


def accessor(doc, data, index):
    acc = doc['accessors'][index]
    view = doc['bufferViews'][acc['bufferView']]
    assert view['buffer'] == 0 and not acc.get('normalized') and 'sparse' not in acc
    types = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
    dtype = np.dtype(types[acc['componentType']])
    columns = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[acc['type']]
    width = columns * dtype.itemsize
    offset = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    return np.ndarray((acc['count'], columns), dtype=dtype, buffer=data, offset=offset,
                      strides=(view.get('byteStride', width), dtype.itemsize)).astype(float)


def quaternion_matrix(q):
    u = q / np.linalg.norm(q)
    x,y,z,w = u
    return np.array([
        [1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
        [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
        [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)],
    ])


def interpolate(times, keys, time, quaternion):
    j = bisect.bisect_right(times,time)
    if j in (0,len(times)):
        return keys[0 if j==0 else -1]
    ratio = (time-times[j-1])/(times[j]-times[j-1])
    a,b = keys[j-1],keys[j]
    if quaternion:
        cosine = float(a @ b)
        if cosine < 0:
            b,cosine = -b,-cosine
        if cosine < .9995:
            angle = math.acos(min(1,cosine))
            return (math.sin((1-ratio)*angle)*a+math.sin(ratio*angle)*b)/math.sin(angle)
    return a+ratio*(b-a)


def walk_track(doc,data):
    walk, = (clip for clip in doc['animations'] if clip['name']=='Walk')
    curves = {}
    for ch in walk['channels']:
        target, sampler = ch['target'], walk['samplers'][ch['sampler']]
        assert sampler.get('interpolation','LINEAR')=='LINEAR'
        times = accessor(doc,data,sampler['input'])[:,0]
        values = accessor(doc,data,sampler['output'])
        assert len(times)==len(values) and np.all(np.diff(times)>0)
        assert target['path'] in ('translation','rotation','scale')
        paths = curves.setdefault(target['node'],{})
        assert target['path'] not in paths
        paths[target['path']] = times, values
    assert max(t[-1] for paths in curves.values() for t,_ in paths.values())==1
    return curves


def audit(path):
    doc,data = glb(path)
    skin, = doc['skins']
    js = skin['joints']
    joint_names = [doc['nodes'][i]['name'] for i in js]
    feet = [joint_names.index(x) for x in ('FootL','FootR')]
    mesh, = doc['meshes']
    prim, = mesh['primitives']
    mesh_node, = (n for n in doc['nodes'] if 'mesh' in n)
    assert not {'translation','rotation','scale','matrix'}.intersection(mesh_node)
    attrs = prim['attributes']
    p = accessor(doc,data,attrs['POSITION'])
    points = np.column_stack((p,np.ones(len(p))))
    ws = accessor(doc,data,attrs['WEIGHTS_0'])
    slots = accessor(doc,data,attrs['JOINTS_0']).astype(int)
    assert ws.shape==slots.shape and np.all((ws==1)|(ws==0)) and np.all(ws.sum(axis=1)==1)
    assert ((slots>=0)&(slots<len(js))).all()
    slot = slots[np.arange(len(ws)),np.argmax(ws,axis=1)]
    inv_binds = accessor(doc,data,skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    assert len(inv_binds)==len(js)==27
    offsets = {j: points[slot==j] @ inv_binds[j].T for j in feet}
    assert all(len(x)>0 for x in offsets.values())
    parents = {c:i for i,node in enumerate(doc['nodes']) for c in node.get('children',[])}
    curves = walk_track(doc,data)

    def sole(elapsed):
        matrices = {}
        def world(i):
            if i in matrices:
                return matrices[i]
            node = doc['nodes'][i]
            assert 'matrix' not in node
            trs = {'translation':node.get('translation',[0,0,0]),
                   'rotation':node.get('rotation',[0,0,0,1]),
                   'scale':node.get('scale',[1,1,1])}
            for field,(times,values) in (curves.get(i,{}) if elapsed is not None else {}).items():
                trs[field]=interpolate(times,values,elapsed,field=='rotation')
            matrix = np.eye(4)
            matrix[:3,:3] = quaternion_matrix(np.asarray(trs['rotation'])) * trs['scale']
            matrix[:3,3] = trs['translation']
            matrices[i] = world(parents[i]) @ matrix if i in parents else matrix
            return matrices[i]
        return [float(np.min(offsets[j] @ world(js[j])[1])) * SCALE for j in feet]

    at_rest = sole(None)
    ground = min(at_rest)
    assert abs(ground)<1e-5
    samples = [[elapsed/RATE, *(value-ground for value in sole(elapsed/RATE))] for elapsed in range(RATE+1)]
    readout = {}
    for column, foot in enumerate(('FootL','FootR'),1):
        low = min(samples,key=lambda x:x[column])
        high = max(samples,key=lambda x:x[column])
        readout[foot] = {'rest_height':at_rest[column-1], 'min_y':low[column], 'min_t':low[0],
                           'max_y':high[column], 'max_t':high[0]}
    deepest = min(samples,key=lambda x:min(x[1:]))
    both_up = max(samples,key=lambda x:min(x[1:]))
    return {'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'static_floor_y':ground,'sole_vertices_by_foot':{name:len(offsets[j]) for name,j in zip(('FootL','FootR'),feet)},
            'feet':readout,'deepest_sample':deepest,'max_of_lower_sole_sample':both_up,'samples':samples}


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('repo',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    if not __debug__:
        raise SystemExit('Run without Python optimization so evidence checks execute.')
    root = args.repo/'asset_records/models'
    results = {name:audit(root/f'{name}_v01'/'assembly/character.glb') for name in ACTORS}
    with args.output.open('x',encoding='utf-8',newline='\n') as f:
        json.dump({'sample_rate_hz':RATE,'scale':SCALE,'units':'Dora trial world unit',
                   'sample_columns':['elapsed_s','FootL_y','FootR_y'],'actors':results},f,indent=2)
        f.write('\n')
    for name,row in results.items():
        print(name, row['deepest_sample'], row['max_of_lower_sole_sample'])
