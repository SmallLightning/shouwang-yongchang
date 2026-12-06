"""Finish the gate paving and the two bearing ends of the existing gangplank."""

import argparse
import json
import re

from pathlib import Path

from build_props import GAME, Asset, np, surface, write_bbmodel


surface.MATERIALS.update({
    "tread": ((158, 147, 126), .94, "stone"),
    "tread-dark": ((145, 137, 121), .95, "stone"),
    "tread-light": ((168, 156, 134), .92, "stone"),
    "edge": ((122, 117, 101), .96, "stone"),
    "dock-tread": ((145, 112, 72), .87, "wood"),
    "dock-tread-light": ((153, 120, 82), .87, "wood"),
    "dock-bearing": ((107, 81, 53), .92, "wood"),
})


def values(source, name, table=False):
    closing = r"\n\}" if table else r"\}\n"
    data = re.search(re.escape(name)+r"=\{(.*?)"+closing, source, re.S).group(1)
    if "{" in data:
        return np.array([[float(value) for value in row.split(",")]
                         for row in re.findall(r"\{([^{}]*)\}", data)])
    return np.array([float(value) for value in data.split(",")])


def slab(asset, name, top, thickness, role):
    lower = [(x, y-thickness, z) for x, y, z in top]
    prism(asset,name,top,lower,role)


def prism(asset,name,top,lower,role):
    asset.add(name,lower+top,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),
                              (2,6,7,3),(3,7,4,0)],role)


def gate_walk():
    source = (GAME / "FortGateApproach.lua").read_text(encoding="utf-8")
    apron = values(source, "A.apron")
    bends = values(source, "A.bends")
    gate = values(source, "A.gate")
    direction = surface.unit(gate-bends[-1])
    points = np.vstack((apron+[-1.12,.25], apron, bends, gate+2.85*direction))
    norm = np.array([surface.unit([-z,x]) for x,z in np.diff(points,axis=0)])
    join = [norm[0]]
    for a,b in zip(norm,norm[1:]):
        miter = surface.unit(a+b)
        join.append(miter / np.dot(miter,b))
    join.append(norm[-1])
    points -= (146,28)
    asset = Asset("main-gate-walk", (8.6,.06,14))
    palette = ("tread","tread","tread-light","tread","tread-dark")
    for i,(a,b) in enumerate(zip(points,points[1:])):
        run = np.linalg.norm(a-b)
        rows = max(1,round(run/.77))

        def point(t, offset, y):
            # Narrow the stair-side edge at the two riser corners.
            left=offset*.78 if offset<0 and i in (2,3) else offset
            right=offset*.78 if offset<0 and i+1 in (2,3) else offset
            p=(1-t)*(a+join[i]*left)+t*(b+join[i+1]*right)
            return (p[0],y,p[1])

        def tile(label, t0, t1, u0, u1, y, depth, role):
            # The positive transverse offset points to the left of travel.
            # Walk the lower ring CCW in the ground plane for outward normals.
            top = [point(t0,u0,y),point(t1,u0,y),point(t1,u1,y),point(t0,u1,y)]
            slab(asset,label,top,depth,role)

        tile(f"Mortar bed {i}",0,1,-.54,.54,.008,.020,"edge")
        for j in range(rows):
            t0,t1=j/rows+.006/run,(j+1)/rows-.006/run
            seam=(.06 if (i+j)%2 else -.055)
            tile(f"Left flag {i}.{j}",t0,t1,-.46,seam-.006,.019,.018,palette[(i*3+j)%5])
            tile(f"Right flag {i}.{j}",t0,t1,seam+.006,.46,.019,.018,palette[(i+j*2+1)%5])
            tile(f"West stone edging {i}.{j}",t0,t1,-.54,-.474,.022,.021,"edge")
            tile(f"East stone edging {i}.{j}",t0,t1,.474,.54,.022,.021,"edge")
    # The yard entrance lands on the same crosswalk that serves the stair
    # foot. Its axis follows the stair, while the existing route turns east.
    stair=(GAME/"FortStair.lua").read_text(encoding="utf-8")
    stair_x=float(re.search(r"local Stair=\{x=([\d.]+),",stair).group(1))
    crosswalk=bends[0][1]+.54
    court=36.04
    limits=(crosswalk,33.98,34.66,35.35,court)

    def yard_tile(label,z0,z1,u0,u1,y0,y1,depth,role):
        def corner(u,z,y):
            width=.54+.12*(z-crosswalk)/(court-crosswalk)
            return (stair_x+u*width-146,y,z-28)
        top=[corner(u1,z0,y0),corner(u1,z1,y1),
             corner(u0,z1,y1),corner(u0,z0,y0)]
        slab(asset,label,top,depth,role)

    yard_tile("Yard crossing subbase",crosswalk,court,-1,1,.008,.008,.019,"edge")
    for row,(a,b) in enumerate(zip(limits,limits[1:])):
        joint=.13 if row%2 else -.10
        toe=a+.004
        heel=b-.004 if b<court else b
        height=.0187 if b==court else .019
        yard_tile(f"Yard west flag {row}",toe,heel,-.88,joint-.01,.019,height,.018,palette[row%len(palette)])
        yard_tile(f"Yard east flag {row}",toe,heel,joint+.01,.88,.019,height,.018,palette[(row+2)%len(palette)])
        for left,right in ((-1,-.89),(.89,1)):
            edge_height=.019 if b==court else .022
            yard_tile(f"Yard edge flag {left} {row}",toe,heel,left,right,.022,edge_height,.020,"edge")
    return asset


