from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont
repo,stage,out=map(Path,sys.argv[1:])
ref=Image.open(repo/"asset_records/models/3D-WPN-006_v01/REFERENCE_DRAFT_v02.png").convert("RGB")
char=Image.open(repo/"asset_records/models/3D-SOL-001_v01/REFERENCE_MAIN_DRAFT_v02.png").convert("RGB")
frames={p.stem:Image.open(p).convert("RGB") for p in stage.glob("*.png")}
f=lambda n:ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",n)
ink="#2a211a"
paper="#f5eee4"
plate=Image.new("RGB",(1360,973),paper)
d=ImageDraw.Draw(plate)
d.text((24,18),"箭囊 v06 · 连续斜口、削角与空囊",font=f(36),fill=ink)
d.text((25,66),"候选图与 Dora 实拍并列。按原轴量口沿和内腔。",font=f(20),fill="#5b493c")
tiles=(
 ("候选 · 斜俯",ref,(1427,27,1708,426)),
 ("v05 · 空囊",frames["OPEN_OLD"],(407,103,815,598)),
 ("v06 · 空囊",frames["OPEN_NEW"],(407,103,815,598)),
 ("v06 · 高俯空囊",frames["TOP_EMPTY_NEW"],(420,102,817,600)),
 ("候选 · 背负",char,(1071,102,1316,430)),
 ("v05 · 背负",frames["ACTOR_REAR_OLD"],(492,135,788,661)),
 ("v06 · 背负",frames["ACTOR_REAR_NEW"],(492,135,788,661)),
 ("v06 · 五箭满囊",frames["FULL_NEW"],(407,103,815,598)),
)
for i,(label,image,box) in enumerate(tiles):
 x=18+(i%4)*335
 y=110+(i//4)*410
 d.text((x+4,y),label,font=f(22),fill=ink)
 tile=image.crop(box)
 z=min(311/tile.width,372/tile.height)
 tile=tile.resize((round(tile.width*z),round(tile.height*z)),Image.Resampling.LANCZOS)
 plate.paste(tile,(x+(316-tile.width)//2,y+32))
plate.save(out/"QUIVER_PROFILE_COMPARE.png")
