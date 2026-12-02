"""Build the YC-001A layered voxel sprites with a shared orthographic camera."""
from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "assets" / "yc-001a"
SCALE = 2
SEED = 2501101
PROJECTION = (38, -27, 20, 29, 24)
GROUND_BOX = (-800, -530, 800, 530)
BRIDGE = (0.36, 6.03, 0.72, 2.62)
RNG = random.Random(SEED)
NEAR = np.array([648, 912, 1642]) / 1642
SUN = np.array([-0.52, -0.30, 0.80])


def project(x, y, z=0):
    a, b, c, d, lift = PROJECTION
    return a * x + b * y, c * x + d * y - lift * z


def rgb(color):
    if isinstance(color, str):
        return tuple(bytes.fromhex(color.removeprefix("#")))
    return color


def tint(color, factor):
    return tuple(max(0, min(255, round(channel * factor))) for channel in rgb(color))


def muted(color, spread=0.06):
    return tint(color, RNG.uniform(1 - spread, 1 + spread))


class Mesh:
    def __init__(self):
        self.polygons = []

    def face(self, points, color):
        points = np.array(points, dtype=np.float64)
        edge_a = points[1] - points[0]
        edge_b = points[2] - points[0]
        normal = np.cross(edge_a, edge_b)
        magnitude = np.linalg.norm(normal)
        if magnitude < 1e-8 or normal @ NEAR <= 1e-8:
            return
        direction = normal / magnitude
        shade = 0.74 + 0.14 * max(0, direction[2]) + 0.13 * max(0, direction @ SUN)
        self.polygons.append((points, tint(color, shade)))

    def box(self, x, y, z, width, depth, height, color):
        a, b, c = x + width, y + depth, z + height
        self.face([(x,y,c), (a,y,c), (a,b,c), (x,b,c)], color)
        self.face([(a,b,z), (x,b,z), (x,b,c), (a,b,c)], color)
        self.face([(a,y,z), (a,b,z), (a,b,c), (a,y,c)], color)

    def strip_x(self, x0, x1, y0, y1, z0, z1, low0, low1, color):
        self.face([(x0,y0,z0), (x1,y0,z1), (x1,y1,z1), (x0,y1,z0)], color)
        self.face([(x1,y1,low1), (x0,y1,low0), (x0,y1,z0), (x1,y1,z1)], color)
        self.face([(x1,y0,low1), (x1,y1,low1), (x1,y1,z1), (x1,y0,z1)], color)
        self.face([(x0,y1,low0), (x1,y1,low1), (x1,y0,low1), (x0,y0,low0)], color)


def tile(mesh, x0, x1, y0, y1, z, color):
    mesh.face([(x0,y0,z), (x1,y0,z), (x1,y1,z), (x0,y1,z)], color)


def raster(mesh, box=None, base=None):
    if box is None:
        points = np.concatenate([face for face, _ in mesh.polygons])
        xs, ys = project(*points.T)
        box = (math.floor(xs.min()) - 3, math.floor(ys.min()) - 3,
               math.ceil(xs.max()) + 4, math.ceil(ys.max()) + 4)
    left, top, right, bottom = box
    width, height = (right - left) * SCALE, (bottom - top) * SCALE
    output = np.asarray(base).copy() if base is not None else np.zeros((height,width,4), dtype=np.uint8)
    depth = np.full((height,width), -np.inf, dtype=np.float32)
    for points, color in mesh.polygons:
        x, y = project(*points.T)
        x, y = (x - left) * SCALE, (y - top) * SCALE
        px, py = np.rint(x).astype(int), np.rint(y).astype(int)
        x0, x1 = max(0, px.min()), min(width, px.max() + 1)
        y0, y1 = max(0, py.min()), min(height, py.max() + 1)
        if x0 >= x1 or y0 >= y1:
            continue
        uv = np.stack((x[:3], y[:3], np.ones(3)), axis=1)
        slope_x, slope_y, offset = np.linalg.solve(uv, points[:3] @ NEAR)
        value = slope_x * np.arange(x0, x1)[None, :] + slope_y * np.arange(y0, y1)[:, None] + offset
        patch = depth[y0:y1, x0:x1]
        mask = Image.new("L", (x1-x0,y1-y0))
        ImageDraw.Draw(mask).polygon(list(zip((px-x0).tolist(),(py-y0).tolist())), fill=255)
        hit = (np.asarray(mask) != 0) & (value >= patch)
        patch[hit] = value[hit]
        output[y0:y1, x0:x1][hit] = (*color, 255)
    result = Image.fromarray(output).resize((right-left, bottom-top), Image.Resampling.LANCZOS)
    return result, box


