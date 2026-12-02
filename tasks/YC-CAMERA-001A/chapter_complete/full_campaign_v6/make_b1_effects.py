"""Author V6 B1 emitters in the established Effekseer editor and SKFE 1710 pipeline."""
import ast
import math
import struct
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageDraw

here=Path(__file__).resolve().parent
base=here.parent/'full_campaign_v4'
root=here/'effects'
studio=Path.home()/'Documents/ChatGPT/AI百度游戏/work/tools/Effekseer-1.80.8/Effekseer1.80.8Win/Tool/bin/Effekseer.exe'
compat=base/'_runtime/compat/Tool/Effekseer.exe'
# Reuse the verified 1.30 project XML schema without running the V4 batch driver.
source=ast.parse((base/'make_effects.py').read_text(encoding='utf8'))
helpers=[n for n in source.body if isinstance(n,ast.FunctionDef) and n.name in ('layer','text','random_range')]
exec(compile(ast.Module(body=helpers,type_ignores=[]),'effek-schema','exec'))

def image(key,kind):
    pic=Image.new('RGBA',(128,128))
    draw=ImageDraw.Draw(pic)
    if kind=='flame':
        draw.polygon([(14,123),(31,83),(24,62),(44,75),(43,34),(58,50),(73,6),(76,58),(100,40),(95,74),(114,68),(100,109),(89,123)],fill='#d9562699')
        draw.polygon([(40,121),(39,94),(49,101),(59,76),(68,54),(72,85),(90,74),(82,108),(73,122)],fill='#ffb84bd8')
        draw.polygon([(55,121),(55,105),(67,86),(71,105),(76,95),(71,121)],fill='#fff0afd8')
    elif kind=='ember':
        draw.polygon([(64,31),(74,51),(68,90),(53,98),(55,68)],fill='#ffc957e0')
        draw.rectangle((61,55,66,79),fill='#fff1b8')
    elif kind=='jade':
        draw.arc((5,37,122,99),5,173,fill='#8cd3bb',width=5)
        draw.arc((5,37,122,99),184,352,fill='#a4e6cc',width=3)
        for x,y in [(19,42),(55,28),(83,45),(107,60)]:
            draw.rectangle((x,y,x+4,y+4),fill='#ccf4d3')
    else:
        draw.polygon([(12,89),(85,25),(116,14),(102,42),(32,99)],fill='#deb484')
        draw.polygon([(20,84),(96,24),(86,40)],fill='#8c593b')
    file=key+'_'+kind+'.png'
    pic.save(root/file)
    return file

specs={
 'rally_flame':[('flame',1.65,49,12,.021,.016,.007),('ember',.32,42,22,.045,.039,.001)],
 'fx_wall_step':[('jade',.70,23,1,0,.002,.046),('ember',.16,18,4,.035,.035,0)],
 'fx_gate_splinter':[('wood',.28,39,25,.075,.038,.005),('ember',.18,26,6,.059,.030,0)],
}
staging=here/'_runtime/b1-effect-export'
staging.mkdir(parents=True,exist_ok=True)
drive=next(d for d in ("R:","S:","T:","Z:") if not Path(d+"/").exists())
subprocess.run(["subst",drive,str(here)],check=True)
virtual=Path(drive+"/")
try:
    for effect,layers in specs.items():
        doc=ET.Element('EffekseerProject')
        branch=ET.SubElement(doc,'Root')
        text(branch,'Name','Root')
        children=ET.SubElement(branch,'Children')
        for name,*params in layers:
            layer(children,name,image(effect,name),*params)
        for k,v in [('ToolVersion','1.30'),('Version',3),('StartFrame',0),('EndFrame',100),('IsLoop','False')]:
            text(doc,k,v)
        project=root/(effect+'.efkproj')
        ET.ElementTree(doc).write(project,encoding='utf-8',xml_declaration=True)
        subprocess.run([str(studio),'-cui','-in',str(virtual / "effects" / project.name),'-o',str(virtual / "effects" / (effect+".efkefc")),'-e',str(virtual / "_runtime/b1-effect-export" / (effect+".efk")),'-m','1'],cwd=studio.parent,check=True,timeout=40)
        runtime=project.with_suffix('.efk')
        subprocess.run([str(compat),'-cui','-in',str(virtual / "effects" / project.name),'-e',str(virtual / "effects" / runtime.name),'-m','1'],cwd=compat.parent,check=True,timeout=40)
        data=runtime.read_bytes()
        assert data[:4]==b'SKFE' and struct.unpack_from('<i',data,4)[0]==1710
        print(effect,len(data),'SKFE 1710')
finally:
    subprocess.run(["subst",drive,"/d"],check=True)