def gangplank(berth_source):
    source = berth_source.read_text(encoding="utf-8")
    profile = values(source, "local board", table=True)
    profile[:,0]-=52.43
    asset = Asset("gangplank", (.66,.27,float(np.ptp(profile[:,0]))))

    # Each rendered top face has exactly the interpolated walk height in
    # DockBerth. The inner tongue extends onto the bow footboard.
    def board(label, left, right, depth, role, height_offset=0, first=0, last=None):
        ring=profile[first:last]
        for i, (a,b) in enumerate(zip(ring,ring[1:])):
            za,ya,wa=a;zb,yb,wb=b
            top=[(left*wa,ya+height_offset,za),(right*wa,ya+height_offset,za),
                 (right*wb,yb+height_offset,zb),(left*wb,yb+height_offset,zb)]
            slab(asset,f"{label} {i}",top,depth,role)

    board("Continuous timber core",-1,1,.028,"dock-bearing",-.004)
    board("Left tread",-1,-.345,.014,"dock-tread")
    board("Middle tread",-.328,.329,.014,"dock-tread-light")
    board("Right tread",.346,1,.014,"dock-tread")

    def tread_at(z):
        return np.interp(z,profile[:,0],profile[:,1])

    def bearing(label,x,half,z0,z1,floor0,floor1):
        base=[(x-half,floor0,z0),(x+half,floor0,z0),
              (x+half,floor1,z1),(x-half,floor1,z1)]
        top=[(px,tread_at(z)-.027,z) for px,_,z in base]
        prism(asset,label,top,base,"dock-bearing")

    for sign in (-1,1):
        a,b=sorted((sign*.90,sign*.995))
        edge_start = np.searchsorted(profile[:,0],51.66-52.43)
        edge_stop = np.searchsorted(profile[:,0],52.20-52.43,side="right")
        board(f"Toe edging {sign}",a,b,.035,"dock-bearing",.004,edge_start,edge_stop)
        # Fix the shore heel into bearer blocks on the existing wharf surface.
        bearing(f"Wharf bearer {sign}",sign*.220,.060,-.30,-.05,.034,.034)
        # The sloped tongue passes the gunwale on short saddle blocks.
        base=.169 if sign<0 else .185
        bearing(f"Gunwale saddle {sign}",sign*.172,.040,-.84,-.78,base,base+.017)
        for z,x in ((.150,.244),(-.764,.195),(-.978,.153)):
            asset.box(f"Forged pin {sign} {z}",(sign*x,tread_at(z),z),(.022,.005,.022),"iron")
    return asset


def export(asset, path, review):
    surface.PROP_ATLAS=1024 if asset.name=="main-gate-walk" else 512
    base,orm,relief,density=surface.prop_uvs(asset)
    normal=surface.encoded_normal(relief,.24)
    source={"name":asset.name,"parts":asset.parts,"uvPixelsPerH":density}
    attributes=surface.attributes(surface.prop_faces(source))
    surface.export(path,[(attributes,(base,orm,normal))])
    write_bbmodel(asset,review/(asset.name+"-white.bbmodel"))
    (review/(asset.name+"-source.json")).write_text(json.dumps(source),encoding="utf-8")
    print(f"{asset.name}: {len(attributes['POSITION'])//3} triangles, {density} px/H")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review",required=True)
    parser.add_argument("--berth-source",type=Path,default=GAME/"DockBerth.lua")
    output=parser.add_mutually_exclusive_group()
    output.add_argument("--gangplank-output",type=Path)
    output.add_argument("--gate-output",type=Path)
    args=parser.parse_args()
    review=GAME/args.review
    review.mkdir(parents=True,exist_ok=True)
    if args.gangplank_output:
        export(gangplank(args.berth_source),args.gangplank_output,review)
    elif args.gate_output:
        export(gate_walk(),args.gate_output,review)
    else:
        export(gate_walk(),GAME/"scene_new/main-gate-walk.glb",review)
        export(gangplank(args.berth_source),GAME/"scene_new/05-gangplank-color.glb",review)
