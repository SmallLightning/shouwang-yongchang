"""Reopen the delivered GLB independently; verify all source face-grid texels.
CPU output is export QA, not a Dora runtime screenshot.
"""
import argparse,base64,io,json,struct
from pathlib import Path
import numpy as np
from PIL import Image
folder=Path(__file__).resolve().parent.parent
asset_name=folder.name
payload=(folder/(asset_name+'.glb')).read_bytes()
magic,version,total=struct.unpack_from('<4sII',payload)
assert magic==b'glTF' and version==2 and total==len(payload)
jl,jtype=struct.unpack_from('<I4s',payload,12);assert jtype==b'JSON'
doc=json.loads(payload[20:20+jl]);off=20+jl
bl,btype=struct.unpack_from('<I4s',payload,off);assert btype==b'BIN\0'
binary=payload[off+8:off+8+bl]
assert all('uri' not in b for b in doc['buffers'])
assert all('uri' not in image for image in doc['images'])
dtype={5126:'<f4',5125:'<u4',5123:'<u2'}
width={'VEC3':3,'VEC2':2,'SCALAR':1}
def array(index):
    a=doc['accessors'][index];v=doc['bufferViews'][a['bufferView']]
    offset=v.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(binary,dtype=dtype[a['componentType']],
        count=a['count']*width[a['type']],offset=offset).reshape(a['count'],width[a['type']])
view=doc['bufferViews'][doc['images'][0]['bufferView']]
texture=np.array(Image.open(io.BytesIO(binary[view.get('byteOffset',0):view.get('byteOffset',0)+view['byteLength']])).convert('RGBA'))
source=json.loads((folder/(asset_name+'.bbmodel')).read_text(encoding='utf-8'))
plan=json.loads((folder/'TEXTURE_PLAN.json').read_text(encoding='utf-8'))
lookup={(f['cube'],f['face']):f for f in plan['faces']}
occupied=np.zeros((1024,1024),dtype=np.uint8)
face_count=0;paint_mismatches=0
for cube in source['elements']:
    if cube['type']!='cube':continue
    for name,face in cube['faces'].items():
        u0,v0,u1,v1=[round(x) for x in face['uv']]
        assert 0<=u0<u1<=1024 and 0<=v0<v1<=1024
        assert not np.any(occupied[v0:v1,u0:u1]);occupied[v0:v1,u0:u1]=1
        grid=lookup[(cube['name'],name)]
        pal={symbol:np.array([int(color[i:i+2],16) for i in [1,3,5]]+[255],dtype=np.uint8) for symbol,color in grid['palette'].items()}
        expected=np.array([[pal[symbol] for symbol in row] for row in grid['rows']])
        actual=texture[v0:v1,u0:u1]
        if not np.array_equal(actual,expected):paint_mismatches+=1
        face_count+=1
assert paint_mismatches==0, f'{paint_mismatches} texture islands differ from their grid plans'

def rotate_y(degrees):
    angle=np.radians(degrees);c,s=np.cos(angle),np.sin(angle)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def scene(opened=False):
    parts=[]
    for node in doc['nodes']:
        if opened and node['name'].endswith('_roof'):continue
        rotation=rotate_y(90) if opened and node['name'].endswith(('_door','_window')) else np.eye(3)
        primitive=doc['meshes'][node['mesh']]['primitives'][0]
        a=primitive['attributes'];p=array(a['POSITION']).astype(float)@rotation.T+np.array(node['translation'])
        uv=array(a['TEXCOORD_0']).astype(float);tri=array(primitive['indices']).reshape(-1,3)
        assert np.all(np.isfinite(p)) and int(tri.max())<len(p)
        assert np.all((uv>=0)&(uv<=1))
        parts.append((p,uv,tri))
    return parts

def render(opened=False,size=800):
    parts=scene(opened)
    position=np.concatenate([p for p,u,i in parts])
    direction=np.array([1,.82,1.0]);direction/=np.linalg.norm(direction)
    right=np.cross([0,1,0],direction);right/=np.linalg.norm(right)
    up=np.cross(direction,right)
    basis=np.array([right,up,direction]).T
    projected=position@basis
    lo,hi=projected[:,:2].min(0),projected[:,:2].max(0)
    scale=size*.86/max(hi-lo);center=(hi+lo)/2
    canvas=np.full((size,size,4),[233,229,223,255],dtype=np.uint8)
    depth=np.full((size,size),-np.inf)
    for p,uv,triangles in parts:
        screen=p@basis
        screen[:,:2]=(screen[:,:2]-center)*scale+size/2
        screen[:,1]=size-screen[:,1]
        for triangle in triangles:
            v=screen[triangle];t=uv[triangle]
            x0,y0=np.maximum(np.floor(v[:,:2].min(0)).astype(int),0)
            x1,y1=np.minimum(np.ceil(v[:,:2].max(0)).astype(int),size-1)
            if x1<x0 or y1<y0:continue
            ax,ay=v[0,:2];bx,by=v[1,:2];cx,cy=v[2,:2]
            den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
            if abs(den)<1e-9:continue
            yy,xx=np.mgrid[y0:y1+1,x0:x1+1];xx=xx+.5;yy=yy+.5
            wa=((by-cy)*(xx-cx)+(cx-bx)*(yy-cy))/den
            wb=((cy-ay)*(xx-cx)+(ax-cx)*(yy-cy))/den;wc=1-wa-wb
            z=wa*v[0,2]+wb*v[1,2]+wc*v[2,2]
            inside=(wa>=-1e-8)&(wb>=-1e-8)&(wc>=-1e-8)&(z>depth[y0:y1+1,x0:x1+1])
            if not np.any(inside):continue
            tu=wa*t[0,0]+wb*t[1,0]+wc*t[2,0]
            tv=wa*t[0,1]+wb*t[1,1]+wc*t[2,1]
            tx=np.clip((tu*texture.shape[1]).astype(int),0,texture.shape[1]-1)
            ty=np.clip((tv*texture.shape[0]).astype(int),0,texture.shape[0]-1)
            color=texture[ty,tx]
            inside &= color[:,:,3]>127
            canvas[y0:y1+1,x0:x1+1][inside]=color[inside]
            depth[y0:y1+1,x0:x1+1][inside]=z[inside]
    if np.count_nonzero(np.isfinite(depth))<size*size*.08:raise ValueError('Render unexpectedly empty')
    return Image.fromarray(canvas)
render().save(folder/'GLB_INDEPENDENT_PREVIEW.png')
render(True).save(folder/'GLB_INDEPENDENT_OPEN.png')
render(size=128).save(folder/'GLB_THUMBNAIL_128.png')
report={'GLB_header_and_chunks':'pass','external_resources':0,'parts':len(doc['nodes']),
    'embedded_texture_size':list(texture.shape[1::-1]),'UV_islands_checked':face_count,
    'UV_overlap_pixels':0,'UV_overflow':0,'texture_plan_mismatches':paint_mismatches,
    'independent_renderer':'CPU triangle rasterizer, nearest sampling, actual delivered GLB only',
    'poses_rendered':['closed','roof hidden, door and window at +90 degrees'],
    'Dora':'not run'}
(folder/'INDEPENDENT_CHECK.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report))
