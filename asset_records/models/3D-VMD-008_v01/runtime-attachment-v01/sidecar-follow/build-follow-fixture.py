import bisect
import hashlib
import json
import math
import struct
import sys
from pathlib import Path


JOINT = 'HandR'
OFFSET = (0.0, -0.14, -0.055)
STEPS = 120
CLIPS = ('Idle', 'Walk')


def read_glb(path):
    source = path.read_bytes()
    magic, version, length = struct.unpack_from('<4sII', source)
    if (magic, version, length) != (b'glTF', 2, len(source)):
        raise ValueError('Expected GLB version 2')
    json_size, tag = struct.unpack_from('<I4s', source, 12)
    data_start = 20 + json_size
    size, data_tag = struct.unpack_from('<I4s', source, data_start)
    if tag != b'JSON' or data_tag != b'BIN\0':
        raise ValueError('Expected one JSON chunk and one BIN chunk')
    return json.loads(source[20:data_start]), bytearray(source[data_start+8:data_start+8+size])


def append_accessor(doc, data, values, fmt, kind, component, target=None, with_bounds=False):
    components = len(values[0])
    raw = struct.pack('<' + fmt * (components * len(values)), *(n for row in values for n in row))
    view = {'buffer': 0, 'byteOffset': len(data), 'byteLength': len(raw)}
    if target:
        view['target'] = target
    data.extend(raw)
    data.extend(b'\0' * (-len(data) % 4))
    doc['bufferViews'].append(view)
    info = {'bufferView': len(doc['bufferViews'])-1, 'componentType': component,
            'count': len(values), 'type': kind}
    if with_bounds:
        info['min'] = [min(row[i] for row in values) for i in range(components)]
        info['max'] = [max(row[i] for row in values) for i in range(components)]
    doc['accessors'].append(info)
    return len(doc['accessors']) - 1


def read_float_rows(doc, data, index):
    acc = doc['accessors'][index]
    if acc['componentType'] != 5126 or 'sparse' in acc:
        raise ValueError('This probe expects dense floating-point channels')
    width = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[acc['type']]
    view = doc['bufferViews'][acc['bufferView']]
    if view['buffer'] != 0:
        raise ValueError('External buffers are outside this fixture')
    start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    stride = view.get('byteStride', 4 * width)
    return [struct.unpack_from('<' + 'f' * width, data, start + i * stride) for i in range(acc['count'])]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def slerp(a, b, u):
    cosine = dot(a, b)
    if cosine < 0:
        b = tuple(-value for value in b)
        cosine = -cosine
    if cosine > 0.9995:
        value = tuple(x + u * (y - x) for x, y in zip(a, b))
        size = math.sqrt(dot(value, value))
        return tuple(i / size for i in value)
    angle = math.acos(min(1, cosine))
    denominator = math.sin(angle)
    return tuple((math.sin((1-u)*angle)*x + math.sin(u*angle)*y)/denominator for x, y in zip(a,b))


def rotate(q, p):
    x,y,z,w = q
    a,b,c = p
    u,v,s = 2*(y*c-z*b),2*(z*a-x*c),2*(x*b-y*a)
    return a+w*u+y*s-z*v,b+w*v+z*u-x*s,c+w*s+x*v-y*u


def local_to_asset(nodes, chain, channels, time, point):
    for index in chain:
        node = nodes[index]
        if 'matrix' in node:
            raise ValueError('Fixture expects TRS nodes')
        rotation = node.get('rotation', (0,0,0,1))
        if index in channels:
            times, values = channels[index]
            after = bisect.bisect_right(times, time)
            if after == 0 or after == len(times):
                rotation = values[0 if after == 0 else -1]
            else:
                weight = (time-times[after-1])/(times[after]-times[after-1])
                rotation = slerp(values[after-1], values[after], weight)
        scaled = [a*b for a,b in zip(point, node.get('scale', (1,1,1)))]
        point = tuple(a+b for a,b in zip(rotate(rotation,scaled),node.get('translation',(0,0,0))))
    return point