def window(mesh, x, y, z, w, h, side=False, door=False):
    def part(u, height, span, tall, depth, color):
        if side:
            mesh.box(x, y + u, z + height, depth, span, tall, color)
        else:
            mesh.box(x + u, y, z + height, span, depth, tall, color)
    part(-.051, -.035, w+.10, h+.076, .040, "9b7656")
    part(0, 0, w, h, .049, "4a4237")
    for k in (0, w/2-.025, w-.043):
        part(k, 0, .043, h, .075, "8f674b")
    rails = (.06, h*.47, h*.84) if door else (.02, h*.38, h*.68, h-.052)
    for k in rails:
        part(.021, k, w-.04, .046, .078, "af8560")
    for k in (w*.22, w*.73):
        part(k, .08, .023, h-.14, .073, "795941")
    part(-.079, -.075, w+.157, .059, .106, "baa88f" if not door else "796956")
    if door:
        for k in (w*.44, w*.54):
            part(k, h*.34, .027, .046, .084, "c29c60")


def roof(mesh, x0, y0, w, d, eave):
    mid = y0 + d/2
    edge = d/2 + .24
    left, right = x0-.26, x0+w+.26
    rise = edge * .63

    def z(x, y):
        span = abs(y-mid)/edge
        end = max(0, abs((2*x-left-right)/(right-left))-.77)/.23
        return eave + rise * (1 - span**.85) + .09*span**5 + .092*end**2

    front, rear = mid+edge, mid-edge
    count = math.ceil(2*edge/.18)
    columns = math.ceil((right-left)/.19)
    for j in range(count):
        ya, yb = rear+(front-rear)*j/count, rear+(front-rear)*(j+1)/count
        for i in range(columns):
            xa, xb = left+(right-left)*i/columns, left+(right-left)*(i+1)/columns
            mesh.face([(xa,ya,z(xa,ya)-.034),(xb,ya,z(xb,ya)-.034),
                       (xb,yb,z(xb,yb)-.034),(xa,yb,z(xa,yb)-.034)],"3d4543")
            inset = .009
            # Raised noses and narrow joints give the slate roof its tile rhythm.
            pts = [(xx,yy,z(xx,yy)+.041) for xx,yy in (
                (xa+inset,ya+inset),(xb-inset,ya+inset),
                (xb-inset,yb-inset),(xa+inset,yb-inset))]
            base = RNG.choice(("505b59","56605e","56615c","59625f","4b5755","5d6562","626a65"))
            mesh.face(pts[:3], base)
            mesh.face([pts[0],pts[2],pts[3]], base)
            nose = yb - .025 if (ya+yb)*.5 > mid else ya + .005
            mesh.box(xa+.012,nose,z((xa+xb)/2,nose)+.011,xb-xa-.024,.048,.066,tint(base,1.14))
    for i in range(math.ceil((right-left)/.17)):
        count = math.ceil((right-left)/.17)
        xa, xb = left+(right-left)*i/count, left+(right-left)*(i+1)/count
        mesh.box(xa,mid-.071,z((xa+xb)/2,mid)-.042,xb-xa-.010,.142,.136,muted("626962"))
    for x in (left, right-.112):
        mesh.box(x,mid-.090,z(x,mid)+.03,.113,.170,.115,"787c6d")
    for y in (front-.071,rear):
        for j in range(math.ceil((right-left)/.20)):
            x = left+j*.20
            mesh.box(x,y,z(x,y)-.125,.123,.074,.094,muted("5d5142"))


def lantern(mesh, x, y, z):
    mesh.box(x-.018,y-.019,z+.35,.033,.038,.18,"614735")
    mesh.box(x-.106,y-.098,z+.30,.212,.196,.059,"a95839")
    mesh.box(x-.129,y-.119,z+.067,.258,.238,.240,"cd633b")
    mesh.box(x-.102,y-.123,z+.087,.205,.018,.197,"df8d4d")
    mesh.box(x+.122,y-.092,z+.092,.020,.181,.177,"bc693a")
    for dx in (-.105,-.041,.037,.101):
        mesh.box(x+dx,y+.122,z+.067,.016,.015,.226,"b0603e")
    mesh.box(x-.112,y-.104,z+.028,.225,.213,.056,"a34a31")
    mesh.box(x-.013,y-.012,z-.058,.027,.032,.093,"913e32")


