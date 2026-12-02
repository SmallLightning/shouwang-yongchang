"""Export the R5 evidence with a common crop for each real combat frame."""
import csv
import math
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from package_review import latest, R, write, screens, performance
from inventory import sha

def pack():
    screens()
    performance()
    d=latest('reviewFHD')
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',25)
    small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',17)
    out=Image.new('RGB',(1722,670),'#F3EFE4')
    draw=ImageDraw.Draw(out)
    for i,(key,name,detail) in enumerate([('slash','挥击','Attack01 · 挥动事件帧'),('spark','格挡','正面格挡成功 · 五颗火星'),('jade','残时玉','当波回溯 · 玉青光环')]):
        with Image.open(d/f'vfx-{key}.tga') as pic:
            assert pic.size==(1920,1080)
            pic.save(R/'review'/f'vfx-{key}.png')
            # Same region, ratio and scale throughout the triptych.
            crop=pic.convert('RGB').crop((595,230,1325,960)).resize((550,550),Image.Resampling.LANCZOS)
            x=18+i*570;out.paste(crop,(x,18))
            draw.text((x,578),name,font=font,fill='#2E2924')
            draw.text((x,623),detail,font=small,fill='#8A5A3B')
    out.save(R/'review/vfx-combat-plate.jpg',quality=94,subsampling=0)
    for p in d.glob('boat-shot-*.tga'):
        with Image.open(p) as im: im.save(R/'review'/(p.stem+'.png'))
    boxes=[list(map(int,v)) for v in re.findall(r'\{(\d+),(\d+),(\d+),(\d+)\}',(R/'LiveLayout.lua').read_text())]
    assert len(boxes)==6
    for i,(x,y,w,h) in enumerate(boxes):
        assert 0<=x<=1920-w and 0<=y<=1080-h
        for a,b,c,e in boxes[:i]:assert x+w<=a or a+c<=x or y+h<=b or b+e<=y
    area=sum(w*h for _,_,w,h in boxes)
    assert 1-area/(1920*1080)>=.82
    write('hud_coverage.csv',['width','height','panel_envelopes_px','clear_fraction'],[[1920,1080,area,1-area/(1920*1080)]])
    project=R.parents[3]
    paths=[project/'assets/ui/portraits'/('portrait_'+name+'.png') for name in ('wang_pei','wang_shugao')]
    paths.extend(R.parent/'r4/ui_assets'/name for name in ('portrait_npc.png','portrait_gu.png'))
    info=[]
    for p in paths:
        with Image.open(p) as im:
            assert im.mode=='RGBA'
            info.append([str(p.relative_to(project)),im.width,im.height,*im.getchannel('A').getextrema(),sha(p)])
    write('portrait_sources.csv',['project_path','width','height','min_alpha','max_alpha','sha256'],info)

if __name__=='__main__':pack()
