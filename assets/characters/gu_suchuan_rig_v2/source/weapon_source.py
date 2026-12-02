from build import *
from PIL import Image
import io,uuid,base64
bmodel=json.loads((r2/'GuSuchuan-ACT-R2.bbmodel').read_bytes());proto=bmodel['elements'][0];colors=[];els=[]
for i,(center,size,color) in enumerate(hilt+blade):
 if color not in colors:colors.append(color)
 j=colors.index(color);c=copy.deepcopy(proto);c.update(name=('Grip and fittings' if i<len(hilt) else 'Blade')+f' {i:02}',uuid=str(uuid.uuid5(uuid.NAMESPACE_URL,'gu-jian/'+str(i))),origin=[0,0,0]);c['from']=((np.array(center)-np.array(size)/2)*16).tolist();c['to']=((np.array(center)+np.array(size)/2)*16).tolist()
 for f in c['faces'].values():f['uv']=[2*j,0,2*j+1,1]
 els.append(c)
im=Image.new('RGBA',(16,16));pix=im.load()
for j,color in enumerate(colors):
 for x in [j*2,j*2+1]:
  for y in range(16):pix[x,y]=tuple(int(255*v**(1/2.2)) for v in color)+(255,)
out=io.BytesIO();im.save(out,format='PNG');t=bmodel['textures'][0];t.update(name='Sword palette',path='',width=16,height=16,uv_width=16,uv_height=16,source='data:image/png;base64,'+base64.b64encode(out.getvalue()).decode())
bmodel.update(name='gu_jian_template',groups=[],animations=[],outliner=[c['uuid'] for c in els],elements=els,resolution=dict(width=16,height=16));(D/'gu_jian_template.bbmodel').write_text(json.dumps(bmodel,ensure_ascii=False),encoding='utf8')
sys.path.insert(0,str(base/'work/polish'))
import importlib.util
sp=importlib.util.spec_from_file_location('bb',base/'work/polish/build.py');bb=importlib.util.module_from_spec(sp);sp.loader.exec_module(bb)
bb.call('open_file',path=str(D/'gu_jian_template.bbmodel'));print(bb.call('validate_model')['text']);r=bb.call('capture_preview',views=['iso_ne'],width=400,height=360,background='#ddd9cc');(D/'validation/weapon-blockbench.png').write_bytes(base64.b64decode(r['data']))

