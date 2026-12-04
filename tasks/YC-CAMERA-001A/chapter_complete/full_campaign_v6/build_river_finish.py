"""Bake V6 river materials and remove obsolete geometric highlights."""
import argparse
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image

from bake_dock_water import river_mask, ribbon
from bake_weather_sky import Mesh
from build_dock_structure import linear
from build_environment_finish import GLB, ROOT, TERRAIN, primitive, source
from build_surface_details import encoded


def banks(vertices, indices, x):
    """Intersect the original river triangles with each texture column."""
    triangles = vertices[indices].reshape(-1, 3, 3)[:, :, [0, 2]]
    starts, ends = triangles.reshape(-1, 2), np.roll(triangles, -1, axis=1).reshape(-1, 2)
    left = np.full(len(x), np.inf)
    right = np.full(len(x), -np.inf)
    for start, end in zip(starts, ends):
        if abs(end[0]-start[0]) < 1e-7:
            continue
        overlap = (x >= min(start[0],end[0])) & (x <= max(start[0],end[0]))
        crossing = start[1] + (x[overlap]-start[0]) * (end[1]-start[1]) / (end[0]-start[0])
        left[overlap] = np.minimum(left[overlap], crossing)
        right[overlap] = np.maximum(right[overlap], crossing)
    assert np.isfinite(left).all() and np.isfinite(right).all()
    return left, right


def smooth(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def river(output, normal_map=True):
    name = TERRAIN / "river.glb"
    glb = GLB(ROOT.parent / name)
    mesh = primitive(glb)
    attributes = mesh["attributes"]
    vertices = glb.read(attributes["POSITION"])
    indices = (glb.read(mesh["indices"]).ravel() if "indices" in mesh else np.arange(len(vertices)))
    lower, upper = vertices[:, [0,2]].min(0), vertices[:, [0,2]].max(0)
    extent = upper-lower
    width, height = 2048, 512
    x = lower[0] + (np.arange(width)+.5)*extent[0]/width
    z = lower[1] + (np.arange(height)[:,None]+.5)*extent[1]/height
    left, right = banks(vertices, indices, x)
    center = (left+right)*.5
    lane = z-center
    side = np.maximum(0, np.minimum(z-left, right-z))
    shallow = 1-smooth(side/2.15)
    near_bank = (1-smooth(side/.49))*.55
    broad = (.62*np.sin(x*.21+lane*.31) + .38*np.sin(x*.49-lane*.48))
    rng = np.random.default_rng(1556)
    warp = np.asarray(Image.fromarray(rng.normal(0,1,(28,88)).astype(np.float32))
                      .resize((width,height), Image.Resampling.BICUBIC))
    patches = np.asarray(Image.fromarray(rng.random((16,55),dtype=np.float32))
                         .resize((width,height), Image.Resampling.BILINEAR))
    phase = lane*7.9+x*2.8+2.45*warp+1.25*np.sin(.66*x+lane*.67)
    cross = lane*11.8-x*4.4-2.1*warp+1.11*np.cos(lane*2.3+x*.54)
    dispersed = lane*5.7+x*6.5+3.4*warp
    wave = (.32+.68*patches)*(.52*np.sin(phase)+.35*np.sin(cross)+.23*np.sin(dispersed))
    core = np.full((height,width,3), [83, 125, 124], dtype=np.float32)
    core += shallow[:,:,None]*[24,20,11]
    core += near_bank[:,:,None]*[-6,-9,-10]
    core += broad[:,:,None]*[5.2,6.7,7.4]
    core += wave[:,:,None]*[4.5,6.0,5.5]
    paint = Image.fromarray(np.rint(np.clip(core,0,255)).astype(np.uint8))
    glb.texture(paint)
    glb.d["samplers"][0].update(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)
    pbr = glb.d["materials"][0]["pbrMetallicRoughness"]
    pbr.update(roughnessFactor=.34, metallicFactor=0)
    uv = (vertices[:,[0,2]]-lower)/extent
    attributes["TEXCOORD_0"] = glb.acc(uv, "VEC2")
    if normal_map:
        gradient_z, gradient_x = np.gradient(wave, extent[1]/height, extent[0]/width)
        normal = np.stack((-gradient_x*.021,-gradient_z*.019,np.ones_like(wave)), axis=-1)
        normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
        pixels = np.rint((normal*.5+.5)*255).astype(np.uint8)
        glb.d["images"].append(encoded(pixels, glb))
        glb.d["textures"].append({"source": 1, "sampler": 0})
        glb.d["materials"][0]["normalTexture"] = {"index": 1, "scale": .85}
        # U increases along +X and V along +Z. N cross T points towards -Z.
        attributes["TANGENT"] = glb.acc(np.tile([1,0,0,-1], (len(vertices),1)), "VEC4")
    target = output / name
    target.parent.mkdir(parents=True, exist_ok=True)
    glb.save(target)


def river_dressing(output):
    rel = Path("v6models/river-far.glb")
    glb = GLB(source(rel))
    mesh = primitive(glb)
    attrs = mesh["attributes"]
    position = glb.read(attrs["POSITION"])
    color = glb.read(attrs["COLOR_0"])
    indices = glb.read(mesh["indices"]).reshape(-1,3)
    floating = np.all(np.isclose(color,linear([185,214,202]),atol=2e-6), axis=1)
    selected = np.any(floating[indices],axis=1)
    keep = indices[~selected]
    vertices, rebuilt = np.unique(keep.ravel(), return_inverse=True)
    result = GLB()
    result.d["materials"] = glb.d["materials"]
    result.d["extensionsUsed"] = glb.d["extensionsUsed"]
    result.d["nodes"] = glb.d["nodes"]
    result.d["meshes"] = [{"primitives":[{
        "attributes": {"POSITION": result.acc(position[vertices], "VEC3"),
                       "COLOR_0": result.acc(color[vertices], "VEC3")},
        "indices": result.acc(rebuilt, "SCALAR", 5123), "material": 0,
    }]}]
    path = output / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    result.save(path)
    print("Removed", int(selected.sum()), "raised river triangles")


def dock(output):
    folder = output / "v6models"
    wet = river_mask()
    rng = Random(1661)
    glints, reflections = Mesh(), Mesh()
    count = 0
    for _ in range(512):
        if count == 27:
            break
        count += ribbon(glints, wet, rng.uniform(43.7, 56.7), rng.uniform(48.3, 53.5),
                        rng.uniform(.20, .68), rng.uniform(.023, .052), rng.uniform(-.13,.13),
                        (.62, .82, .83), rng.uniform(.10,.21), -.090, .058)
    assert count == 27
    for i in range(12):
        z = 50.31 + .101*i
        x = 49.8 + .11*np.sin(i*1.8)
        ribbon(reflections, wet, x,z,1.23-.031*i,.061,.025,
               (.10,.17,.18),.24-.009*i,-.092)
    glints.save(folder/"dock-water-glints.glb")
    reflections.save(folder/"dock-water-reflections.glb")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--plain-water", action="store_true", help="Base color only for the Dora comparison")
    args = parser.parse_args()
    assert args.output.resolve() != ROOT.resolve(), "Bake into a review directory"
    river(args.output, not args.plain_water)
    river_dressing(args.output)
    dock(args.output)