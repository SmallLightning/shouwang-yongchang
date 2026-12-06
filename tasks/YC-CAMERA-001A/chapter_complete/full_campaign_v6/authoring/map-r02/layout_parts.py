"""Individual timber and masonry parts for the seven approved r02 footprints."""

import math


class Asset:
    def __init__(self, name, size):
        self.name = name
        self.size = size
        self.parts = []

    def add(self, name, vertices, faces, role):
        self.parts.append({"name": name, "vertices": vertices, "faces": faces, "role": role})

    def box(self, name, center, size, role, incline=0):
        x, y, z = center
        a, b, c = (v / 2 for v in size)
        points = [(-a,-b,-c),(a,-b,-c),(a,-b,c),(-a,-b,c),
                  (-a,b,-c),(a,b,-c),(a,b,c),(-a,b,c)]
        co, si = math.cos(incline), math.sin(incline)
        points = [(x + px*co - py*si, y + px*si + py*co, z + pz) for px, py, pz in points]
        self.add(name, points, [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),
                                (2,6,7,3),(3,7,4,0)], role)

    def strip(self, name, x0, x1, profile, thickness, role):
        points = []
        for z, y in profile:
            points.extend([(x0,y,z),(x1,y,z),(x0,y-thickness,z),(x1,y-thickness,z)])
        end = (len(profile)-1)*4
        faces = [(0,1,3,2),(end,end+2,end+3,end+1)]
        for a in range(0,end,4):
            b = a+4
            faces.extend([(a,b,b+1,a+1),(a+2,a+3,b+3,b+2),
                          (a,a+2,b+2,b),(a+1,b+1,b+3,a+3)])
        self.add(name, points, faces, role)


def canopy(asset, tiled):
    w, h, d = asset.size
    eave = h * (.82 if tiled else .84)
    px, pz = w/2-.11, d/2-.09
    for i, (x,z) in enumerate(((-px,-pz),(-px,pz),(px,-pz),(px,pz)), 1):
        asset.box(f"柱础 {i}", (x,.052,z), (.115,.104,.115), "stone")
        asset.box(f"立柱 {i}", (x,(eave+.09)/2,z), (.091,eave-.09,.091), "wood")
        direction = -1 if x > 0 else 1
        asset.box(f"斜撑 {i}", (x+.10*direction,eave-.145,z),
                  (.33,.052,.061), "beam", .66*direction)
    for i, z in enumerate((-pz,pz), 1):
        asset.box(f"檐梁 {i}", (0,eave-.073,z), (w-.10,.083,.09), "beam")
    for i, x in enumerate((-px,px), 1):
        asset.box(f"拉梁 {i}", (x,eave-.046,0), (.08,.075,d-.10), "beam")
    if tiled:
        profile = [(-d/2,eave),(-d*.24,h-.24),(0,h-.042),(d*.24,h-.24),(d/2,eave)]
        asset.strip("瓦面底板", -w/2, w/2, profile, .056, "beam")
        count = max(8, round(w/.19))
        for i in range(count):
            x0 = -w/2+i*w/count
            role = "tile-light" if i%5 == 2 else "tile"
            asset.strip(f"顺坡瓦列 {i+1}", x0+.003, x0+w/count-.003,
                        [(z,y+.024) for z,y in profile], .033, role)
        asset.box("脊瓦带", (0,h-.023,0), (w,.046,.108), "tile")
    else:
        profile = [(-d/2,eave),(-d*.36,eave+.026),(0,h),(d*.36,eave+.026),(d/2,eave)]
        for i in range(6):
            x0 = -w/2+i*w/6
            asset.strip(f"缝合布幅 {i+1}", x0+.002, x0+w/6-.002, profile, .022,
                        "canvas" if i%3 else "canvas-light")
        for i, z in enumerate((-d/2+.013,d/2-.013), 1):
            asset.box(f"垂边 {i}", (0,eave-.017,z), (w,.065,.024), "canvas-light")


def rack(asset, purpose):
    w, h, d = asset.size
    x = .4*w
    if purpose == "bench":
        for i, side in enumerate((-1,1), 1):
            asset.box(f"厚木脚 {i}", (side*x,h*.43,0), (.098,h*.86,d*.72), "beam")
        for i in range(3):
            asset.box(f"凳面木板 {i+1}", (0,h-.027,d*(i-1)/3), (w,.054,d/3-.004),
                      "wood-light" if i == 1 else "wood")
        asset.box("榫接横枨", (0,h*.43,0), (w*.79,.064,d*.25), "beam")
        return
    for i, side in enumerate((-1,1), 1):
        asset.box(f"落地短梁 {i}", (side*x,.045,0), (.105,.09,d*.72), "beam")
        asset.box(f"端柱 {i}", (side*x,h*.45,0), (.092,h*.90,d*.40), "wood")
    if purpose == "shelf":
        for shelf, level in enumerate((h*.25,h-.035), 1):
            for i in range(3):
                asset.box(f"第 {shelf} 层板 {i+1}", (0,level,d*(i-1)/3),
                          (w if shelf == 2 else w*.82,.058,d/3-.005), "wood")
        asset.box("后侧挡条", (0,h*.65,d*.25), (w*.83,.058,.045), "beam")
        return
    asset.box("架顶横木", (0,h-.06,0), (w,.12,d*.71), "beam")
    asset.box("下层横枨", (0,h*.43,0), (w*.81,.075,d*.40), "wood")
    count = 6 if purpose == "yard" else 4
    for i in range(count):
        offset = w*.74*(i/(count-1)-.5)
        asset.box(f"挂木 {i+1}", (offset,h-.12,-d*.29), (.057,.085,d*.20), "wood-light")
        if purpose == "farm":
            asset.box(f"麻绳缠箍 {i+1}", (offset,h-.12,-d*.30), (.062,.09,.025), "bamboo")


def screen(asset):
    w, h, d = asset.size
    for i, x in enumerate((-w*.45,0,w*.45), 1):
        asset.box(f"竹篱脚 {i}", (x,h*.50,0), (.087,h,d), "beam")
        for k, y in enumerate((h*.36,h*.73), 1):
            asset.box(f"箍扎 {i}-{k}", (x,y,0), (.089,.035,d*.92), "bamboo")
    for i, y in enumerate((h*.36,h*.73), 1):
        asset.box(f"穿篱横杆 {i}", (0,y,0), (w,.057,.072), "bamboo")
    for i in range(25):
        x = (i-12)*w*.038
        asset.box(f"竹篾 {i+1}", (x,h*.477,.038 if i%2 else -.038),
                  (.051,h*.68,.027), "bamboo" if i%3 else "wood-light",
                  .13 if i%2 else -.13)


DESIGNS = {
    "B-AWNING": lambda asset: canopy(asset, False),
    "B-SHELF": lambda asset: rack(asset, "shelf"),
    "C-SHED": lambda asset: canopy(asset, True),
    "C-SCREEN": screen,
    "D-RACK": lambda asset: rack(asset, "yard"),
    "E-BENCH": lambda asset: rack(asset, "bench"),
    "F-FRAME": lambda asset: rack(asset, "farm"),
}


def build(placement):
    asset = Asset(placement["id"], placement["size"])
    DESIGNS[asset.name](asset)
    return asset
