import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


raw, output = map(Path, sys.argv[1:])
frames = [
    ("EARLY", "0.144 s"),
    ("SUPPORT_LOW", "0.317 s"),
    ("SECOND_SUPPORT", "0.750 s"),
]
font = ImageFont.load_default()
sheet = Image.new("RGB", (816, 627), "#eae5db")
draw = ImageDraw.Draw(sheet)
for col, (name, heading) in enumerate(frames):
    x = col * 272 + 8
    draw.text((x + 4, 8), heading, font=font, fill="#2b2824")
    for row, variant in enumerate(("V13", "V14")):
        top = row * 300 + 22
        path = raw / f"{name}_{variant}.png"
        image = Image.open(path).convert("RGB")
        assert image.size == (640, 512)
        overview = image.crop((218, 42, 422, 433))
        overview.thumbnail((140, 256), Image.Resampling.LANCZOS)
        detail = image.crop((248, 319, 388, 425)).resize((126, 95), Image.Resampling.LANCZOS)
        sheet.paste(overview, (x + (121 - overview.width) // 2, top + 23))
        sheet.paste(detail, (x + 122, top + 150))
        draw.text((x + 4, top + 4), f"{variant}  Walk", font=font, fill="#2b2824")
        draw.text((x + 122, top + 129), "Foot detail", font=font, fill="#2b2824")
sheet.save(output, quality=94, optimize=True)