def house(bounds, main):
    x0, y0, x1, y1 = bounds
    w, d = x1-x0, y1-y0
    wall = 2.08 if main else 1.74
    mesh = Mesh()
    mesh.box(x0-.09,y0-.10,0,w+.18,d+.20,.19,"9b9784")
    mesh.box(x0,y0,.16,w,d,wall,"ebe4cf" if main else "dfd9c3")
    for row in range(3):
        for i in range(math.ceil(w/.35)):
            x = x0+(i+row*.44)*.35
            if x < x1-.06:
                mesh.box(x,y1,.032+.083*row,min(.330,x1-x),.023,.065,muted("a6a394",.10))
        for i in range(math.ceil(d/.33)):
            y = y0+(i+(row%2)*.43)*.33
            if y < y1-.06:
                mesh.box(x1,y,.036+.081*row,.028,min(.304,y1-y),.063,muted("adab9a",.09))
    for x in (x0+.11,x0+w*.36,x0+w*.68,x1-.18):
        mesh.box(x,y1-.015,.23,.075,.092,wall-.12,"9e8268")
    mesh.box(x0-.02,y1,.16+wall-.18,w+.04,.11,.103,"87745c")
    mesh.box(x1-.012,y0,.16+wall-.19,.11,d,.101,"85745e")
    mesh.box(x0,y1,.37,w,.024,.026,"d0c8ae")
    if main:
        window(mesh,x0+.34,y1+.003,.74,.76,.79)
        window(mesh,x0+w*.40,y1+.006,.22,.81,1.44,door=True)
        window(mesh,x1-1.06,y1+.006,.77,.69,.73)
        window(mesh,x1+.003,y0+d*.33,.82,.75,.68,side=True)
        mesh.box(x0+w*.38,y1+.062,.053,.98,.26,.096,"aaa590")
        mesh.box(x0+w*.40,y1+.057,.15,.86,.13,.076,"b8b19c")
        lantern(mesh,x1-.37,y1+.20,.87)
    else:
        window(mesh,x0+.30,y1+.002,.64,.62,.66)
        window(mesh,x0+w*.56,y1+.001,.22,.65,1.25,door=True)
        window(mesh,x1+.003,y0+d*.27,.68,.57,.63,side=True)
    eave = wall + .205
    mid = y0 + d/2
    end = eave + (d/2+.24)*.63
    mesh.face([(x1,y0,eave-.04),(x1,y1,eave-.04),(x1,mid,end-.08)],"e6dfc9")
    mesh.box(x1-.014,mid-.041,eave-.068,.053,.084,(end-eave)*.79,"9c8469")
    roof(mesh,x0,y0,w,d,eave)
    return mesh


def bridge_height(x):
    x0,x1,_,_ = BRIDGE
    phase = (x-x0)/(x1-x0)
    return .05 + .99 * max(0, 4*phase*(1-phase))


