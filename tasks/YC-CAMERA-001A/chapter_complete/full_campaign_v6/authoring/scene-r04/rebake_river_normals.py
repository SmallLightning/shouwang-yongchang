"""Rebake non-repeating river normals while preserving the original dock water."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

from blend_horizon_ground import GAME, smooth, surface
from blend_perimeter_slopes import replace_image

sys.path.insert(0, str(GAME))
from build_river_finish import banks


RIVER = Path("quality_models/river.glb")
DOCK_CENTER = (50.5, 51.2)
DOCK_HALF_SPAN = (9.0, 5.8)
DOCK_FADE = 7.2


def asset(path):
    mesh = surface.GLB(path)
    face, = mesh.d["meshes"][0]["primitives"]
    assert len(mesh.d["materials"]) == 1 and face["material"] == 0
    return mesh, face


def picture(mesh, reference):
    texture = mesh.d["textures"][reference["index"]]
    view = mesh.d["bufferViews"][mesh.d["images"][texture["source"]]["bufferView"]]
    start = view.get("byteOffset",0)
    data = bytes(mesh.buf[start:start+view["byteLength"]])
    return view, data


def world_axes(mesh, primitive, texture_size):
    attributes = primitive["attributes"]
    xyz = mesh.read(attributes["POSITION"])
    uv = mesh.read(attributes["TEXCOORD_0"])
    faces = mesh.read(primitive["indices"]).ravel()
    # The inherited two long bends use mirrored terminal coordinates. Fit only the surveyed body.
    mid = (xyz[:,0] > 2)&(xyz[:,0] < 168)
    grid = np.column_stack((xyz[mid][:,[0,2]], np.ones(mid.sum())))
    fit = np.linalg.lstsq(grid,uv[mid],rcond=None)[0]
    assert abs(grid@fit-uv[mid]).max() < 1.e-6
    assert abs(fit[[0,1],[1,0]]).max() < 1.e-8
    x,z = [((np.arange(n)+.5)/n-offset)/scale
           for n,offset,scale in zip(texture_size,fit[2],fit.diagonal())]
    left,right = banks(xyz,faces,x)
    return x,z,left,right


def sheltered_water(x,z):
    dx = np.maximum(np.abs(x-DOCK_CENTER[0])-DOCK_HALF_SPAN[0],0)
    dz = np.maximum(np.abs(z-DOCK_CENTER[1])-DOCK_HALF_SPAN[1],0)
    return np.hypot(dx,dz)


def packets(x,z,left,right):
    """Accumulate compact wind ripples in channel space and a shallow underlying swell."""
    rng = np.random.default_rng(1556)
    width = (right-left)*.5
    middle = (left+right)*.5
    lane = z[:,None]-middle
    # A weak, long swell avoids a perfectly flat seam between packet envelopes.
    broad_phase = 1.08*lane+.075*x+.48*np.sin(.113*x+.037*z[:,None])
    field = (.010*np.sin(broad_phase)+.003*np.sin(2.07*lane-.15*x)).astype("f4")
    count = 0
    for ref in np.arange(x[0]-1.5,x[-1]+3.5,2.95):
        center_x = ref+rng.uniform(-1.25,1.25)
        half = np.interp(center_x,x,width)
        center_z = np.interp(center_x,x,middle)
        start = rng.uniform(-.78,.78)
        for offset in np.arange(-half-1.65+start,half+1.65,2.18):
            offset += rng.uniform(-.65,.65)
            longitudinal = rng.uniform(1.65,4.2)
            lateral = rng.uniform(.32,.82)
            wavelength = rng.uniform(.92,2.28)
            drift = rng.uniform(-.19,.255)
            bending = rng.uniform(-.052,.058)
            phase = rng.uniform(0,2*np.pi)
            strength = rng.uniform(.007,.020)
            ax = np.flatnonzero(abs(x-center_x)<longitudinal*3.25)
            if len(ax)==0:
                continue
            centerline = middle[ax]+offset
            extension = lateral*3.8+2.7
            az = np.flatnonzero((z>min(centerline.min(),center_z+offset)-extension)
                              &(z<max(centerline.max(),center_z+offset)+extension))
            if len(az)==0:
                continue
            u = (x[ax]-center_x)/longitudinal
            dist = z[az,None]-centerline-drift*(x[ax]-center_x)-bending*u*u
            radius = np.sqrt(u*u+(dist/lateral)**2)
            envelope = np.exp(-.5*radius**2)*(1-smooth(2.40,3.18,radius))
            theta = phase+dist*(2*np.pi/wavelength)+.53*u*u
            field[np.ix_(az,ax)] += strength*envelope*np.sin(theta)
            count+=1
    return field, count


def rebake(old,x,z,left,right):
    height,count = packets(x,z,left,right)
    dz,dx = np.gradient(height,float(z[1]-z[0]),float(x[1]-x[0]))
    field = np.stack((-.82*dx,-.82*dz,np.ones_like(height)),axis=-1)
    field /= np.linalg.norm(field,axis=2,keepdims=True)
    distance = sheltered_water(x,z[:,None])
    influence = smooth(0,DOCK_FADE,distance)
    existing = old.astype("f4")/127.5-1.
    mixed = existing+(field-existing)*influence[:,:,None]
    mixed /= np.linalg.norm(mixed,axis=2,keepdims=True)
    result = np.rint(255*np.clip((mixed+1)*.5,0,1)).astype("u1")
    locked = distance==0
    result[locked] = old[locked]
    assert np.array_equal(result[locked],old[locked])
    return result, locked, count


def assert_overlay_coverage():
    # Include the actual art bounds and the glint animation drift, with a texture filter margin.
    for name in ("dock-water-glints","dock-water-reflections"):
        overlay=surface.GLB(GAME/f"v6models/{name}.glb")
        for group in overlay.d["meshes"]:
            for face in group["primitives"]:
                positions=overlay.read(face["attributes"]["POSITION"])
                for ripple in (-.25,.25):
                    assert not np.any(sheltered_water(positions[:,0]+ripple,positions[:,2]+ripple))


def generate(source, output):
    model,primitive = asset(source)
    material, = model.d["materials"]
    roughness = material["pbrMetallicRoughness"]["metallicRoughnessTexture"]
    albedo = material["pbrMetallicRoughness"]["baseColorTexture"]
    normal = material["normalTexture"]
    before = {key:hashlib.sha256(picture(model,ref)[1]).hexdigest()
              for key,ref in (("base_color",albedo),("roughness",roughness),("normal",normal))}
    view, image = picture(model,normal)
    old = np.array(Image.open(io.BytesIO(image)).convert("RGB"))
    x,z,left,right = world_axes(model,primitive,old.shape[1::-1])
    assert_overlay_coverage()
    new,locked,packet_count = rebake(old,x,z,left,right)
    encoded = io.BytesIO()
    Image.fromarray(new).save(encoded,format="PNG",compress_level=6)
    replace_image(model,view,encoded.getvalue())
    output.parent.mkdir(parents=True,exist_ok=True)
    model.save(output)
    original,old_primitive = asset(source)
    installed,part = asset(output)
    assert original.d["materials"]==installed.d["materials"]
    assert original.d["samplers"]==installed.d["samplers"]
    assert part == old_primitive
    for accessor in (*part["attributes"].values(),part["indices"]):
        assert np.array_equal(original.read(accessor),installed.read(accessor))
    assert all(picture(original,r)[1]==picture(installed,r)[1] for r in (albedo,roughness))
    _, packed = picture(installed,normal)
    assert np.array_equal(np.asarray(Image.open(io.BytesIO(packed)).convert("RGB")), new)
    proof = {"geometry_and_uv_exacts":True,"base_color_sha256":before["base_color"],
             "roughness_sha256":before["roughness"],"old_normal_sha256":before["normal"],
             "new_normal_sha256":hashlib.sha256(packed).hexdigest(),
             "atlas_px":[old.shape[1],old.shape[0]],"wind_packets":packet_count,
             "protected_dock_texels":int(locked.sum()),"fade_H":DOCK_FADE,
             "changed_texels":int(np.count_nonzero(np.any(old!=new,axis=2))),
             "draws":1,"triangles":int(model.d["accessors"][part["indices"]]["count"])//3,
             "before_bytes":source.stat().st_size,"after_bytes":output.stat().st_size}
    (output.parents[1].parent/"normal-check.json").write_text(json.dumps(proof,indent=2)+"\n",encoding="utf8")
    print(proof)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,default=GAME/RIVER)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    assert args.source.resolve()!=args.output.resolve()
    generate(args.source,args.output)
