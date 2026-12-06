"""Match the last strip of the playable ground to the adjacent horizon mesh."""
import argparse
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

from blend_horizon_ground import GAME, channels, rgb_linear, smooth, surface
from blend_perimeter_slopes import replace_image, texture_view


LAND = Path("quality_models/land.glb")


def border_sampler(horizon, points):
    primitive, attrs = channels(horizon)
    faces = horizon.read(primitive["indices"]).reshape(-1, 3)
    xyz = horizon.read(attrs["POSITION"])[faces]
    xz = xyz[:, :, [0, 2]]
    dx, dz = xz[:, 1]-xz[:, 0], xz[:, 2]-xz[:, 0]
    det = dx[:, 0]*dz[:, 1]-dx[:, 1]*dz[:, 0]
    top = (abs(det)>1.e-7) & (xyz[:, :, 1].min(1)>-5.8)
    colors = horizon.read(attrs["COLOR_0"])[faces[top]]
    xyz, xz, dx, dz, det = xyz[top], xz[top], dx[top], dz[top], det[top]
    low, high = xz.min(1)-1.e-5, xz.max(1)+1.e-5
    rgb = np.empty((len(points),3))
    for i, p in enumerate(points):
        near = np.flatnonzero(((low<=p) & (high>=p)).all(1))
        delta = p-xz[near,0]
        u = (delta[:,0]*dz[near,1]-delta[:,1]*dz[near,0])/det[near]
        v = (dx[near,0]*delta[:,1]-dx[near,1]*delta[:,0])/det[near]
        hits = (u>=-1.e-5) & (v>=-1.e-5) & (u+v<=1+1.e-5)
        assert hits.any(), p
        bary = np.column_stack((1-u-v,u,v))[hits]
        index = near[hits]
        order = (xyz[index,:,1]*bary).sum(1).argmax()
        rgb[i] = (colors[index[order]]*bary[order,:,None]).sum(0)
    return rgb


def coordinate_axes(land, attrs, size):
    xyz = land.read(attrs["POSITION"])
    top = land.read(attrs["NORMAL"])[:,1]>.9
    grid = np.column_stack((xyz[top][:,[0,2]], np.ones(top.sum())))
    uv = land.read(attrs["TEXCOORD_0"])[top]
    fit = np.linalg.lstsq(grid,uv,rcond=None)[0]
    assert abs(grid@fit-uv).max()<1.e-6
    assert abs(fit[[0,1],[1,0]]).max()<1.e-9
    low,high=xyz[:,[0,2]].min(0),xyz[:,[0,2]].max(0)
    axes=[((np.arange(n)+.5)/n-o)/r for n,o,r in zip(size,fit[2],fit.diagonal())]
    return axes,low,high


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--baseline",type=Path,default=GAME)
    cli.add_argument("--candidate",type=Path,required=True)
    cli.add_argument("--width",type=float,default=4.2)
    args=cli.parse_args()
    assert args.baseline.resolve()!=args.candidate.resolve() and args.width>0
    base=surface.GLB(args.baseline/LAND)
    primitive, attrs=channels(base)
    view=texture_view(base,primitive)
    start=view.get("byteOffset",0)
    image=Image.open(io.BytesIO(base.buf[start:start+view["byteLength"]])).convert("RGBA")
    (x,z),low,high=coordinate_axes(base,attrs,image.size)
    horizon=surface.GLB(args.candidate/"landscape.glb")

    horizontal=np.maximum(z-low[1],0)
    vertical=np.maximum(x-low[0],0)
    row,col=np.nonzero((np.minimum(horizontal,np.maximum(high[1]-z,0))[:,None]<args.width)
                       | (np.minimum(vertical,np.maximum(high[0]-x,0))[None,:]<args.width))
    a,b=x[col],z[row]
    distances=np.column_stack((a-low[0],high[0]-a,b-low[1],high[1]-b))
    axis=distances.argmin(1)
    t=np.take_along_axis(distances,axis[:,None],axis=1)[:,0]
    sample=np.empty((len(row),3))
    profiles=((z,low[0]),(z,high[0]),(x,low[1]),(x,high[1]))
    for edge,(along,fixed) in enumerate(profiles):
        # The border samples are projected onto the actual horizon triangles.
        v0,v1=(1,0) if edge<2 else (0,1)
        grid=np.linspace(low[v0],high[v0],600)
        line=np.empty((len(grid),2))
        line[:,v0]=grid
        line[:,v1]=fixed
        colors=border_sampler(horizon,line)
        pos=along[row[axis==edge] if edge<2 else col[axis==edge]]
        sample[axis==edge]=np.column_stack([np.interp(pos,grid,c) for c in colors.T])
    pixels=np.array(image)
    alpha=pixels[:,:,3].copy()
    source=rgb_linear(pixels[row,col,:3]/255.)
    weight=.92*(1-smooth(0,args.width,t))[:,None]
    color=source*(1-weight)+sample*weight
    srgb=np.where(color>.0031308,1.055*np.maximum(color,0)**(1/2.4)-.055,12.92*color)
    pixels[row,col,:3]=np.rint(srgb.clip(0,1)*255).astype(np.uint8)
    assert np.array_equal(pixels[:,:,3],alpha)

    stream=io.BytesIO()
    Image.fromarray(pixels).save(stream,format="PNG",compress_level=5)
    replace_image(base,view,stream.getvalue())
    output=args.candidate/LAND
    output.parent.mkdir(parents=True,exist_ok=True)
    base.save(output)
    original=surface.GLB(args.baseline/LAND)
    for key in attrs:
        assert np.array_equal(base.read(attrs[key]),original.read(attrs[key])),key
    stats={"land_vertices_and_uvs_unchanged":True,"alpha_unchanged":True,
           "border_blend_width_H":args.width,"affected_pixels":len(row),
           "horizon_profile_samples":2400}
    (args.candidate.parent/"land-edge-check.json").write_text(json.dumps(stats,indent=2)+"\n",encoding="utf-8")
    print(stats)


if __name__=="__main__":
    main()
