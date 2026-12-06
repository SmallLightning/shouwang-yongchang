"""Replace the old three-tier border wedges with connected, surveyed terrain."""
import argparse
import json
from pathlib import Path
import subprocess

import numpy as np

from blend_horizon_ground import channels, smooth, surface
from finish_north_orchard import GAME, LAND, LAYOUT, MAP_SOURCE, save, signed_distance
from install_farm_terraces import compact


EPS = 1.e-7
XZ = [0,2]


def partition(polygon,loc,at,direction):
    inside,outside = [],[]
    a = polygon[-1]
    old = direction*(a[loc]-at)
    for b in polygon:
        new = direction*(b[loc]-at)
        if (old>EPS and new<-EPS) or (old<-EPS and new>EPS):
            join = a+(b-a)*(old/(old-new))
            join[loc] = at
            inside.append(join)
            outside.append(join)
        if new>=-EPS:
            inside.append(b)
        if new<=EPS:
            outside.append(b)
        a,old = b,new
    return np.asarray(inside),np.asarray(outside)


def oriented_area(points):
    return .5*(points[:,0]@np.roll(points[:,1],-1)-
               points[:,1]@np.roll(points[:,0],-1))


def area(points):
    return abs(oriented_area(points)) if len(points)>2 else 0.


def split_window(tris,low,high):
    """Retain the original attributes on every facet outside the window."""
    flat = tris[:,:,XZ]
    inspect = ((flat.max(1)>low+EPS) & (flat.min(1)<high-EPS)).all(1)
    inspect &= tris[:,:,1].min(1)>-.05
    outside = []
    crossing = []
    cover = 0.
    for ti in np.flatnonzero(inspect):
        piece = tris[ti]
        discard = []
        for axis,level,sign in ((0,low[0],1),(2,low[1],1),(0,high[0],-1),(2,high[1],-1)):
            piece,rest = partition(piece,axis,level,sign)
            if len(rest)>2 and area(rest[:,XZ])>EPS:
                discard.extend([rest[[0,i,i+1]] for i in range(1,len(rest)-1)
                                if area(rest[[0,i,i+1]][:,XZ])>EPS])
            if len(piece)<3:
                break
        if len(piece)<3 or area(piece[:,XZ])<=EPS:
            inspect[ti] = False
            continue
        outside.extend(discard)
        cover += area(piece[:,XZ])
        line = ((np.abs(piece[:,XZ]-low)<1.e-6)|(np.abs(piece[:,XZ]-high)<1.e-6)).any(1)
        crossing.extend(piece[line,:3])
    expected = np.prod(high-low)
    assert abs(cover-expected)<5.e-3,{"land_coverage":cover,"window_area":expected}
    return inspect,np.asarray(outside).reshape(-1,3,tris.shape[-1]),np.asarray(crossing),cover


def frame_window(low,high,edge_source,ridge):
    points,edges,anchors = [],[],[]
    slots = {}

    def vertex(p):
        key = tuple(np.round(p,6))
        if key not in slots:
            slots[key] = len(points)
            points.append(list(map(float,p)))
        return slots[key]

    for axis,level in ((0,low[0]),(1,low[1]),(0,high[0]),(1,high[1])):
        other = 1-axis
        side = edge_source[np.abs(edge_source[:,XZ[axis]]-level)<1.e-5]
        ordered = sorted((point[XZ[other]],point[1]) for point in side)
        samples = {}
        for along,y in ordered:
            pos = float(np.clip(along,low[other],high[other]))
            key = round(pos,6)
            if key in samples:
                assert abs(samples[key][1]-y)<2.e-4
            samples[key] = (pos,y)
        along = np.asarray(list(samples.values()))
        assert len(along)>1 and abs(along[0,0]-low[other])<1.e-5 and abs(along[-1,0]-high[other])<1.e-5
        ids = [vertex([level,p] if axis==0 else [p,level]) for p,_ in along]
        edges.extend(zip(ids,ids[1:]))
        anchors.append((axis,level,along))
    # Each segment of the approved cutoff is an edge of the new terrain.
    for a,b in zip(ridge,np.roll(ridge,-1,axis=0)):
        count = int(np.ceil(np.linalg.norm(b-a)/1.6))
        ids = [vertex(a+(b-a)*i/count) for i in range(count+1)]
        edges.extend(zip(ids,ids[1:]))
    for x in np.arange(low[0]+.61,high[0],1.58):
        for z in np.arange(low[1]+.79,high[1],1.54):
            if signed_distance(np.array([x]),np.array([z]),ridge)[0]>.18:
                vertex([x,z])
    return {"points":points,"edges":sorted({tuple(sorted(e)) for e in edges})},anchors


