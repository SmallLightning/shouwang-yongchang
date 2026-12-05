
import argparse
from itertools import product, permutations
import json
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
glb, accessor, quaternion_matrix, interpolate = (lambda namespace: tuple(namespace[k] for k in ("glb","accessor","quaternion_matrix","interpolate")))(__import__("runpy").run_path(str(Path(__file__).with_name("probe-foot-contact.py"))))

SKIRTS = ('SkirtL', 'SkirtR')
LEGS = ('ThighL', 'ThighR', 'ShinL', 'ShinR', 'FootL', 'FootR')

def rotations(angle, order, sign):
    x, y, z = np.moveaxis(np.deg2rad(np.array(angle)*sign), -1, 0)
    zero, one = np.zeros_like(x), np.ones_like(x)
    cx, cy, cz = np.cos(x), np.cos(y), np.cos(z)
    sx, sy, sz = np.sin(x), np.sin(y), np.sin(z)
    rx = np.stack((one,zero,zero,zero,cx,-sx,zero,sx,cx), axis=-1)
    ry = np.stack((cy,zero,sy,zero,one,zero,-sy,zero,cy), axis=-1)
    rz = np.stack((cz,-sz,zero,sz,cz,zero,zero,zero,one), axis=-1)
    a, b, c = [{k:v.reshape(x.shape+(3,3)) for k,v in zip('XYZ',(rx,ry,rz))}[key] for key in order]
    return a@b@c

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

def baseline_and_mapping(model, tracks, source):
    matrices, values = [], []
    for name in tracks:
        curves=model.curves(name)
        for bone in SKIRTS:
            times, quats = curves[model.ids[bone]]['rotation']
            for t,xyz in source[name][bone]:
                matrices.append(quaternion_matrix(interpolate(times,quats,t,True)))
                values.append(xyz)
    matrices = np.array(matrices)
    values = np.array(values)
    variants = sorted((np.max(abs(rotations(values,order,sign)-matrices)),order,sign)
                      for order in permutations('XYZ') for sign in product((-1,1),repeat=3))
    error, order, sign = variants[0]
    assert error<2e-6, variants[:4]
    print('rotation mapping',order,sign,flush=True)
    return order, sign

def score(model,curves,bone,time,candidates=None,order=None,sign=None):
    world=model.world(curves,time)
    i=model.ids[bone]
    if candidates is None:
        matrix=world[i]
    else:
        parent=world[model.parents[i]]
        translation=(np.linalg.inv(parent)@world[i])[:3,3]
        matrix=np.broadcast_to(np.eye(4),(len(candidates),4,4)).copy()
        matrix[:,:3,:3]=rotations(candidates,order,sign)
        matrix[:,:3,3]=translation
        matrix=parent@matrix
    coat=transform(model.boxes[i],matrix)
    legs=concatenated(transform(model.boxes[model.ids[leg]], world[model.ids[leg]]) for leg in LEGS)
    return overlaps(coat,legs)

def measure(model):
    output={}
    for name in ('Walk','DeepBend','BendKnee'):
        curves=model.curves(name)
        rows=[]
        for t in np.linspace(0,1,121):
            counts=[int(np.count_nonzero(score(model,curves,bone,t))) for bone in SKIRTS]
            rows.append((round(float(t),6),*counts))
        output[name]={'pairs_by_time':rows,
                      'pair_total':sum(a+b for _,a,b in rows),
                      'peak':max(a+b for _,a,b in rows),
                      'contact_samples':sum(a+b>0 for _,a,b in rows)}
    return output

def improve(model,source):
    order,sign=baseline_and_mapping(model,('Walk','DeepBend'),source)
    result={}
    offsets = np.array(list(product(range(-12,13,4),range(-12,13,4),range(-18,19,3))))
    for clip in ('Walk','DeepBend'):
        curves=model.curves(clip)
        result[clip]={}
        for bone in SKIRTS:
            original=np.array([[t,*ang] for t,ang in source[clip][bone]])
            times=np.linspace(0,1,25)
            centers=np.stack([np.interp(times,original[:,0],original[:,i]) for i in range(1,4)],axis=-1)
            candidates=centers[:,None,:]+offsets
            # DeepBend shares the rest endpoint with other clips. Walk loops exactly.
            if clip=='DeepBend':
                candidates[[0,-1],:]=centers[[0,-1],None,:]
            costs=[]
            for time,choices,center in zip(times,candidates,centers):
                depth=np.concatenate([score(model,curves,bone,time,chunk,order,sign) for chunk in np.array_split(choices,32)])
                drift=choices-center
                costs.append(np.sum(depth**2,axis=(-2,-1))*1.8e6+
                             np.sum(depth>0,axis=(-2,-1))*.3+
                             .0007*np.sum(drift**2,axis=1))
            # Keep only the best local choices, then minimize changes of the adjustment across time.
            keep=np.argsort(np.stack(costs),axis=1)[:,:42]
            options=candidates[np.arange(len(times))[:,None],keep]
            emissions=np.stack(costs)[np.arange(len(times))[:,None],keep]
            delta=options-centers[:,None,:]
            matrix=.016*np.sum((delta[1:,:,None,:]-delta[:-1,None,:,:])**2,axis=-1)
            best=None
            for start in (range(len(options[0])) if clip=='Walk' else range(1)):
                running=np.full(len(options[0]),np.inf)
                running[start]=emissions[0,start]
                predecessors=[]
                for transition, emission in zip(matrix,emissions[1:]):
                    cumulative=running[None,:]+transition
                    predecessors.append(cumulative.argmin(axis=1))
                    running=cumulative.min(axis=1)+emission
                if clip=='Walk':
                    running[np.linalg.norm(options[-1]-options[0,start],axis=1)>1e-8]=np.inf
                end=running.argmin()
                if best is None or running[end]<best[0]:
                    path=[int(end)]
                    for parent in reversed(predecessors):
                        path.append(parent[path[-1]])
                    best=running[end],options[np.arange(len(times)),path[::-1]]
            assert np.isfinite(best[0])
            result[clip][bone]=[[round(float(time),8),np.round(a,4).tolist()] for time,a in zip(times,best[1])]
            print(clip,bone,'endpoint',result[clip][bone][0], 'max angular delta',np.max(abs(best[1]-centers)),flush=True)
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('model',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--tracks',type=Path)
    args=parser.parse_args()
    model=Model(args.model)
    out=improve(model,json.loads(args.tracks.read_bytes())) if args.tracks else measure(model)
    args.output.write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
    if not args.tracks:
        print({k:{f:v for f,v in a.items() if f!='pairs_by_time'} for k,a in out.items()})
