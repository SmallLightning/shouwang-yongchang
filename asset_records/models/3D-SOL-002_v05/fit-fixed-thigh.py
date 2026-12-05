"""Fit knee and ankle posture with the original thigh rotations held fixed."""
import math
import runpy
import shutil
import sys
from pathlib import Path

import numpy as np

repo, output = map(Path, sys.argv[1:])
assets = repo / 'asset_records/models'
base = assets / '3D-SOL-002_v04/assembly'
walk = runpy.run_path(str(repo/'tasks/TEAM-ASSET-001/B/dora-preview-v01/walk-contact-v01/forward-travel-v04/build-moving-contact.py'))
model = runpy.run_path(str(assets/'3D-ENM-004_v01/appearance-v14-review/fit-coat-motion.py'))['Model'](base/'character.glb')
shoe_source = runpy.run_path(str(assets/'3D-ENM-004_v01/locomotion-v32-review/build-profile.py'))
shoes = {key: np.unique(np.round(values,9),axis=0) for key,values in shoe_source['shoe_vertices'](model).items()}
lengths = walk['hip_and_legs'](model)
ids, curves = model.ids, model.curves('Walk')
angle = walk['axis_angle']
smoothstep = walk['smoothstep']
times = np.linspace(0,1,481)

def required(time):
    pose = model.world(curves,time)
    cycle_delta = min(abs(time - point) for point in (0.,.5,1.))
    fade = smoothstep((cycle_delta - walk['HOLD']) / (walk['FADE'] - walk['HOLD']))
    stance = 'R' if time < .5 else 'L'
    hip = pose[ids['Hips']][:3,3].copy()
    lowering = 0.
    sides = {}
    for side in 'LR':
        first, second, foot = (pose[ids[label+side]] for label in ('Thigh','Shin','Foot'))
        root_angle = angle(first)
        old_shin = angle(second)
        pitch = angle(foot)
        low = float((shoes['Foot'+side] @ foot[1]).min())
        foot_y = foot[1,3]
        desired_y = (0. if side == stance else fade * max(low,walk['LIFT']/walk['SCALE'])) - (low - foot_y)
        relative = desired_y - first[1,3]
        upper, lower = lengths[side]
        limit = -upper*math.cos(root_angle) - lower*math.cos(min(root_angle,0.))
        lowering = max(lowering, limit-relative)
        sides[side] = root_angle, old_shin, pitch, relative, upper, lower
    return hip, lowering, sides

needs = [required(float(t)) for t in times]
seam_distance = np.minimum(times,1-times)
boundary = seam_distance <= walk['HIP_SEAM_FADE']
bound = max(lowering for (_,lowering,_),included in zip(needs,boundary) if included)
tracks = {name: [] for name in ('Hips','ShinL','FootL','ShinR','FootR')}
for i,(hip,lowering,sides) in enumerate(needs):
    if boundary[i]:
        s = smoothstep((seam_distance[i]-walk['HIP_SEAM_HOLD'])/(walk['HIP_SEAM_FADE']-walk['HIP_SEAM_HOLD']))
        lowering = max(lowering,bound+(lowering-bound)*s)
    tracks['Hips'].append(hip - [0, lowering, 0])
    for side,(hip_angle,old_shin,pitch,y,upper,lower) in sides.items():
        cosine = (-y-lowering-upper*math.cos(hip_angle))/lower
        assert -1.00001 <= cosine <= 1.00001
        theta = math.acos(np.clip(cosine,-1,1))
        expected = [new for new in (-theta,theta) if new<=hip_angle+1e-7]
        found = min(expected,key=lambda new:abs(new-old_shin))
        tracks['Shin'+side].append(found-hip_angle)
        tracks['Foot'+side].append(pitch-found)

tracks = {name:np.asarray(values) for name,values in tracks.items()}
for values in tracks.values():
    assert np.max(abs(values[0]-values[-1]))<1e-6
    values[-1]=values[0]
assembly=output/'assembly'
assembly.mkdir(parents=True)
walk['editor_candidate'](base/'model.bbmodel',assembly/'model.bbmodel','sol002-fixed-thigh',times,tracks,model)
for file in ('atlas.png','packing.json'):
    shutil.copyfile(base/file,assembly/file)