def relief(x,z,ridge,margin,east):
    distance = signed_distance(x,z,ridge)
    if east:
        height = 1.50+.23*np.sin(.54*z)+.18*np.sin(.37*z+.28*x)
        offset = height*smooth(.24,2.36,distance)
    else:
        west = 1-smooth(27,96,x)
        spread = 2.10+4.2*west
        height = .95+1.36*west+.32*np.sin(.183*x)+.20*np.sin(.37*x-.41*z)
        offset = height*smooth(.24,spread,distance)
    return offset*smooth(.08,1.08,margin)


def build_window(result,anchors,low,high,ridge,east,uvmap):
    xz = np.asarray(result["points"])
    x,z = xz.T
    faces = np.asarray(result["faces"])
    corners = xz[faces]
    cross = ((corners[:,1,0]-corners[:,0,0])*(corners[:,2,1]-corners[:,0,1])
             -(corners[:,1,1]-corners[:,0,1])*(corners[:,2,0]-corners[:,0,0]))
    # Blender input coordinates are single precision.
    assert np.min(np.abs(cross))>1.e-9
    assert abs(np.abs(cross).sum()/2-np.prod(high-low))<.008
    faces[cross>0] = faces[cross>0][:,[0,2,1]]

    def margin(a,b):
        return np.minimum.reduce((a-low[0],high[0]-a,b-low[1],high[1]-b))

    base = np.full(len(xz),-.012)
    for axis,level,along in anchors:
        near = np.abs(xz[:,axis]-level)<1.e-5
        base[near] = np.interp(xz[near,1-axis],along[:,0],along[:,1])
    distance = margin(x,z)
    lift = relief(x,z,ridge,distance,east)
    pos = np.column_stack((x,base+lift,z))
    delta = .015
    dx = (relief(x+delta,z,ridge,margin(x+delta,z),east)-relief(x-delta,z,ridge,margin(x-delta,z),east))/(2*delta)
    dz = (relief(x,z+delta,ridge,margin(x,z+delta),east)-relief(x,z-delta,ridge,margin(x,z-delta),east))/(2*delta)
    normal = np.column_stack((-dx,np.ones(len(x)),-dz))
    normal /= np.linalg.norm(normal,axis=1)[:,None]
    soil = smooth(.15,.9,lift)*smooth(.2,.95,np.hypot(dx,dz))
    colour = 1-soil[:,None]*np.array([.008,.026,.075])
    uv = np.column_stack((xz,np.ones(len(x))))@uvmap
    dis = signed_distance(x,z,ridge)
    assert np.max(lift[dis<0],initial=0)<1.e-6
    assert np.max(lift[distance<1.e-4],initial=0)<1.e-6
    # A raised facet cannot cross onto the walkable side of the surveyed boundary.
    centers = xz[faces].mean(1)
    beyond = signed_distance(centers[:,0],centers[:,1],ridge)<-1.e-5
    assert np.max(lift[faces[beyond]],initial=0)<1.e-5
    return np.column_stack((pos,normal,uv,colour)),faces,{
        "triangles":len(faces),"max_height_H":float(lift.max()),
        "max_outside_cut_H":float(np.max(lift[faces[beyond]],initial=0)),
        "max_boundary_join_H":float(np.max(lift[distance<1.e-4],initial=0))}


