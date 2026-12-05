import json
import struct
from pathlib import Path

def make_fixture(path):
    chunks, views, accessors = [], [], []

    def add(rows, encoding, kind, component_type, target=None, limits=False):
        offset = sum(map(len, chunks))
        width = len(rows[0]) if isinstance(rows[0], tuple) else 1
        flat = [v for row in rows for v in row] if width > 1 else rows
        raw = struct.pack('<' + encoding * len(flat), *flat)
        view = {'buffer': 0, 'byteOffset': offset, 'byteLength': len(raw)}
        if target is not None:
            view['target'] = target
        views.append(view)
        chunks.append(raw + b'\0' * (-len(raw) % 4))
        acc = {'bufferView': len(views)-1, 'componentType': component_type, 'count': len(rows), 'type': kind}
        if limits:
            matrix = rows if width > 1 else [(v,) for v in rows]
            acc['min'] = [min(row[i] for row in matrix) for i in range(width)]
            acc['max'] = [max(row[i] for row in matrix) for i in range(width)]
        accessors.append(acc)
        return len(accessors) - 1

    points = [(-.06,0,-.06),(.06,0,-.06),(.06,0,.06),(-.06,0,.06),(0,.11,0),(0,-.11,0)]
    faces = [0,1,4,1,2,4,2,3,4,3,0,4,1,0,5,2,1,5,3,2,5,0,3,5]
    xyz = add(points, 'f', 'VEC3', 5126, 34962, True)
    indices = add(faces, 'H', 'SCALAR', 5123, 34963)
    times = add([0,.25,.5,.75,1], 'f', 'SCALAR', 5126, limits=True)
    trajectory = [(-.28,.72,0),(.5,1.47,0),(.17,.71,0),(-.54,1.46,0),(-.28,.72,0)]
    move = add(trajectory, 'f', 'VEC3', 5126)
    materials = []
    for color in ((.02,.52,1,1),(.72,.04,.95,1)):
        materials.append({'doubleSided':True,'extensions':{'KHR_materials_unlit':{}},
                          'pbrMetallicRoughness':{'baseColorFactor':color,'metallicFactor':0,'roughnessFactor':1}})
    binary = b''.join(chunks)
    doc = {'asset':{'version':'2.0','generator':'Yongchang rigid animation control'},
        'scene':0,'scenes':[{'nodes':[0]}],
        'nodes':[{'name':'ControlRoot','children':[1]},
                 {'name':'RigidAnimated','translation':trajectory[0],'mesh':0,'children':[2]},
                 {'name':'EmbeddedMarker','translation':[.28,0,0],'mesh':1}],
        'meshes':[{'primitives':[{'attributes':{'POSITION':xyz},'indices':indices,'material':m}]} for m in (0,1)],
        'materials':materials,'extensionsUsed':['KHR_materials_unlit'],
        'animations':[{'name':'Cycle','samplers':[{'input':times,'output':move,'interpolation':'LINEAR'}],
                       'channels':[{'sampler':0,'target':{'node':1,'path':'translation'}}]}],
        'buffers':[{'byteLength':len(binary)}],'bufferViews':views,'accessors':accessors}
    body = json.dumps(doc,separators=(',',':')).encode()
    body += b' ' * (-len(body) % 4)
    payload = struct.pack('<I4s',len(body),b'JSON') + body + struct.pack('<I4s',len(binary),b'BIN\0') + binary
    with path.open('xb') as output:
        output.write(struct.pack('<4sII',b'glTF',2,len(payload)+12)+payload)

if __name__ == '__main__':
    import sys
    make_fixture(Path(sys.argv[1]))
