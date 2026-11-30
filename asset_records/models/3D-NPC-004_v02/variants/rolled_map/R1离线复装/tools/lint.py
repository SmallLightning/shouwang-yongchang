from build import *
from PIL import Image
def lint(folder):
 m=read(folder/'module.json');b=read(folder/m['model']);need(m['id']==folder.parent.name and m['version']==folder.name,'id/version must match folder');need(skeleton(b)==CORE,'bone contract')
 im=Image.open(folder/m['textures'][0]['file']).convert('RGBA');need(im.size==(b['resolution']['width'],b['resolution']['height']),'dimension mismatch');need(tex(b).size==im.size and tex(b).tobytes()==im.tobytes(),'PNG and embedded texture differ: synchronize before submission')
 need(len({e['uuid'] for e in b['elements']})==len(b['elements']),'duplicate element uuid');g,ns,pa,own=index(b);need(set(own)=={e['uuid'] for e in b['elements']},'unparented geometry')
 for n in ns:
  if '~' in n:need(ns[n]['uuid'] in g and pa[n] in CORE and g[ns[n]['uuid']]['origin']==CORE[pa[n]]['origin'] and not any(g[ns[n]['uuid']].get('rotation',[0,0,0])),'module pivot or axis mismatch')
 for f in faces(b):
  u,v,U,V=f['uv'];need(0<=min(u,U)<=max(u,U)<=im.width and 0<=min(v,V)<=max(v,V)<=im.height,'face outside texture');need(f.get('rotation',0)%90==0 and f.get('texture')==0,'unsupported face binding')
 need(set(m['covers']+m['retain'])<=REG.keys(),'unknown body regions');need(len(b['textures'])==1,'one local albedo per module')
if __name__=='__main__':
 for arg in sys.argv[1:] or sorted((P/'modules').glob('*/*')):lint(Path(arg));print('OK',arg)