def finish_land(baseline,output,blender,scratch):
    layout = json.loads((MAP_SOURCE/"layout-r01.json").read_bytes())
    west,north,east = [np.asarray(row["polygon"]) for row in layout["cuts"]]
    assert np.array_equal(west[1],north[0]) and np.array_equal(west[2],north[-1])
    merged = np.vstack((west[:1],north[:-1],west[2:]))
    glb = surface.GLB(baseline/LAND)
    marker = glb.d["asset"].setdefault("extras",{})
    assert "ycPerimeterGround" not in marker, "Pass the baseline before the slope refit"
    mesh,attrs = channels(glb)
    assert set(attrs)=={"POSITION","NORMAL","TEXCOORD_0"}
    pos = glb.read(attrs["POSITION"])
    normals = glb.read(attrs["NORMAL"])
    uv = glb.read(attrs["TEXCOORD_0"])
    faces = glb.read(mesh["indices"]).reshape(-1,3)
    rows = np.column_stack((pos,normals,uv)).astype(np.float64)
    top = normals[:,1]>.9
    uvmap = np.linalg.lstsq(np.column_stack((pos[top][:,XZ],np.ones(top.sum()))),uv[top],rcond=None)[0]
    assert np.max(np.abs(np.column_stack((pos[top][:,XZ],np.ones(top.sum())))@uvmap-uv[top]))<1.e-6
    max_x = float(pos[:,0].max())
    windows = [(np.array([0.,0.]),np.array([153.25,27.6]),merged,False),
               (np.array([162.85,64.7]),np.array([max_x,94.1]),east,True)]
    keep = np.ones(len(faces),dtype=bool)
    parts,dependency,config,coverage = [],[],[],[]
    for lo,hi,outline,is_east in windows:
        touched,boundary,source,covered = split_window(rows[faces],lo,hi)
        assert np.all(keep[touched])
        keep[touched] = False
        parts.append(boundary.reshape(-1,8))
        spec,anchors = frame_window(lo,hi,source,outline)
        config.append(spec)
        dependency.append((anchors,lo,hi,outline,is_east,uvmap))
        coverage.append(float(covered))
    request = scratch/"terrain-constraints.json"
    response = scratch/"terrain-triangles.json"
    request.write_text(json.dumps(config),encoding="utf-8")
    command = [str(blender),"--background","--factory-startup","--python-exit-code","2","--python",
               str(Path(__file__).with_name("triangulate_terrain_windows.py")),"--",
               str(request.resolve()),str(response.resolve())]
    process = subprocess.run(command,capture_output=True,text=True,encoding="utf-8",errors="replace",
                             creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    (scratch/"triangulation.log").write_text(process.stdout+process.stderr,encoding="utf-8")
    if process.returncode:
        raise RuntimeError(process.stdout+process.stderr)
    outputs = json.loads(response.read_bytes())
    merged_data = [np.column_stack((rows,np.ones((len(rows),3))))]
    merged_faces = [faces[keep]]
    next_index = len(rows)
    stats = []
    for data in parts:
        extended = np.column_stack((data,np.ones((len(data),3))))
        merged_data.append(extended)
        merged_faces.append(np.arange(next_index,next_index+len(data)).reshape(-1,3))
        next_index += len(data)
    for item,arguments,covered in zip(outputs,dependency,coverage):
        points,indices,info = build_window(item,*arguments)
        info["covered_land_area_H2"] = covered
        stats.append(info)
        merged_data.append(points)
        merged_faces.append(indices+next_index)
        next_index += len(points)
    values = np.concatenate(merged_data)
    indices = np.concatenate(merged_faces)
    assert len(values)<65536 and len(indices)<9000
    for key,data in (("POSITION",values[:,:3]),("NORMAL",values[:,3:6]),
                     ("TEXCOORD_0",values[:,6:8]),("COLOR_0",values[:,8:11])):
        mesh["attributes"][key] = glb.acc(data,f"VEC{data.shape[1]}")
    mesh["indices"] = glb.acc(indices,"SCALAR",5123)
    marker["ycPerimeterGround"] = ["E1","E2","E3"]
    compact(glb)
    save(glb,output,LAND)
    return {"windows":stats,"original_triangles":len(faces),"retained_triangles":int(keep.sum()),
            "current_triangles":len(indices),"current_vertices":len(values)}


def remove_wedges(baseline,output):
    model = surface.GLB(baseline/LAYOUT)
    ground,props = model.d["meshes"][0]["primitives"]
    positions = model.read(ground["attributes"]["POSITION"]).reshape(-1,3,3)
    height = positions[:,:,1]
    slopes = (np.isin(np.round(height,3),np.float32([.006,.74,1.7,3.28])).all(1)
              & (height.max(1)>=.739))
    assert int(slopes.sum())==183
    before = {k:model.read(i).copy() for k,i in props["attributes"].items()}
    for key,index in ground["attributes"].items():
        kept = model.read(index)[np.repeat(~slopes,3)]
        ground["attributes"][key] = model.acc(kept,f"VEC{kept.shape[1]}")
    compact(model)
    for key,index in props["attributes"].items():
        np.testing.assert_array_equal(before[key],model.read(index))
    save(model,output,LAYOUT)
    return int(slopes.sum())


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--baseline",type=Path,default=GAME)
    cli.add_argument("--output",type=Path,required=True)
    cli.add_argument("--blender",type=Path,required=True)
    args = cli.parse_args()
    assert args.baseline.resolve()!=args.output.resolve()
    args.output.mkdir(parents=True,exist_ok=True)
    results = finish_land(args.baseline,args.output,args.blender,args.output)
    results["removed_layout_triangles"] = remove_wedges(args.baseline,args.output)
    (args.output.parent/"geometry.json").write_text(json.dumps(results,indent=2)+"\n",encoding="utf-8")
    print(results)
