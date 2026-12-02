from pathlib import Path
import xml.etree.ElementTree as ET
import math,copy,subprocess,struct
root=Path(__file__).resolve().parent
folder=root/'effects'
doc=ET.parse(folder/'fx_perfect_dodge.efkproj')
children=doc.find('.//Children')
template=list(children)[1]
for child in list(children): children.remove(child)
for i in range(24):
    a=i*math.tau/24
    radius=1.18+(i%3)*.16
    x,y=math.cos(a)*radius,math.sin(a)*radius
    n=copy.deepcopy(template)
    n.find('Name').text=f'inward-{i+1}'
    n.find('.//MaxGeneration/Value').text='3'
    n.find('.//ColorTexture').text='fx_perfect_dodge_mote.png' if i%3 else 'fx_cook_golden_mote.png'
    p=n.find('LocationValues/PVA')
    for key,vals in [('Location',(x,y,0)),('Velocity',(-x/31-y*.014,-y/31+x*.014,0)),('Acceleration',(2*y*.014/31,-2*x*.014/31,0))]:
        v=p.find(key)
        if v is None:v=ET.SubElement(p,key)
        for axis,value in zip('XYZ',vals):
            tag=v.find(axis)
            if tag is None:tag=ET.SubElement(v,axis)
            for k in ['Min','Max','Center']:
                field=tag.find(k)
                if field is None:field=ET.SubElement(tag,k)
                field.text=str(round(value,6))
    children.append(n)
project=folder/'jade_converge.efkproj'
doc.write(project,'utf-8',xml_declaration=True)
modern=Path.home()/'Documents/ChatGPT/AI百度游戏/work/tools/Effekseer-1.80.8/Effekseer1.80.8Win/Tool/bin/Effekseer.exe'
compat=root.parent/'full_campaign_v4/_runtime/compat/Tool/Effekseer.exe'
for exe,args in [(modern,['-o',str(project.with_suffix('.efkefc'))]),(compat,['-e',str(project.with_suffix('.efk'))])]:
    subprocess.run([str(exe),'-cui','-in',str(project),*args],cwd=exe.parent,check=True,timeout=45)
assert struct.unpack('<4si',project.with_suffix('.efk').read_bytes()[:8])==(b'SKFE',1710)
