"""Author original two-layer Effekseer emitters and export through the local 1.80.8 CLI."""
import math,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
R=Path(__file__).resolve().parent/"effects"
R.mkdir(exist_ok=True)
staging=R.parent/"_runtime"/"export-1810"
staging.mkdir(parents=True,exist_ok=True)
exe=Path.home()/"Documents/ChatGPT/AI百度游戏/work/tools/Effekseer-1.80.8/Effekseer1.80.8Win/Tool/bin/Effekseer.exe"
styles={"combo_heavy":("blade","#f7dfbd","#db593e",22),"perfect_dodge":("jade","#6fa597","#bdebd1",44),"rally_horn":("seal","#f1bd67","#bf5544",48),"oil_fire":("flame","#f3a64e","#886f67",34),"boss_break":("cross","#fff0ca","#e7b55e",25),"cook_golden":("star","#efc874","#ecdcc3",42)}
def text(p,key,value): ET.SubElement(p,key).text=str(int(value) if isinstance(value,float) and value.is_integer() else value)
def random_range(p,key,lo,hi):
    v=ET.SubElement(p,key)
    for tag,n in [('Center',(lo+hi)/2),('Min',lo),('Max',hi)]:text(v,tag,n)
def layer(root,name,image,size,lifetime,count,spread,lift,expand):
    n=ET.SubElement(root,'Node');text(n,'Name',name);com=ET.SubElement(n,'CommonValues')
    text(ET.SubElement(com,'MaxGeneration'),'Value',count);random_range(com,'Life',lifetime,lifetime);random_range(com,'GenerationTime',1,1)
    loc=ET.SubElement(n,'LocationValues');text(loc,'Type',1);pva=ET.SubElement(loc,'PVA')
    vel=ET.SubElement(pva,'Velocity')
    for axis in 'XZ':random_range(vel,axis,-spread,spread)
    random_range(vel,'Y',lift*.6,lift*1.4)
    sc=ET.SubElement(n,'ScalingValues');text(sc,'Type',1);p=ET.SubElement(sc,'PVA')
    for key,val in [('Scale',size),('Velocity',expand)]:
        v=ET.SubElement(p,key)
        for axis in 'XYZ':random_range(v,axis,val,val)
    mat=ET.SubElement(n,'RendererCommonValues');text(mat,'ColorTexture',image);text(mat,'AlphaBlend',1)
    text(mat,'FadeOutType',1);text(ET.SubElement(mat,'FadeOut'),'Frame',lifetime*.42)
    ET.SubElement(ET.SubElement(n,'DrawingValues'),'Sprite');ET.SubElement(n,'Children')
for key,(shape,color,accent,life) in styles.items():
    prefix='fx_'+key
    for detail in (False,True):
        im=Image.new('RGBA',(128,128));d=ImageDraw.Draw(im);ink=accent if detail else color
        if detail and shape in ('flame','star'):
            for x,y,r in [(57,74,19),(74,58,15),(62,44,11)]:d.ellipse((x-r,y-r,x+r,y+r),fill=ink+'88')
        elif detail:d.polygon([(64,37),(71,58),(68,78),(59,88),(56,64)],fill=ink)
        elif shape=='blade':
            d.polygon([(5,102),(25,66),(51,39),(90,19),(124,14),(88,30),(57,48),(31,73)],fill=color);d.arc((6,12,184,175),196,262,fill=accent,width=4)
        elif shape in ('jade','seal'):
            for rx,ry,w in [(58,25,4),(49,20,2)]:d.ellipse((64-rx,64-ry,64+rx,64+ry),outline=ink,width=w)
            for i in range(8):
                a=i*math.pi/4;x=64+53*math.cos(a);y=64+23*math.sin(a);d.rectangle((x-2,y-2,x+2,y+2),fill=accent)
        elif shape=='flame':
            d.polygon([(37,103),(24,75),(42,82),(47,43),(58,57),(70,13),(76,64),(91,48),(101,78),(83,103)],fill=color);d.polygon([(53,99),(48,78),(62,83),(70,58),(78,85),(73,100)],fill='#ffdeb0')
        else:
            for i in range(2 if shape=='cross' else 1):
                r=51 if i==0 else 33;a=i*.785+.12
                pts=[(64+math.cos(a+j*math.pi/4)*(r if j%2==0 else 6),64+math.sin(a+j*math.pi/4)*(r if j%2==0 else 6)) for j in range(8)]
                d.polygon(pts,fill=ink)
        im.save(R/(prefix+('_mote' if detail else '')+'.png'))
    # Third emitter gives each skill its own expanding or lifting silhouette.
    extra=Image.new("RGBA",(128,128));e=ImageDraw.Draw(extra)
    if shape in ("cross","jade"):
        segments=8 if shape=="cross" else 4
        for j in range(segments):
            start=j*360/segments
            e.arc((6,34,122,93),start+5,start+360/segments-5,fill=accent+"ce",width=2)
    elif shape=="seal":
        for x,y in [(25,82),(43,77),(66,86),(87,72),(104,81)]:
            e.polygon([(x-4,y),(x-2,y-11),(x+3,y-22),(x+2,y-9),(x+5,y-14),(x+4,y)],fill=accent+"c8")
    elif shape=="flame":
        for x,y,r in [(46,73,19),(74,76,22),(57,59,15),(66,40,12),(75,27,6)]:
            e.ellipse((x-r,y-r,x+r,y+r),fill="#6e645b78")
        extra=extra.filter(ImageFilter.GaussianBlur(3))
    elif shape=="star":
        for j in range(3):
            points=[(47+j*11+4*math.sin(i*.35+j),96-i*2) for i in range(36)]
            e.line(points,fill="#efdcaf98",width=2)
        extra=extra.filter(ImageFilter.GaussianBlur(.8))
    else:
        for x,y in [(31,96),(40,77),(59,53),(86,38),(106,31)]:
            e.line([(x,y),(x+3,y-6)],fill=accent+"da",width=2)
    extra.save(R/(prefix+"_wake.png"))
    doc=ET.Element('EffekseerProject');root=ET.SubElement(doc,'Root');text(root,'Name','Root');children=ET.SubElement(root,'Children')
    layer(children,shape,prefix+'.png',1.35,life,1,0,.003,.035 if shape!='flame' else .019)
    layer(children,'embers',prefix+'_mote.png',.32,life*.75//1,10,.042,.040,.002)
    floating=shape in ("flame","star","seal")
    layer(children,"wake",prefix+"_wake.png",1.15 if floating else 1.45,life,2 if floating else 1,.008 if floating else 0,.022 if floating else .002,.014 if floating else .04)
    for key2,v in [('ToolVersion','1.30'),('Version',3),('StartFrame',0),('EndFrame',65),('IsLoop','False')]:text(doc,key2,v)
    proj=R/(prefix+'.efkproj');ET.ElementTree(doc).write(proj,encoding='utf-8',xml_declaration=True)
    subprocess.run([str(exe),'-cui','-in',str(proj),'-o',str(proj.with_suffix('.efkefc')),'-e',str(staging/(prefix+'.efk')),'-m','1'],cwd=exe.parent,check=True,timeout=40)
    assert proj.with_suffix('.efkefc').stat().st_size>500
    assert (staging/(prefix+'.efk')).stat().st_size>500
