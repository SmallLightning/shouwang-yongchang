"""Build just the isolated berth mesh, using the chapter model and palette."""
from pathlib import Path
import ast, math, re, sys
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent
OUT = root / "quality_models"
OUT.mkdir(exist_ok=True)
sys.path.insert(0,str(root.parents[2]/"YC-012A"/"tools"))
from glb import GLB
source = (root.parent/"build_quality.py").read_text(encoding="utf-8")
tree = ast.parse(source)
for node in tree.body:
    if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name) and node.targets[0].id=="colors":
        pal = [tuple(bytes.fromhex(c)) for c in ast.literal_eval(node.value)]
    if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name in ("Model","basket"):
        exec(compile(ast.Module([node],[]),"<chapter-model>","exec"))
atlas = Image.new("RGB",(len(pal),1))
atlas.putdata(pal)
m = Model()
for x in np.arange(46.2,54,.75):
    m.box(x,.009,54.8,.68,.09,.11,3)
for j in range(5):
    m.box(49.3,.04-j*.046,55.5-j*.22,1.5,.13,.24,11)
# The model, story actor and rope endpoints use the same berth layout.
config=(root/'DockBerth.lua').read_text(encoding='utf8')
def coord(key):
    return np.array([float(v) for v in re.search(key+r'=\{([^}]+)',config)[1].split(',')])
post = coord('mooring')
bow = coord('skiffBow')
m.bar((post[0],-.26,post[2]),post,.095,4,8)
for j in range(12):
    def point(i):
        t=i/12
        return post*(1-t)+bow*t+[0,-.14*math.sin(t*math.pi),0]
    m.bar(point(j),point(j+1),.022,6,6)
for j in range(3):
    basket(m,53.05+j*.3,.10,55.30,.13)
for x in [53.1,53.92]:
    m.box(x,.54,54.72,.053,.83,.06,3)
for j in range(8):
    x=53.11+j*.075
    m.bar((x,.92,54.72),(x+.23,.22,54.72),.009,7,5)
    m.bar((x,.22,54.72),(x+.23,.92,54.72),.009,7,5)
m.write("dock-stairs-net-lines")