def bridge():
    deck, rail = Mesh(), Mesh()
    x0,x1,y0,y1 = BRIDGE
    count = 32
    for i in range(count):
        a,b = x0+(x1-x0)*i/count, x0+(x1-x0)*(i+1)/count
        da,db = bridge_height(a),bridge_height(b)
        underside_a = max(-.46, bridge_height(a)-.26-.27*(abs(2*i/count-1)**2))
        underside_b = max(-.46, bridge_height(b)-.26-.27*(abs(2*(i+1)/count-1)**2))
        deck.strip_x(a,b,y0,y1,da-.028,db-.028,underside_a,underside_b,muted("b5ac96",.08))
        for j in range(5):
            ya,yb = y0+(y1-y0)*j/5,y0+(y1-y0)*(j+1)/5
            deck.strip_x(a+.009,b-.007,ya+.011,yb-.011,da+.022,db+.022,da-.018,db-.018,
                         muted("c3baa4",.07))
        deck.strip_x(a+.008,b-.008,y1-.036,y1+.049,da-.083,db-.083,underside_a+.008,underside_b+.008,
                     muted("bdb29b",.10))
    for y, target in ((y0+.024,deck),(y1-.13,rail)):
        for i in range(0,count,2):
            a,b = x0+(x1-x0)*i/count,x0+(x1-x0)*(i+2)/count
            da,db = bridge_height(a),bridge_height(b)
            target.strip_x(a+.012,b-.012,y,y+.144,da+.262,db+.262,da+.021,db+.021,muted("b3aa95",.06))
            target.strip_x(a+.007,b-.006,y-.026,y+.174,da+.322,db+.322,da+.25,db+.25,muted("d0c5ad",.065))
        for i in (0, 5, 11, 17, 23, 28, 31):
            x = x0+(x1-x0)*i/count
            lift = bridge_height(x)
            target.box(x-.056,y-.05,lift+.018,.167,.241,.410,"bcb29a")
            target.box(x-.076,y-.068,lift+.401,.207,.277,.054,"d7cbb2")
    for start in (x0-.39,x1-.055):
        deck.box(start,y0-.08,-.043,.49,y1-y0+.16,.141,"b6ad97")
    return deck, rail


def dock():
    mesh = Mesh()
    x0,x1,y0,y1 = .34,2.65,4.67,6.10
    for x in (x0+.05,x1-.14):
        for y in (y0+.03,y1-.16):
            mesh.box(x,y,-.53,.135,.141,.76,"7c5a40")
            mesh.box(x-.015,y-.012,.214,.165,.171,.058,"b58d64")
    mesh.box(x0,y0,-.024,x1-x0,.14,.11,"8c6850")
    mesh.box(x0,y1-.133,-.024,x1-x0,.15,.11,"8c6347")
    for i in range(13):
        x = x0+i*(x1-x0)/13
        mesh.box(x+.008,y0,.068,(x1-x0)/13-.014,y1-y0,.087,muted("b99369",.13))
        for y in (y0+.12,y1-.15):
            mesh.box(x+.082,y,.156,.025,.026,.014,"746854")
        for y in (y0+.38,y0+.68):
            mesh.box(x+.046,y+RNG.uniform(-.12,.12),.156,.013,.25,.008,muted("ad8963"))
    return mesh


def boat():
    mesh = Mesh()
    x, y = 3.66, 5.74
    stations = ((0,.04,.317),(.25,.33,.21),(.62,.47,.154),(1.14,.50,.15),
                (1.66,.42,.168),(2.02,.22,.225),(2.22,.04,.285))
    for (a,wa,za),(b,wb,zb) in zip(stations,stations[1:]):
        ya,yb = y+a,y+b
        mesh.face([(x+wa*.68,ya,-.289),(x+wb*.68,yb,-.289),(x+wb,yb,zb),(x+wa,ya,za)],"957451")
        mesh.face([(x-wa*.83,ya,-.163),(x+wa*.83,ya,-.163),(x+wb*.83,yb,-.163),(x-wb*.83,yb,-.163)],"977b57")
        if b < .30 or a > 2:
            mesh.face([(x-wa,ya,za),(x+wa,ya,za),(x+wb,yb,zb),(x-wb,yb,zb)],"b58f61")
        for side in (-1,1):
            pts = [(x+side*wa-.052,ya,za),(x+side*wa+.052,ya,za),
                   (x+side*wb+.052,yb,zb),(x+side*wb-.052,yb,zb)]
            mesh.face(pts[:3],"c3a071")
            mesh.face([pts[0],pts[2],pts[3]],"c3a071")
            mesh.face([(x+side*wa+.052,ya,za-.072),(x+side*wb+.052,yb,zb-.072),
                       (x+side*wb+.052,yb,zb),(x+side*wa+.052,ya,za)],"94704d")
    for yy in (.61, 1.34, 1.69):
        mesh.box(x-.42,y+yy,-.007,.84,.134,.076,muted("c7a578"))
    mesh.box(x-.11,y+.88,-.114,.64,.065,.050,"b89d71")
    mesh.box(x+.44,y+.85,-.088,.28,.126,.052,"b7986e")
    for i in range(49):
        t = i/48
        mesh.box(2.55+(x-2.55)*t,6.00+(y-6.00)*t,.235+.062*t-.12*math.sin(math.pi*t),
                 .031,.035,.023,"b5a483")
    return mesh


