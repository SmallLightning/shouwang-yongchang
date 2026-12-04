"""Derive V6 locomotion GLBs from the approved A-pack and the existing voxel rigs."""
from pathlib import Path
import json
import math
import struct


HERE = Path(__file__).resolve().parent
CHAPTER = HERE.parent
PROJECT = HERE.parents[3]
MODELS = PROJECT / "asset_records/models"
OUTPUT = HERE / "motion/npc"
IDENTITY = (0., 0., 0., 1.)
ZERO = (0., 0., 0.)
SCALE = 16 / 33.52


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def scale(v, f):
    return tuple(x * f for x in v)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def norm(v):
    return math.sqrt(dot(v, v))


def normal(v):
    return scale(v, 1 / norm(v))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y*w-z*v, z*u-x*w, x*v-y*u


def inverse(q):
    return -q[0], -q[1], -q[2], q[3]


def mul(a, b):
    av, bv = a[:3], b[:3]
    return (*add(add(scale(av, b[3]), scale(bv, a[3])), cross(av, bv)),
            a[3]*b[3]-dot(av, bv))


def rotate(q, v):
    t = scale(cross(q[:3], v), 2)
    return add(add(v, scale(t, q[3])), cross(q[:3], t))


def align(v, w):
    v, w = normal(v), normal(w)
    return normal((*cross(v, w), 1 + dot(v, w)))


def pitch(angle):
    return math.sin(angle / 2), 0., 0., math.cos(angle / 2)


def frame_times(seconds, rate=60):
    count = round(seconds * rate)
    return [(n * seconds / count,) for n in range(count + 1)]


class Glb:
    formats = {5121: 'B', 5123: 'H', 5125: 'I', 5126: 'f'}
    counts = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

    def __init__(self, source):
        data = source.read_bytes()
        magic, version, size, length, mode = struct.unpack_from('<4s4I', data)
        assert (magic, version, size, mode) == (b'glTF', 2, len(data), 0x4E4F534A), source
        self.doc = json.loads(data[20:20+length])
        self.bin = bytearray(data[28+length:])

    def read(self, index):
        accessor = self.doc['accessors'][index]
        view = self.doc['bufferViews'][accessor['bufferView']]
        layout = '<' + self.counts[accessor['type']] * self.formats[accessor['componentType']]
        offset = view.get('byteOffset', 0) + accessor.get('byteOffset', 0)
        stride = view.get('byteStride', struct.calcsize(layout))
        return [struct.unpack_from(layout, self.bin, offset+i*stride)
                for i in range(accessor['count'])]

    def append(self, rows, shape, ctype=5126, bounds=False):
        views = self.doc['bufferViews']
        accessors = self.doc['accessors']
        payload = b''.join(struct.pack('<' + self.counts[shape] * self.formats[ctype], *row)
                           for row in rows)
        self.bin.extend(bytes((-len(self.bin)) % 4))
        accessors.append(dict(bufferView=len(views), componentType=ctype, count=len(rows), type=shape))
        if bounds:
            columns = list(zip(*rows))
            accessors[-1].update(min=list(map(min, columns)), max=list(map(max, columns)))
        views.append(dict(buffer=0, byteOffset=len(self.bin), byteLength=len(payload)))
        self.bin.extend(payload)
        return len(accessors)-1

    def channels(self, name):
        clip = next(a for a in self.doc['animations'] if a['name'] == name)
        return {(self.doc['nodes'][c['target']['node']]['name'], c['target']['path']):
                self.read(clip['samplers'][c['sampler']]['output'])
                for c in clip['channels']}

    def animate(self, name, times, tracks):
        index = self.append(times, 'SCALAR', bounds=True)
        channels, samplers = [], []
        for (node, prop), rows in tracks.items():
            assert len(rows) == len(times)
            relevant = self.doc['nodes'][node].get(prop, IDENTITY if prop == 'rotation' else ZERO)
            if all(norm(sub(row, relevant)) < 1e-7 for row in rows):
                continue
            if prop == 'rotation':
                rows = rows.copy()
                for frame in range(1, len(rows)):
                    if dot(rows[frame-1], rows[frame]) < 0:
                        rows[frame] = scale(rows[frame], -1)
            channels.append(dict(sampler=len(samplers), target=dict(node=node, path=prop)))
            samplers.append(dict(input=index, output=self.append(rows, 'VEC4' if prop == 'rotation' else 'VEC3'),
                                 interpolation='LINEAR'))
        assert channels, name
        self.doc.setdefault('animations', []).append(dict(name=name, channels=channels, samplers=samplers))

    def save(self, target):
        self.doc['buffers'][0]['byteLength'] = len(self.bin)
        packed = json.dumps(self.doc, separators=(',', ':'), ensure_ascii=False).encode()
        packed += b' ' * ((-len(packed)) % 4)
        self.bin.extend(bytes((-len(self.bin)) % 4))
        data = struct.pack('<4s4I', b'glTF', 2, len(packed)+len(self.bin)+28, len(packed), 0x4E4F534A)
        target.write_bytes(data+packed+struct.pack('<2I', len(self.bin), 0x004E4942)+self.bin)


