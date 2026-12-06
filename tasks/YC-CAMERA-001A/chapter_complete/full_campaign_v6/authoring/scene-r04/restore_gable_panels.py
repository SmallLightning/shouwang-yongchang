"""Restore the gable infill to the tiled roof, using the existing roof primitive."""
import argparse
from collections import Counter
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw

from build_props import Asset, GAME, maps, np, surface, write_bbmodel
from build_road_props import pack_charts
from build_roof_flues import export_white, local_roof, height_at
from install_farm_terraces import compact


FAMILIES = {"court-main", "court-side", "house", "hall", "smith", "grain"}
MAP_FIXTURE = GAME.parents[2] / "YC-012A"
STRUCTURES = [row for row in json.loads((MAP_FIXTURE / "source/MAP007.json").read_bytes())["structures"]
              if row["family"] in FAMILIES]
KEYS = tuple(row["id"] for row in STRUCTURES)
NEAR = {key: Path(f"models/{key}_roof.glb") for key in KEYS}
PANELS = {key: f"scene_new/gable-review/{key}.glb" for key in KEYS}
SETTINGS = {key: (512, (100, 86, 74, 65, 56, 48, 40, 34, 28, 24, 20)) for key in KEYS}
SURFACES = {
    "gable-plaster": ((186, 171, 140), .96, "stone"),
    "gable-hall-plaster": ((196, 179, 145), .95, "stone"),
    "gable-wood": ((116, 89, 63), .92, "wood"),
    "gable-smith": ((108, 77, 52), .94, "wood"),
    "gable-grain": ((135, 106, 73), .94, "wood"),
    "gable-frame": ((111, 77, 50), .90, "wood"),
    "gable-endgrain": ((88, 61, 42), .93, "wood"),
}
surface.MATERIALS.update(SURFACES)
GLB = surface.GLB
GROUPS = {
    "explore-north-homes": ("north-house-", "north-court-home-"),
    "explore-south-homes": ("south-house-",),
    "explore-outlying-buildings": ("ancestral-main", "smith-main", "granary-main"),
}
IMAGE_KEYS = ("basecolor", "orm", "normal")


def shaped_prism(asset, name, samples, bottom, front, back, role):
    """Close the section with strips, so convex and concave roof profiles tessellate."""
    vertices = []
    for u, top in samples:
        vertices.extend(((u,bottom,front),(u,top,front),(u,bottom,back),(u,top,back)))
    tail = len(vertices)-4
    faces = [(0,1,3,2),(tail,tail+2,tail+3,tail+1)]
    for a in range(0, tail, 4):
        b = a+4
        faces.extend(((a,b,b+1,a+1),(a+2,a+3,b+3,b+2),
                      (a+1,b+1,b+3,a+3),(a,a+2,b+2,b)))
    asset.add(name, vertices, faces, role)


def prism(asset, roof, across, along, sign, eave, role):
    outside = sign*(along-.015)
    inside = sign*(along-.112)
    front, back = sorted((inside,outside),reverse=True)
    def tile_top(u, a):
        x,z = (a,u) if asset.across else (u,a)
        return height_at(roof,x,z)

    stations = np.linspace(-across+.004, across-.004, 17)
    thickness = np.linspace(back,front,3)
    surface_top = [min(tile_top(u,d) for d in thickness) for u in stations]
    correction = np.full(len(stations), .010)
    patch_checks = []
    # A straight chord between two roof crests can pass through the tile
    # channel between them. Set both ends below every intermediate sample.
    for j,(u,v) in enumerate(zip(stations,stations[1:])):
        fractions = np.linspace(0,1,13)
        caps = np.array([min(tile_top(u+(v-u)*f,d) for d in thickness) for f in fractions])
        peaks = np.array(surface_top[j:j+2])
        chord = peaks[0]+(peaks[1]-peaks[0])*fractions
        correction[j:j+2] = np.maximum(correction[j:j+2],max(chord-caps)+.010)
        patch_checks.append((fractions,caps))
    top_edge = surface_top-correction
    samples = list(zip(stations.tolist(),top_edge.tolist()))
    gaps = []
    for j,(f,tiles) in enumerate(patch_checks):
        clearance = tiles-(top_edge[j]+(top_edge[j+1]-top_edge[j])*f)
        assert clearance.min()>=.009
        gaps.extend(clearance.tolist())
    shaped_prism(asset, f"{'East' if sign>0 else 'West'} shaped infill", samples, eave,
                 front, back, role)
    # The boards seat on the existing wall plate. Posts are recessed under
    # the raking roof, inside the wall line, and stand slightly proud of the infill.
    for column in (-.59,0,.59):
        x = across*column
        width = .116 if column==0 else .080
        a = outside-.017*sign
        top = min(tile_top(u,d) for u in np.linspace(x-width/2,x+width/2,5)
                  for d in (a-.032,a,a+.032))-.025
        top = min(top,np.interp(x,stations,top_edge)-.018)
        asset.box(f"Gable post {sign:+d}/{column:+.2f}",
                  (x,(eave+top)/2,a),(width,top-eave,.064),"gable-frame")
    asset.box(f"Gable wall plate {sign:+d}",(0,eave+.029,outside-.014*sign),
              (2*across-.016,.058,.068),"gable-endgrain")
    return gaps