def foliage(center):
    mesh = Mesh()
    x,y = center
    mesh.box(x-.131,y-.13,0,.27,.24,1.53,"675a43")
    mesh.box(x-.078,y-.065,1.40,.166,.151,.42,"746447")
    mesh.box(x-.49,y-.08,1.34,.63,.159,.154,"6e5c43")
    mesh.box(x+.025,y-.10,1.18,.44,.151,.126,"796648")
    mesh.box(x+.31,y-.073,1.23,.14,.139,.56,"6d5d42")
    cells = set()
    clumps = [(-.37,-.10,2.26, .86,.74,.72),(.46,-.21,2.29,.84,.63,.62),
              (-.12,.40,2.08,.86,.69,.63),(.07,.06,2.65,.76,.69,.63),
              (-.66,.35,1.96,.62,.57,.52),(.74,.30,2.08,.51,.51,.48)]
    step = .18
    for ux,uy,uz,a,b,c in clumps:
        for xx in range(math.floor((ux-a)/step), math.ceil((ux+a)/step)):
            for yy in range(math.floor((uy-b)/step), math.ceil((uy+b)/step)):
                for zz in range(math.floor((uz-c)/step), math.ceil((uz+c)/step)):
                    dist = ((xx*step-ux)/a)**2+((yy*step-uy)/b)**2+((zz*step-uz)/c)**2
                    if dist < RNG.uniform(.79,1.12):
                        cells.add((xx,yy,zz))
    # Cull internal voxels. The visible cubes still have independent material tones.
    for xx,yy,zz in sorted(cells):
        if all(neighbor in cells for neighbor in ((xx+1,yy,zz),(xx,yy+1,zz),(xx,yy,zz+1))):
            continue
        shades = ("547451","597a54","698659","617f53","78905d","819668")
        tone = shades[min(len(shades)-1,max(0,int((zz-9)*.46)+RNG.randrange(3)))]
        mesh.box(x+xx*step,y+yy*step,zz*step,step,step,step,muted(tone,.05))
    return mesh


def person():
    mesh = Mesh()
    mesh.box(-.18,-.095,.013,.132,.205,.18,"394642")
    mesh.box(.047,-.112,.013,.132,.224,.18,"465650")
    mesh.box(-.194,-.117,.012,.158,.264,.064,"3f4b45")
    mesh.box(.044,-.102,.012,.151,.276,.064,"3b4742")
    mesh.box(-.206,-.134,.173,.412,.267,.365,"aa623b")
    mesh.box(-.215,-.145,.432,.429,.279,.244,"a8643e")
    mesh.box(-.209,-.138,.402,.421,.284,.069,"5d5344")
    mesh.box(-.038,.148,.413,.077,.017,.053,"cfaa66")
    for x in (-.27,.177):
        mesh.box(x,-.123,.368,.098,.25,.24,"965b39")
        mesh.box(x+.012,.019,.318,.084,.103,.105,"d6a87c")
    mesh.box(-.092,-.099,.66,.185,.190,.097,"e4be91")
    mesh.box(-.148,-.12,.732,.295,.255,.244,"e3b991")
    mesh.box(-.160,-.136,.899,.316,.282,.155,"424b45")
    mesh.box(-.123,-.118,1.034,.248,.244,.058,"48534a")
    mesh.box(-.163,.127,.891,.327,.046,.056,"3d453f")
    mesh.box(.041,.135,.811,.028,.015,.023,"705345")
    mesh.box(-.066,.135,.811,.026,.015,.021,"705345")
    mesh.box(-.081,.129,.638,.081,.034,.041,"d5c8aa")
    return mesh