class Rig:
    def __init__(self, glb):
        self.glb = glb
        self.nodes = {n['name']: i for i, n in enumerate(glb.doc['nodes'])}
        self.rest = {n['name']: tuple(n.get('translation', ZERO)) for n in glb.doc['nodes']}
        self.parents = {glb.doc['nodes'][child]['name']: n['name']
                        for n in glb.doc['nodes'] for child in n.get('children', [])}

    def world(self, bone, channels=None, frame=0):
        translation, rotation = self.rest[bone], IDENTITY
        if channels:
            if (bone, 'translation') in channels:
                translation = channels[bone, 'translation'][frame]
            if (bone, 'rotation') in channels:
                rotation = channels[bone, 'rotation'][frame]
        if bone not in self.parents:
            return translation, rotation
        start, orientation = self.world(self.parents[bone], channels, frame)
        return add(start, rotate(orientation, translation)), mul(orientation, rotation)

    def sole(self, side):
        attributes = self.glb.doc['meshes'][0]['primitives'][0]['attributes']
        positions = self.glb.read(attributes['POSITION'])
        joints = self.glb.read(attributes['JOINTS_0'])
        weights = self.glb.read(attributes['WEIGHTS_0'])
        foot = 'Foot'+side
        index = self.glb.doc['skins'][0]['joints'].index(self.nodes[foot])
        origin = self.world(foot)[0]
        return [sub(p, origin) for p, j, w in zip(positions, joints, weights)
                if any(k == index and f > .99 for k, f in zip(j, w))]


def retarget_boatman():
    resident = Rig(Glb(MODELS / "3D-NPC-009_v08/3D-NPC-009_v08.glb"))
    boat = Rig(Glb(MODELS / "3D-NPC-005_v02/character.glb"))
    soles = {side: boat.sole(side) for side in 'LR'}
    assert all(soles.values())
    ratio = sum(norm(boat.rest[n]) for n in ('ShinL', 'FootL')) / sum(
        norm(resident.rest[n]) for n in ('ShinL', 'FootL'))
    for src, target, seconds in (('WalkStart', 'ApproachStart', .78),
                                 ('Walk', 'ApproachWalk', 1.16),
                                 ('WalkStop', 'ApproachStop', .92)):
        clip = next(a for a in resident.glb.doc['animations'] if a['name'] == src)
        times = resident.glb.read(clip['samplers'][0]['input'])
        tracks = resident.glb.channels(src)
        assert abs(times[-1][0]-seconds) < 1e-6
        outputs = {(boat.nodes[name], prop): [] for name, prop in tracks if name in boat.nodes}
        outputs[boat.nodes['Root'], 'translation'] = []
        for frame in range(len(times)):
            hips = add(boat.rest['Hips'], scale(sub(tracks['Hips','translation'][frame], resident.rest['Hips']), ratio))
            pose = {k: v[frame] for k, v in tracks.items()}
            pose['Hips','translation'] = hips
            floors = []
            for side in 'LR':
                thigh, shin, foot = ('Thigh'+side, 'Shin'+side, 'Foot'+side)
                hip = add(hips, boat.rest[thigh])
                source_ankle, foot_rot = resident.world(foot, tracks, frame)
                goal = add(boat.world(foot)[0], scale(sub(source_ankle, resident.world(foot)[0]), ratio))
                line = normal(sub(goal, hip))
                upper, lower = norm(boat.rest[shin]), norm(boat.rest[foot])
                distance = min(upper+lower-.0005, norm(sub(goal,hip)))
                axis = (0., 0., -1.)
                bend = normal(sub(axis, scale(line, dot(axis,line))))
                along = (upper**2-lower**2+distance**2)/(2*distance)
                knee = add(hip, add(scale(line, along), scale(bend, math.sqrt(max(0,upper**2-along**2)))))
                ankle = add(hip, scale(line,distance))
                thigh_rot = align(boat.rest[shin], sub(knee, hip))
                shin_rot = align(boat.rest[foot], sub(ankle, knee))
                pose[thigh,'rotation'] = thigh_rot
                pose[shin,'rotation'] = mul(inverse(thigh_rot), shin_rot)
                pose[foot,'rotation'] = mul(inverse(shin_rot), foot_rot)
                floors.append(min(ankle[1]+rotate(foot_rot,p)[1] for p in soles[side]))
            pose['Root','translation'] = (0., -min(floors), 0.)
            for (name,prop), value in pose.items():
                key = (boat.nodes[name], prop)
                if key in outputs:
                    outputs[key].append(value)
        boat.glb.animate(target, times, outputs)
    boat.glb.save(OUTPUT / 'boatman.glb')
    print(f"Boatman approach stride {0.56*ratio:.9f} H; original clips and mesh retained.")


