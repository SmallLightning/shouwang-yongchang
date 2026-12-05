import argparse
import bisect
import hashlib
from itertools import product
import json
import math
import struct
from pathlib import Path

import numpy as np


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


SKIRTS = ('SkirtL', 'SkirtR')
LEGS = ('ThighL', 'ThighR', 'ShinL', 'ShinR', 'FootL', 'FootR')

class Model:
    def __init__(self, path):
        self.doc, self.data = glb(path)
        self.nodes = self.doc['nodes']
        self.ids = {n['name']:i for i,n in enumerate(self.nodes)}
        self.parents = {c:i for i,n in enumerate(self.nodes) for c in n.get('children',[])}
        attrs = self.doc['meshes'][0]['primitives'][0]['attributes']
        points, normals, joints = (self.acc(attrs[f]) for f in ('POSITION','NORMAL','JOINTS_0'))
        bind = self.acc(self.doc['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.boxes={i:[] for i in range(len(bind))}
        for first in range(0,len(points),24):
            p = points[first:first+24]
            n = normals[first:first+24]
            j = int(joints[first,0])
            assert np.all(joints[first:first+24,0]==j)
            axes = list()
            for vector in n:
                vector=vector/np.linalg.norm(vector)
                if all(abs(axis@vector)<1e-5 for axis in axes):
                    axes.append(vector)
            assert len(axes)==3
            axes = np.stack(axes,axis=1)
            lo,hi = (p@axes).min(axis=0),(p@axes).max(axis=0)
            self.boxes[j].append((bind[j,:3,:3]@axes@((hi+lo)/2)+bind[j,:3,3],bind[j,:3,:3]@axes,(hi-lo)/2))
        self.boxes = {
            j:tuple(np.stack(f) for f in zip(*rows)) for j,rows in self.boxes.items() if rows}
    def acc(self,index):
        return accessor(self.doc,self.data,index)
    def curves(self,name):
        clip, = (c for c in self.doc['animations'] if c['name']==name)
        curves={}
        for c in clip['channels']:
            t, s = c['target'],clip['samplers'][c['sampler']]
            curves.setdefault(t['node'],{})[t['path']]=(self.acc(s['input'])[:,0],self.acc(s['output']))
        return curves
    def world(self,curves,time):
        world={}
        def resolve(i):
            if i in world:
                return world[i]
            n = self.nodes[i]
            curves_at_node=curves.get(i,{})
            t,r,s=[interpolate(*curves_at_node[f],time,f=='rotation') if f in curves_at_node else
                   n.get(f,default) for f,default in [('translation',[0,0,0]),('rotation',[0,0,0,1]),('scale',[1,1,1])]]
            mat=np.eye(4)
            mat[:3,:3]=quaternion_matrix(np.asarray(r))*s
            mat[:3,3]=t
            world[i]=resolve(self.parents[i])@mat if i in self.parents else mat
            return world[i]
        for i in range(len(self.nodes)-1):
            resolve(i)
        return world

def transform(boxes, matrix):
    c, a, h = boxes
    r, t = matrix[...,None,:3,:3], matrix[...,None,:3,3]
    return np.einsum('...ij,...j->...i',r,c)+t,r@a,h

def overlaps(a, b):
    ac, aa, ah = a
    bc, ba, bh = b
    # The candidate dimension is retained, then the two sets of boxes are paired.
    aa, ba = aa[..., :,None,:,:], ba[..., None,:,:,:]
    ac, bc = ac[..., :,None,:], bc[..., None,:,:]
    ah, bh = ah[..., :,None,:], bh[..., None,:,:]
    raw = np.swapaxes(aa,-1,-2)@ba
    absolute = abs(raw)
    delta = (np.swapaxes(aa,-1,-2)@(bc-ac)[...,None])[...,0]
    gap = np.maximum((abs(delta)-ah-(absolute@bh[...,None])[...,0]).max(axis=-1),
        (abs((np.swapaxes(raw,-1,-2)@delta[...,None])[...,0])-bh-
         (np.swapaxes(absolute,-1,-2)@ah[...,None])[...,0]).max(axis=-1))
    for i,j in product(range(3),repeat=2):
        u,v=(i+1)%3,(i+2)%3
        m,n=(j+1)%3,(j+2)%3
        cross_i, cross_j=raw[...,u,j],raw[...,v,j]
        d=abs(delta[...,v]*cross_i-delta[...,u]*cross_j)
        radius=ah[...,u]*abs(cross_j)+ah[...,v]*abs(cross_i)+bh[...,m]*absolute[...,i,n]+bh[...,n]*absolute[...,i,m]
        norm=np.sqrt(cross_i**2+cross_j**2)
        gap=np.maximum(gap,np.where(norm>1e-7,(d-radius)/np.maximum(norm,1e-7),-np.inf))
    return np.maximum(0,-gap-1e-5)

def concatenated(items):
    return tuple(np.concatenate(piece,axis=0) for piece in zip(*items))


CLIPS = ("Walk", "DeepBend")
CHANGES = {(clip, bone, "rotation") for clip in CLIPS for bone in SKIRTS}

def capture_metrics(model):
    output = {}
    for name in CLIPS:
        curves = model.curves(name)
        rows = []
        for t in np.linspace(0, 1, 121):
            pose = model.world(curves, t)
            leg_boxes = concatenated(
                transform(model.boxes[model.ids[bone]], pose[model.ids[bone]]) for bone in LEGS
            )
            counts = []
            for bone in SKIRTS:
                skirt = transform(model.boxes[model.ids[bone]], pose[model.ids[bone]])
                counts.append(int(np.count_nonzero(overlaps(skirt, leg_boxes))))
            rows.append((round(float(t), 6), *counts))
        totals = [left + right for _, left, right in rows]
        output[name] = {"pair_total": sum(totals), "peak_pairs": max(totals),
                        "contact_samples": sum(n > 0 for n in totals), "pairs_by_time": rows}
    return output

def check_glb(old, new, changes=CHANGES):
    assert old.nodes[:-1] == new.nodes[:-1]
    assert len(old.nodes[:-1]) == 27
    for key in ('mesh', 'skin'):
        assert old.nodes[-1][key] == new.nodes[-1][key]
    assert len(old.doc['meshes']) == len(new.doc['meshes']) == 1
    a, b = (m.doc['meshes'][0]['primitives'][0] for m in (old, new))
    assert set(a['attributes']) == set(b['attributes'])
    assert len(new.acc(b['attributes']['POSITION'])) == 3144
    for field in b['attributes']:
        assert np.array_equal(old.acc(a['attributes'][field]), new.acc(b['attributes'][field])), field
    assert np.array_equal(old.acc(a['indices']), new.acc(b['indices']))
    assert np.array_equal(old.acc(old.doc['skins'][0]['inverseBindMatrices']),
                          new.acc(new.doc['skins'][0]['inverseBindMatrices']))
    for f in ('images','materials','textures','samplers'):
        assert len(old.doc[f]) == len(new.doc[f])
    def embedded_image(model):
        info, = model.doc['images']
        view = model.doc['bufferViews'][info['bufferView']]
        start = view['byteOffset']
        return model.data[start:start+view['byteLength']]
    assert embedded_image(old) == embedded_image(new)
    names = [clip['name'] for clip in old.doc['animations']]
    assert len(names) == 8 and names == [clip['name'] for clip in new.doc['animations']]
    changed = set()
    for name in names:
        a, b = old.curves(name), new.curves(name)
        assert a.keys() == b.keys()
        for node, fields in a.items():
            assert fields.keys() == b[node].keys()
            for field, (times, values) in fields.items():
                next_times, next_values = b[node][field]
                if not (np.array_equal(times, next_times) and np.array_equal(values, next_values)):
                    changed.add((name, old.nodes[node]['name'], field))
    assert changed == changes, changed

def check_source(base, candidate, changes=CHANGES):
    base, candidate = (json.loads(path.read_bytes()) for path in (base, candidate))
    assert base.keys() == candidate.keys()
    assert all(base[k] == candidate[k] for k in base if k != 'animations')
    names = {g['uuid']: g['name'] for g in base['groups']}
    for a, b in zip(base['animations'], candidate['animations'], strict=True):
        assert all(a[k] == b[k] for k in a if k != 'animators')
        assert a['animators'].keys() == b['animators'].keys()
        for uuid, track in a['animators'].items():
            revised = b['animators'][uuid]
            if (a['name'], names.get(uuid), 'rotation') in changes:
                assert {k: v for k, v in track.items() if k != 'keyframes'} == {
                    k: v for k, v in revised.items() if k != 'keyframes'}
                assert [k for k in track['keyframes'] if k['channel'] != 'rotation'] == [
                    k for k in revised['keyframes'] if k['channel'] != 'rotation']
            else:
                assert track == revised

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Compare rigid outfit clearance in the two exported GLBs.')
    parser.add_argument('original_glb', type=Path)
    parser.add_argument('revised_glb', type=Path)
    parser.add_argument('original_source', type=Path)
    parser.add_argument('revised_source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check_source(args.original_source, args.revised_source)
    old, new = Model(args.original_glb), Model(args.revised_glb)
    check_glb(old, new)
    baseline, revision = capture_metrics(old), capture_metrics(new)
    assert revision['Walk']['contact_samples'] == 0
    assert revision['DeepBend']['pair_total'] < baseline['DeepBend']['pair_total']
    metrics = {'unit': 'overlapping rigid cube pairs per sample',
               'sample_rate_per_second': 120,
               'penetration_epsilon_glb_units': 1e-5,
               'baseline_glb_sha256': hashlib.sha256(args.original_glb.read_bytes()).hexdigest(),
               'revision_glb_sha256': hashlib.sha256(args.revised_glb.read_bytes()).hexdigest(),
               'verified_changed_tracks': sorted(CHANGES),
               'baseline': baseline, 'revision': revision}
    args.output.write_text(json.dumps(metrics, indent=2)+'\n',encoding='utf-8')
    for clip in CLIPS:
        print(clip, {key: (baseline[clip][key], revision[clip][key])
                     for key in ('pair_total', 'peak_pairs', 'contact_samples')})