def terrain(shadow_meshes):
    left,top,right,bottom = GROUND_BOX
    sx = np.arange(left,right,1/SCALE)[None,:]
    sy = np.arange(top,bottom,1/SCALE)[:,None]
    a,b,c,d,lift = PROJECTION
    denominator = a*d-b*c
    x = (d*sx-b*sy)/denominator
    y = (-c*sx+a*sy)/denominator
    left_bank, right_bank = .45, 5.90
    wx = x - (-.24*lift)*(-b)/denominator
    wy = y - (-.24*lift)*a/denominator
    water = (x > left_bank) & (x < right_bank)
    coast = np.minimum(np.abs(wx-left_bank), np.abs(wx-right_bank))
    wave = np.sin(wy*8.2+wx*2.4+.5*np.sin(wx*8.0)) * (1+.45*np.sin(wy*3.5-wx*5.3))
    wind = np.sin(wy*22.0+wx*1.6)*.45 + np.sin(wy*4.7-wx*5.3)
    water_light = 9*np.exp(-coast*1.4) + 2.1*wave + 1.5*wind + 4.4*np.sin(wy*.57+.7)
    water_light -= 12*np.exp(-((wx-3.3)/1.48)**2-((wy-2.02)/.92)**2)
    water_light -= 9*np.exp(-((wx-3.76)/.74)**2-((wy-7.00)/1.28)**2)
    grass_noise = 4*np.sin(x*.86+y*.52)+3*np.cos(y*.78-x*.62)
    grass_noise += 2*np.sin(x*5.4+np.sin(y*2.4))+1.5*np.cos(y*4.8+np.cos(x*2.8))
    grass_noise += np.random.default_rng(SEED).uniform(-1.15,1.15,grass_noise.shape)
    red = np.where(water, 60+water_light*.46, 139+grass_noise)
    green = np.where(water, 113+water_light, 150+grass_noise)
    blue = np.where(water, 110+water_light*.78, 111+grass_noise*.83)
    base = Image.fromarray(np.stack((red,green,blue,np.full_like(red,255)),axis=-1).clip(0,255).astype(np.uint8))
    glints = Image.new("RGBA",base.size)
    detail = ImageDraw.Draw(glints)

    def screen(u,v,z=0):
        px,py = project(u,v,z)
        return (round((px-left)*SCALE),round((py-top)*SCALE))

    for _ in range(180):
        xx, yy = RNG.uniform(.65,5.71), RNG.uniform(-28,28)
        length = RNG.uniform(.035,.43)
        if xx+length < 5.88:
            detail.line([screen(xx,yy,-.24),screen(xx+length,yy,-.24)],
                        fill=(166,194,170,RNG.randint(16,54)),width=RNG.choice((1,1,2,2)))
    base = Image.alpha_composite(base,glints)
    paving = Mesh()
    for xx0,xx1,yy0,yy1 in ((-9.8,.438,-1.02,10.1),(5.92,10.3,-7.8,6.8),
                            (-9.9,-6.91,-5.4,-1.02),(-4.9,.43,-4.28,-3.17)):
        for row in range(math.ceil((yy1-yy0)/.53)):
            yy = yy0+row*.53
            x_edge = xx0 - (.40 if row%2 else 0.0)
            while x_edge < xx1:
                width = RNG.uniform(.54,.93)
                xa,xb = max(xx0,x_edge+.014), min(xx1,x_edge+width-.015)
                ya,yb = yy+.016,min(yy1,yy+.508)
                if xb-xa > .018 and yb-ya > .018:
                    palette = ("bdb8a3","b9b6a3","c5bea9","b4b2a0","b8b39e","c7c0aa","bebaa8")
                    tile(paving,xa,xb,ya,yb,.008,muted(RNG.choice(palette),.042))
                x_edge += width
    for y in range(-25,26):
        for j in range(4):
            yy = y+j*.25
            for x in (.418,5.90):
                paving.box(x,yy+.012,-.006,.094,.229,.042,muted("b8b7a1",.095))
        for j in range(3):
            yy = y+j*.329
            paving.box(.435,yy+.025,-.237,.054,.29,.209,muted("8e9380",.11))
    for _ in range(150):
        xx,yy = RNG.choice((RNG.uniform(-10,-8.6),RNG.uniform(9.5,13),RNG.uniform(-9,0))),RNG.uniform(-16,15)
        if -9.9 < xx < .5 and -4.4 < yy < 10.25:
            continue
        if 5.75 < xx < 10.43 and -8 < yy < 7:
            continue
        spread = RNG.uniform(.075,.26)
        for _ in range(RNG.randint(4,10)):
            dx,dy = RNG.uniform(-spread,spread), RNG.uniform(-spread,spread)
            wide = RNG.uniform(.022,.096)
            paving.box(xx+dx,yy+dy,0,wide,wide*.76,RNG.uniform(.03,.15),
                       muted(RNG.choice(("839568","75895d","929e6a","a0a777")),.13))
    for bank, side in ((left_bank,-1),(right_bank,1)):
        for yy in (-9.7,-6.3,-4.5,-1.83,3.34,7.1,9.5,11.6):
            for _ in range(14):
                xx = bank + side*RNG.uniform(.045,.20)
                y_stem = yy + RNG.uniform(-.19,.19)
                source = RNG.choice(("778c56","8e9a67","6e8655","a1a976"))
                paving.box(xx,y_stem,0,RNG.uniform(.018,.056),RNG.uniform(.028,.060),
                           RNG.uniform(.11,.33),muted(source,.08))
    paved,_ = raster(paving,GROUND_BOX,base)
    # Ground shadows use the same camera on the swept geometry, with a soft edge.
    shadow = Image.new("L",paved.size)
    shadow_draw = ImageDraw.Draw(shadow)
    for obj in shadow_meshes:
        for face, _ in obj.polygons:
            x,y,z = face.T
            px,py = project(x+z*.31,y+z*.48)
            shadow_draw.polygon(list(zip((px-left).tolist(),(py-top).tolist())), fill=87)
    shadow = shadow.filter(ImageFilter.GaussianBlur(3.5))
    dark = Image.new("RGBA",paved.size,(48,63,51,0))
    dark.putalpha(shadow)
    return Image.alpha_composite(paved,dark), GROUND_BOX


