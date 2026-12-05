import bisect
import importlib.util
import math
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    'position_fixture', Path(__file__).resolve().parent.parent / 'sidecar-follow' / 'build-follow-fixture.py')
position = importlib.util.module_from_spec(spec)
spec.loader.exec_module(position)
AXIS_CENTERS = ((0.11,-0.06,-0.09),(-0.015,-0.29,-0.27))
INDICES = [(i,) for i in (0,1,4,1,2,4,2,3,4,3,0,4,1,0,5,2,1,5,3,2,5,0,3,5)]


def quaternion_product(a, b):
    x,y,z,w = a
    i,j,k,s = b
    return (w*i+x*s+y*k-z*j, w*j-x*k+y*s+z*i,
            w*k+x*j-y*i+z*s, w*s-x*i-y*j-z*k)


def get_channels(doc, data, chain):
    walk, = (clip for clip in doc['animations'] if clip['name']=='Walk')
    result = {}
    for ch in walk['channels']:
        target = ch['target']
        if target['node'] not in chain:
            continue
        sampler = walk['samplers'][ch['sampler']]
        if target['path'] != 'rotation' or sampler.get('interpolation','LINEAR') != 'LINEAR':
            raise ValueError('This control expects LINEAR rotation channels on the hand chain')
        times = [row[0] for row in position.read_float_rows(doc,data,sampler['input'])]
        values = position.read_float_rows(doc,data,sampler['output'])
        if len(times)!=len(values) or any(a>=b for a,b in zip(times,times[1:])):
            raise ValueError('Invalid sample keys')
        result[target['node']] = times,values
    if not result or max(times[-1] for times,_ in result.values()) != 1:
        raise ValueError('Expected one-second Walk rotation track')
    return result


def quaternion_at(nodes, chain, channels, elapsed):
    total = (0,0,0,1)
    for index in chain:
        node = nodes[index]
        if 'matrix' in node or node.get('scale',[1,1,1]) != [1,1,1]:
            raise ValueError('Orientation control expects unit-scale TRS nodes')
        value = node.get('rotation',(0,0,0,1))
        if index in channels:
            times, keys = channels[index]
            after = bisect.bisect_right(times, elapsed)
            if after == 0 or after == len(times):
                value = keys[0 if after==0 else -1]
            else:
                weight = (elapsed-times[after-1])/(times[after]-times[after-1])
                value = position.slerp(keys[after-1],keys[after],weight)
        total = quaternion_product(value,total)
    size = math.sqrt(position.dot(total,total))
    return tuple(q/size for q in total)


def geometry(center):
    points = ((-.05,0,-.05),(.05,0,-.05),(.05,0,.05),(-.05,0,.05),(0,.08,0),(0,-.08,0))
    return [tuple(a+b for a,b in zip(center,p)) for p in points]


def primitive(doc, data, positions, color, joint_slot=None):
    attributes = {'POSITION':position.append_accessor(doc,data,positions,'f','VEC3',5126,34962,True)}
    if joint_slot is not None:
        attributes['JOINTS_0'] = position.append_accessor(doc,data,[(joint_slot,0,0,0)]*len(positions),'B','VEC4',5121,34962)
        attributes['WEIGHTS_0'] = position.append_accessor(doc,data,[(1,0,0,0)]*len(positions),'f','VEC4',5126,34962)
    indices = position.append_accessor(doc,data,INDICES,'H','SCALAR',5123,34963)
    doc['materials'].append({'doubleSided':True,'extensions':{'KHR_materials_unlit':{}},
        'pbrMetallicRoughness':{'baseColorFactor':color,'metallicFactor':0,'roughnessFactor':1}})
    return {'attributes':attributes,'indices':indices,'material':len(doc['materials'])-1}


def main(source, out):
    doc,data = position.read_glb(source)
    mesh_node, = (n for n in doc['nodes'] if n.get('name')=='character' and 'skin' in n)
    joint, = (i for i,node in enumerate(doc['nodes']) if node.get('name')==position.JOINT)
    parents = {child:i for i,node in enumerate(doc['nodes']) for child in node.get('children',[])}
    chain = [joint]
    while chain[-1] in parents:
        chain.append(parents[chain[-1]])
    channels = get_channels(doc,data,chain)
    rows = ['return { rate=120, frames={']
    for frame in range(position.STEPS+1):
        elapsed = frame/position.STEPS
        point = position.local_to_asset(doc['nodes'],chain,channels,elapsed,position.OFFSET)
        rotation = quaternion_at(doc['nodes'],chain,channels,elapsed)
        rows.append('    {'+','.join(f'{n:.9f}' for n in (*point,*rotation))+'},')
    rows.append('} }')
    with (out/'axis_track.lua').open('x', encoding='utf-8',newline='\n') as file:
        file.write('\n'.join(rows)+'\n')

    external = {'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0}],
        'meshes':[{'primitives':[]}],'materials':[],'accessors':[],'bufferViews':[],
        'buffers':[{}],'extensionsUsed':['KHR_materials_unlit']}
    bin_data = bytearray()
    if 'KHR_materials_unlit' not in doc.setdefault('extensionsUsed',[]):
        doc['extensionsUsed'].append('KHR_materials_unlit')
    skin_slot = doc['skins'][mesh_node['skin']]['joints'].index(joint)
    reference_colors = ([.03,.85,1,1],[.72,.04,.95,1])
    external_colors = ([1,.7,.01,1],[1,.045,.02,1])
    for center, ref, proxy in zip(AXIS_CENTERS,reference_colors,external_colors):
        points = geometry(center)
        bound = [position.local_to_asset(doc['nodes'],chain,{},0,tuple(a+b for a,b in zip(position.OFFSET,p))) for p in points]
        doc['meshes'][mesh_node['mesh']]['primitives'].append(primitive(doc,data,bound,ref,skin_slot))
        external['meshes'][0]['primitives'].append(primitive(external,bin_data,points,proxy))
    position.write_glb(doc,data,out/'axis-reference.glb')
    position.write_glb(external,bin_data,out/'axis-external.glb')


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