def build_panel(spec, baseline):
    key = spec["id"]
    p = spec["profileH"]
    across_axis = spec["ridgeAxis"] == "across"
    half_along = p["width" if across_axis else "depth"]/2
    half_across = p["depth" if across_axis else "width"]/2
    asset = Asset(key,(p["width"],p["ridge"],p["depth"]))
    asset.across = across_axis
    roof = local_roof(baseline/NEAR[key],np.zeros(3))
    role = {"hall":"gable-hall-plaster","grain":"gable-grain","smith":"gable-smith",
            "court-side":"gable-wood"}.get(spec["family"],"gable-plaster")
    gaps = []
    for sign in (-1,1):
        gaps.extend(prism(asset,roof,half_across,half_along,sign,p["eave"],role))
    if across_axis:
        for part in asset.parts:
            part["vertices"] = [(z,y,-x) for x,y,z in part["vertices"]]
    for part in asset.parts:
        usage=Counter(tuple(sorted((face[j-1],v))) for face in part["faces"] for j,v in enumerate(face))
        assert set(usage.values())=={2},part["name"]
    return asset, {"probe_count":len(gaps),"clearance_to_exterior_tile_H":[float(min(gaps)),float(max(gaps))],
                   "ridge_axis":spec["ridgeAxis"],"parts":len(asset.parts)}


def white(work, baseline):
    data = {}
    for spec in STRUCTURES:
        asset, output = build_panel(spec,baseline)
        key = spec["id"]
        folder = work/key
        folder.mkdir(parents=True,exist_ok=True)
        write_bbmodel(asset,folder/"white.bbmodel")
        (folder/"white-mesh.json").write_text(json.dumps({
            "id":key,"size":asset.size,"parts":asset.parts,"bakeProfile":(.006,.0015,.058,.009,.025)
        }),encoding="utf-8")
        preview = work.parent/"white-assets"/PANELS[key]
        preview.parent.mkdir(parents=True,exist_ok=True)
        export_white(asset,preview)
        data[key] = output
    (work.parent/"section-fit.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")


def unwrap(work):
    root = work.parent
    white_models = {path:(root/"white-assets"/path).read_bytes() for path in PANELS.values()}
    maps(work,KEYS,PANELS,SETTINGS,lambda *_:None,pack_charts)
    for relative, original in white_models.items():
        target = root/"checker-assets"/relative
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes((root/"white-assets"/relative).read_bytes())
        (root/"white-assets"/relative).write_bytes(original)