def export(output):
    output.mkdir(parents=True,exist_ok=True)
    house_a_bounds=(-5.64,-3.12,-1.79,-.89)
    house_b_bounds=(-8.37,-.39,-5.83,2.12)
    tree_root=(-1.60,3.07)
    house_a,house_b = house(house_a_bounds,True),house(house_b_bounds,False)
    tree = foliage(tree_root)
    stone_span, stone_rail = bridge()
    pier, craft = dock(),boat()
    ground_image, ground_box = terrain((house_a,house_b,tree,stone_span,pier))
    ground_path=output / "ENV-001_ground_v01.png"
    ground_image.save(ground_path)
    layers=[
        ("ground",ground_path.name,ground_box,None,-200000),
    ]
    for layer, name, mesh, bounds, order in (
        ("span","ENV-001_stone-span_v01.png",stone_span,None,-180000),
        ("house-west","ENV-001_house-west_v01.png",house_b,house_b_bounds,None),
        ("house-quay","ENV-001_house-quay_v01.png",house_a,house_a_bounds,None),
        ("tree","ENV-001_tree_v01.png",tree,(-1.82,2.85,-1.37,3.28),None),
        ("pier","ENV-001_pier_v01.png",pier,(.34,4.67,2.65,6.10),None),
        ("boat","ENV-001_boat_v01.png",craft,(3.17,5.74,4.16,7.96),None),
        ("rail","ENV-001_stone-rail_v01.png",stone_rail,(BRIDGE[0],BRIDGE[3]-.15,BRIDGE[1],BRIDGE[3]+.05),None),
        ("hero","CHAR-001_quay-traveller_v01.png",person(),None,None),
    ):
        rendered, box = raster(mesh)
        rendered.save(output / name)
        layers.append((layer,name,box,bounds,order))
    lines = [
        "-- Generated by tools/generate_yc001a_sprites.py",
        "return {",
        "  projection = {" + ", ".join(map(str,PROJECTION)) + "},",
        "  bridge = {" + ", ".join(map(str,BRIDGE)) + "},",
        "  bridgeBase = 0.05,",
        "  bridgeRise = 0.99,",
        "  layers = {",
    ]
    for layer,name,box,bounds,order in layers:
        left,top,right,bottom = box
        params = [f'name = "{layer}"',f'file = "{name}"',f'left = {left}',f'top = {top}',
                  f'width = {right-left}',f'height = {bottom-top}']
        if bounds:
            params.append("bounds = {" + ", ".join(map(str,bounds)) + "}")
        if order is not None:
            params.append(f"order = {order}")
        lines.append("    {" + ", ".join(params) + "},")
    lines.extend(("  },","}",""))
    (output / "layout.lua").write_text("\n".join(lines),encoding="utf-8",newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=DEFAULT_OUTPUT)
    arguments = parser.parse_args()
    target = arguments.output.resolve()
    if not target.is_relative_to(ROOT) or (target.exists() and any(target.iterdir())):
        parser.error("choose an empty output folder inside the project")
    export(target)
