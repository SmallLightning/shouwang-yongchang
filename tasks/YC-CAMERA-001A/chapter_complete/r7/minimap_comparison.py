"""Publish two enlargements from one uninterrupted walk/run in the native R7 movie."""
import io
import json
import zipfile
from PIL import Image, ImageDraw, ImageFont
from package_review import R, rows

meta = json.loads((R / 'review/r7-final-showcase.json').read_text(encoding='utf8'))
run = R / 'evidence' / meta['run']
frames = rows(run / 'frames.csv')
start = float(frames[0]['wall_s'])
font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 23)
plate = Image.new('RGB', (872, 365), '#F1EEE4')
draw = ImageDraw.Draw(plate)
draw.text((18, 8), '同一次行走与奔跑中的小地图', font=font, fill='#2E2924')
for index, elapsed in enumerate([3.10, 4.75]):
    frame = min(frames, key=lambda f: abs(float(f['wall_s']) - start - elapsed))
    name = f"f{int(frame['frame']):05d}.tga"
    if (run / name).exists():
        data = (run / name).read_bytes()
    else:
        with zipfile.ZipFile(run / 'native-frames.zip') as archive:
            data = archive.read(name)
    with Image.open(io.BytesIO(data)) as source:
        assert source.size == (1280, 720)
        crop = source.crop((1051, 544, 1261, 693)).resize((420, 298), Image.Resampling.NEAREST)
    x = 10 + index * 432
    plate.paste(crop, (x, 42))
    draw.text((x+4, 338), f"{float(frame['wall_s'])-start:.2f} s  ·  Dora #{frame['frame']}", font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 16), fill='#2E2924')
plate.save(R / 'review/minimap-motion-crops.png')