class RoofAtlas:
    """Place extra UV charts without changing old texels, dimensions or material count."""
    def __init__(self,model,primitive,active_indices=None,empty_size=None):
        self.model,self.primitive=model,primitive
        mat = model.d["materials"][primitive["material"]]
        pbr = mat["pbrMetallicRoughness"]
        textures = [pbr["baseColorTexture"],pbr["metallicRoughnessTexture"]]
        if "normalTexture" in mat:
            textures.append(mat["normalTexture"])
        self.images = [model.d["images"][model.d["textures"][ref["index"]]["source"]] for ref in textures]
        self.bitmaps = []
        for image in self.images:
            view = model.d["bufferViews"][image["bufferView"]]
            start = view.get("byteOffset",0)
            with Image.open(io.BytesIO(model.buf[start:start+view["byteLength"]])) as bitmap:
                self.bitmaps.append(bitmap.convert("RGB"))
        if empty_size and active_indices is not None and not len(active_indices):
            self.bitmaps=[Image.new("RGB",(empty_size,empty_size)) for _ in self.images]
        self.w,self.h=self.bitmaps[0].size
        assert all(im.size==(self.w,self.h) for im in self.bitmaps)
        self.tick=4
        self.grid_w,self.grid_h=self.w//self.tick,self.h//self.tick
        mask=Image.new("L",(self.grid_w,self.grid_h))
        draw=ImageDraw.Draw(mask)
        uv=model.read(primitive["attributes"]["TEXCOORD_0"])
        original=indices(model,primitive,len(uv)) if active_indices is None else active_indices
        original=original.reshape(-1,3)
        for face in uv[original] * (self.grid_w,self.grid_h):
            draw.polygon([tuple(pair) for pair in face],fill=1)
        self.used=np.array(mask)

    def add(self,pictures,size):
        padding=4
        dim=size//self.tick+2*padding
        occupancy=np.pad(self.used.cumsum(0,dtype=np.int32).cumsum(1),((1,0),(1,0)))
        occupied=occupancy[dim:,dim:]-occupancy[dim:,:-dim]-occupancy[:-dim,dim:]+occupancy[:-dim,:-dim]
        choices=np.argwhere(occupied==0)
        assert choices.size,(size,"No space in this roof atlas")
        # Fill from one end, leaving the other gaps usable for later slots.
        y,x=choices[0]
        self.used[y:y+dim,x:x+dim]=1
        x,y=(x+padding)*self.tick,(y+padding)*self.tick
        margin=padding*self.tick
        self.paste(pictures,(x,y),size,margin)
        return np.array([x/self.w,y/self.h]),np.array([size/self.w,size/self.h])

    def paste(self,pictures,origin,size,margin):
        x,y=origin
        for bitmap,picture in zip(self.bitmaps,pictures,strict=True):
            patch=np.asarray(picture.resize((size,size),Image.Resampling.LANCZOS))
            padding_rgb=((margin,margin),(margin,margin),(0,0))
            bitmap.paste(Image.fromarray(np.pad(patch,padding_rgb,mode="edge")),(int(x-margin),int(y-margin)))

    def embed(self):
        for value,im in zip(self.images,self.bitmaps,strict=True):
            payload=io.BytesIO()
            im.save(payload,format="PNG")
            value["bufferView"]=self.model.view(payload.getvalue())


def indices(model,primitive,count):
    if "indices" in primitive:
        return model.read(primitive["indices"]).ravel()
    return np.arange(count)


def final_assets(work):
    data = {}
    for key in KEYS:
        folder=work/key
        record=json.loads((folder/"mesh.json").read_bytes())
        baked=np.asarray(Image.open(folder/"baked-normal.png").convert("RGB"))
        coverage=np.asarray(Image.open(folder/"uv-coverage.png").convert("L"))
        hit=np.asarray(Image.open(folder/"ray-hit.png").convert("RGB"))[:,:,0]
        area=(coverage>0) & (np.roll(coverage,1,0)>0) & (np.roll(coverage,-1,0)>0)
        area&=(np.roll(coverage,1,1)>0)&(np.roll(coverage,-1,1)>0)
        ratio=float((hit[area]>127).mean())
        assert ratio>.98,(key,ratio)
        normal=surface.encoded_normal(np.load(folder/"relief.npy"),.32,baked)
        Image.fromarray(normal).save(folder/"normal.png")
        pictures=[Image.open(folder/(name+".png")).convert("RGB") for name in IMAGE_KEYS]
        values=surface.attributes(surface.prop_faces(record))
        data[key]=(values,pictures,ratio)
    return data