def bind_matrix(point):
    x, y, z = point
    return (1,0,0,0, 0,1,0,0, 0,0,1,0, -x,-y,-z,1)


def rigid(source, name, left, right, pivots):
    model = Glb(source)
    d = model.doc
    primitive = d['meshes'][0]['primitives'][0]
    points = model.read(primitive['attributes']['POSITION'])
    legs = {i: joint for joint, source_indices in enumerate((left, right), 1) for i in source_indices}
    assert legs and max(legs) < len(points) and len(d['nodes']) == 1
    attributes = primitive['attributes']
    attributes['JOINTS_0'] = model.append([(legs.get(i,0),0,0,0) for i in range(len(points))], 'VEC4', 5121)
    attributes['WEIGHTS_0'] = model.append([(1,0,0,0) for _ in points], 'VEC4')
    d['nodes'][0]['skin'] = 0
    d['nodes'].extend([dict(name='Root', children=[2,3]),
                       dict(name='LegL', translation=pivots[0]),
                       dict(name='LegR', translation=pivots[1])])
    d['skins'] = [dict(skeleton=1, joints=[1,2,3],
                       inverseBindMatrices=model.append([bind_matrix(p) for p in (ZERO,*pivots)], 'MAT4'))]
    d['scenes'][0]['nodes'].append(1)
    foot_points = {j: [sub(p,pivots[j-1]) for i,p in enumerate(points) if legs.get(i)==j] for j in (1,2)}
    ground = min(p[1] for p in points)
    for clip, duration, amplitude, lift in (('Walk',1.,.48,.055),('Run',.68,.72,.095),
                                             ('Climb',.85,.78,.11),('Ride',1.35,.07,.01),
                                             ('Land',.48,.5,.09),('Hit',.18,.22,0),('Fall',.38,.85,.06)):
        times = frame_times(duration,30)
        rotations = [[],[]]
        translations = [[],[]]
        root = []
        for (t,) in times:
            p = t/duration
            for i in (0,1):
                phase = (p+i*.5)%1
                ang = amplitude*math.cos(2*math.pi*phase)
                elevation = lift*math.sin(math.pi*max(0,(phase-.5)*2))
                if clip == 'Ride':
                    ang = -.45+amplitude*math.sin(p*2*math.pi);elevation=0
                elif clip in ('Fall','Hit'):
                    ang = amplitude*(1 if i==0 else -.8)*math.sin(math.pi*p);elevation=0
                elif clip == 'Land':
                    ang *= math.sin(math.pi*p)
                rotations[i].append(pitch(ang))
                translations[i].append(add(pivots[i],(0,elevation,0)))
            feet = [min(translations[i][-1][1]+rotate(rotations[i][-1],v)[1] for v in foot_points[i+1])
                    for i in (0,1)]
            root.append((0,ground-min(feet) if clip in ('Walk','Run','Land','Hit') else 0,0))
        model.animate(clip,times,{(2,'rotation'):rotations[0],(3,'rotation'):rotations[1],
                                 (2,'translation'):translations[0],(3,'translation'):translations[1],
                                 (1,'translation'):root})
    model.save(OUTPUT / (name+'.glb'))


if __name__ == '__main__':
    OUTPUT.mkdir(parents=True, exist_ok=True)
    retarget_boatman()
    for i in range(1,6):
        name = f'unit{i}'
        rigid(CHAPTER.parent/'battle/models'/f'{name}.glb',name,range(144,180),range(216,252),
              ((-.15,.44,0),(.15,.44,0)))
    rigid(CHAPTER/'quality_models/hostile-bow.glb','hostile-bow',range(0,24),range(48,72),
          ((-.15,.535,0),(.15,.535,0)))
    rigid(CHAPTER/'quality_models/instructor-body.glb','instructor-body',range(96,144),range(144,192),
          ((-.07,.288,0),(.07,.288,0)))
    for kind in (2,3):
        name = f'siege-guard-{kind}'
        rigid(HERE/'motion'/f'{name}.glb',name,range(336,408),range(504,576),
              ((-.15,.445,0),(.15,.445,0)))