def track(doc, data, animation, chain):
    rotations = {}
    duration = 0
    for channel in animation['channels']:
        target = channel['target']
        sampler = animation['samplers'][channel['sampler']]
        times = [row[0] for row in read_float_rows(doc, data, sampler['input'])]
        duration = max(duration,times[-1])
        if target['node'] not in chain:
            continue
        if target['path'] != 'rotation' or sampler.get('interpolation','LINEAR') != 'LINEAR':
            raise ValueError('Fixture supports rotation-only LINEAR channels on this chain')
        values = read_float_rows(doc,data,sampler['output'])
        if len(times) != len(values) or any(a >= b for a,b in zip(times,times[1:])):
            raise ValueError('Invalid animation keys')
        rotations[target['node']] = times,values
    if abs(duration - 1.0) > 1e-6 or not rotations:
        raise ValueError('Expected the original one-second R1 clip')
    return [local_to_asset(doc['nodes'],chain,rotations,i/STEPS,OFFSET) for i in range(STEPS+1)]


def append_reference(doc, data, chain):
    model, = (n for n in doc['nodes'] if n.get('name') == 'character' and 'mesh' in n and 'skin' in n)
    joint_slot = doc['skins'][model['skin']]['joints'].index(chain[0])
    vertices = ((-.06,0,-.06),(.06,0,-.06),(.06,0,.06),(-.06,0,.06),(0,.105,0),(0,-.105,0))
    points = [local_to_asset(doc['nodes'],chain,{},0,tuple(a+b for a,b in zip(OFFSET,pos))) for pos in vertices]
    faces = [(i,) for i in (0,1,4,1,2,4,2,3,4,3,0,4,1,0,5,2,1,5,3,2,5,0,3,5)]
    attrs = {
        'POSITION':append_accessor(doc,data,points,'f','VEC3',5126,34962,True),
        'JOINTS_0':append_accessor(doc,data,[(joint_slot,0,0,0)]*len(points),'B','VEC4',5121,34962),
        'WEIGHTS_0':append_accessor(doc,data,[(1,0,0,0)]*len(points),'f','VEC4',5126,34962)
    }
    idx = append_accessor(doc,data,faces,'H','SCALAR',5123,34963)
    if 'KHR_materials_unlit' not in doc.setdefault('extensionsUsed',[]):
        doc['extensionsUsed'].append('KHR_materials_unlit')
    doc['materials'].append({'name':'R1 diagnostic violet','doubleSided':True,
        'extensions':{'KHR_materials_unlit':{}},
        'pbrMetallicRoughness':{'baseColorFactor':[.72,.04,.95,1],'metallicFactor':0,'roughnessFactor':1}})
    doc['meshes'][model['mesh']]['primitives'].append({'attributes':attrs,'indices':idx,'material':len(doc['materials'])-1})


def write_glb(doc,data,path):
    doc['buffers'][0]['byteLength'] = len(data)
    raw = json.dumps(doc,separators=(',',':')).encode()
    raw += b' ' * (-len(raw) % 4)
    payload = struct.pack('<I4s',len(raw),b'JSON') + raw + struct.pack('<I4s',len(data),b'BIN\0') + data
    with path.open('xb') as file:
        file.write(struct.pack('<4sII',b'glTF',2,12+len(payload)) + payload)


def main(source, output):
    doc,data = read_glb(source)
    if len(doc['skins']) != 1:
        raise ValueError('Expected one R1 actor skin')
    parents = {ch:i for i,node in enumerate(doc['nodes']) for ch in node.get('children',[])}
    joint, = (i for i,node in enumerate(doc['nodes']) if node.get('name') == JOINT)
    chain = [joint]
    while chain[-1] in parents:
        chain.append(parents[chain[-1]])
    anims = {anim['name']:anim for anim in doc['animations']}
    points = {name:track(doc,data,anims[name],chain) for name in CLIPS}
    append_reference(doc,data,chain)
    write_glb(doc,data,output/'archer-skinned-control.glb')
    rows = ['-- Generated from ' + hashlib.sha256(source.read_bytes()).hexdigest(),
            'return {rate=120,']
    for name,clip in points.items():
        rows.append('    '+name+'={')
        rows.extend('        {'+','.join(f'{component:.9f}' for component in point)+'},' for point in clip)
        rows.append('    },')
    rows.append('}')
    with (output/'hand_track.lua').open('x', encoding='utf-8', newline='\n') as file:
        file.write('\n'.join(rows)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