def integrate(model, parts, sizes, placements, *, marker="ycGablePanels", bounds_tolerance=.001):
    asset = model.d["asset"].setdefault("extras",{})
    if marker in asset:
        raise ValueError(f"Roof already contains {marker}. Supply the unmodified input geometry.")
    prim=model.d["meshes"][0]["primitives"][-1]
    atlas=RoofAtlas(model,prim)
    original={key:model.read(i) for key,i in prim["attributes"].items()}
    attributes={key:[arr] for key,arr in original.items()}
    count=len(original["POSITION"])
    original_count=count
    ids=[indices(model,prim,count)]
    tiles={}
    for key,(vertices,pictures,_) in parts.items():
        picture_id=id(pictures)
        if picture_id not in tiles:
            tiles[picture_id]=atlas.add(pictures,sizes)
        uv_offset,uv_scale=tiles[picture_id]
        values={name:np.asarray(array,dtype=np.float32).copy() for name,array in vertices.items()}
        values["TEXCOORD_0"]=values["TEXCOORD_0"]*uv_scale+uv_offset
        if placements:
            raw=placements[key+"_roof"]
            angle=np.radians(raw["yaw"])
            co,si=np.cos(angle),np.sin(angle)
            rotate=np.array(((co,0,-si),(0,1,0),(si,0,co)))
            values["POSITION"]=values["POSITION"]@rotate+raw["position"]
            values["NORMAL"]=values["NORMAL"]@rotate
            values["TANGENT"][:,:3]=values["TANGENT"][:,:3]@rotate
        for name in attributes:
            if name=="COLOR_0":
                columns=original[name].shape[1]
                values[name]=np.ones((len(values["POSITION"]),columns),dtype=np.float32)
            attributes[name].append(values[name])
        limit=count+len(values["POSITION"])
        ids.append(np.arange(count,limit))
        count=limit
    prim["attributes"]={key:model.acc(np.concatenate(a),f"VEC{a[0].shape[1]}") for key,a in attributes.items()}
    prim["indices"]=model.acc(np.concatenate(ids),"SCALAR",5125 if count>65535 else 5123)
    if not placements:
        current=np.concatenate(attributes["POSITION"])
        np.testing.assert_allclose(current.min(0),original["POSITION"].min(0),atol=bounds_tolerance,rtol=0)
        np.testing.assert_allclose(current.max(0),original["POSITION"].max(0),atol=bounds_tolerance,rtol=0)
    atlas.embed()
    compact(model)
    asset[marker] = list(parts)
    return (count-original_count)//3


def finish(work, baseline, output):
    data=final_assets(work)
    statistics={}
    for key,rel in NEAR.items():
        model=GLB(baseline/rel)
        triangles=integrate(model,{key:data[key]},352,None)
        path=output/rel
        path.parent.mkdir(parents=True,exist_ok=True)
        model.save(path)
        statistics[key]={"added_triangles":triangles,"normal_projection_fraction":data[key][2]}
    contract=json.loads((MAP_FIXTURE/"ASSET_CONTRACT.json").read_bytes())
    placements={item["id"]:item for item in contract["instances"]}
    (output/"scene_new").mkdir(parents=True,exist_ok=True)
    for name,prefixes in {"tactical-scene":KEYS,**GROUPS}.items():
        relative=Path("scene_new")/(name+".glb")
        model=GLB(baseline/relative)
        batch={key:row for key,row in data.items() if key.startswith(prefixes)}
        slot = 96 if name=="tactical-scene" else 112
        statistics[name]={"added_triangles":integrate(model,batch,slot,placements),
                          "atlas_tile":slot,"buildings":list(batch)}
        model.save(output/relative)
    (work.parent/"output-checks.json").write_text(json.dumps(statistics,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("white","maps","finish"))
    parser.add_argument("--baseline",type=Path,default=GAME)
    parser.add_argument("--work",type=Path,required=True)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    if args.stage=="white":
        white(args.work,args.baseline)
    elif args.stage=="maps":
        unwrap(args.work)
    else:
        finish(args.work,args.baseline,args.output)
