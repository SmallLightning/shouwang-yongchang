
import json
from pathlib import Path
import sys

src,dst=map(Path,sys.argv[1:])
m=json.loads(src.read_bytes())
named={c["name"]:c for c in m["elements"]}

def bounds(name,lo,hi,rotation=(0,0,0),origin=None):
    cube=named[name]
    cube["from"],cube["to"]=list(lo),list(hi)
    cube["rotation"]=list(rotation)
    cube["origin"]=origin or [(a+b)/2 for a,b in zip(lo,hi)]
    assert all(a<b for a,b in zip(lo,hi)),name

def span(side,start,end):
    return sorted((side*start,side*end))

def side_box(name,s,x0,x1,y0,y1,z0,z1,a=0,pivot=None):
    xa,xb=span(s,x0,x1)
    bounds(name,[xa,y0,z0],[xb,y1,z1],[0,0,-s*a],pivot)

def shift_axis(cube,axis,center,scale):
    for field in ("from","to","origin"):
        cube[field][axis]=round(center+(cube[field][axis]-center)*scale,6)

bounds("upper shoulder drape",[-2.85,22.18,-1.82],[2.86,23.92,1.84])
bounds("ash inner stand collar",[-1.36,23.28,-1.20],[1.38,25.34,1.17])
bounds("rear shoulder break",[-2.74,21.97,1.75],[2.70,23.72,2.03])
for part in ("lower cheek","chin block"):
    shift_axis(named[part],0,0,.88)
for part in ("long ash lapel","short ash inner lapel"):
    c=named[part]
    c["to"][1]+=.34
for side,label,word in ((-1,"L","left"),(1,"R","right")):
    side_box(f"shoulder join {word}",side,.92,3.68,22.12,24.55,-1.77,1.72,15,[side*1.22,24.24,0])
    side_box(f"bridging shoulder cloth {label}",side,2.78,4.38,21.57,23.42,-1.97,1.89,17,[side*2.91,23.23,0])
    side_box(f"upper short sleeve {label}",side,3.05,5.68,18.26,22.75,-1.91,1.77,4,[side*3.80,22.09,-.05])
    side_box(f"sloped ochre top {label}",side,3.23,5.51,21.23,22.70,-1.73,1.63,18,[side*3.39,22.56,0])
    side_box(f"sleeve side fold {label}",side,3.46,5.75,19.32,21.65,-1.96,1.85,4,[side*3.91,21.96,-.02])
    side_box(f"sleeve folded edge {label}",side,3.48,5.86,17.74,19.42,-1.82,1.69,3,[side*4.15,19.55,0])
    side_box(f"forearm volume {label}",side,3.65,5.90,14.43,19.21,-1.57,1.29,2,[side*4.75,17.90,-.20])
    side_box(f"wide folded front {label}",side,3.60,5.99,15.91,18.03,-1.71,1.37,2,[side*4.75,17.90,-.20])
    side_box(f"deep overlapping cuff {label}",side,3.52,6.11,14.75,16.11,-1.83,1.57,2,[side*4.75,17.90,-.20])
    c=named[f"rear {word} ribbon"]
    shift_axis(c,0,c["origin"][0],1.27)
    c["to"][2]+=.17
    c=named[f"folded hanging headband end {label}"]
    shift_axis(c,0,c["origin"][0],1.36)
    c["to"][2]+=.10
    if side<0:
        c["from"][1]-=.20

# Interior split lining behind both coated fronts and outer belt tip behind the half-wrap.
named["overlapping front split lining"]["to"][2]-=.13
named["overlapping front split lining"]["to"][1]-=.16
named["sash side return R"]["to"][2]+=.27

dst.write_text(json.dumps(m,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
