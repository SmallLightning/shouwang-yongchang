from pathlib import Path
import json,hashlib,base64,io,uuid,copy,math,sys,os
from PIL import Image,ImageOps
P=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_bytes())
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=1),encoding='utf8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def index(b):
 g={x['uuid']:x for x in b['groups']};nodes={};par={};owner={}
 def rec(t,p):
  n=g[t['uuid']]['name'];nodes[n]=t;par[n]=p
  for c in t['children']:
   if isinstance(c,dict):rec(c,n)
   else:owner[c]=n
 rec(b['outliner'][0],None);return g,nodes,par,owner
def skeleton(b):
 g,ns,pa,_=index(b);return {n:{'parent':pa[n],'origin':g[t['uuid']]['origin'],'rotation':g[t['uuid']].get('rotation',[0,0,0])} for n,t in ns.items() if '~' not in n}
def tex(b):return Image.open(io.BytesIO(base64.b64decode(b['textures'][0]['source'].split(',')[1]))).convert('RGBA')
def embed(b,im,identity):
 buf=io.BytesIO();im.save(buf,format='PNG');t=b['textures'][0];t.update(name='albedo.png',path='',source='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode(),uuid=str(uuid.uuid5(uuid.NAMESPACE_URL,identity)),width=im.width,height=im.height,uv_width=im.width,uv_height=im.height);b['resolution']=dict(width=im.width,height=im.height)
def faces(b):return [f for e in b['elements'] for f in e['faces'].values()]
