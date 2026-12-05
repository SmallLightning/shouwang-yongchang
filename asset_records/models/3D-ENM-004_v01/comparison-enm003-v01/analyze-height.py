import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from analyze import extract

LABELS = {
    "ENM003": "ENM-003 Elite",
    "ENM004": "ENM-004 v24",
    "ENM004_Y112": "ENM-004 height trial",
}
VIEWS = ("CLOSE", "LOW3", "HIGH8", "FAR15", "MAX45")
PANEL = {"CLOSE": (306, 0.42), "LOW3": (225, 1.0), "HIGH8": (160, 1.8),
         "FAR15": (135, 3), "MAX45": (112, 5)}


def run(frames, output):
    font = Path("C:/Windows/Fonts/segoeui.ttf")
    title, regular = [ImageFont.truetype(str(font), x) for x in (32, 16)]
    canvas_height = 97 + sum(PANEL[view][0] + 33 for view in VIEWS) + 8
    sheet = Image.new("RGB", (1120, canvas_height), (246, 243, 237))
    draw = ImageDraw.Draw(sheet)
    ink = (49, 44, 39)
    draw.text((35, 23), "Height trial / same GLB, vertical display factor only", font=title, fill=ink)
    draw.text((35, 67), "Dora 1.10.2.17  /  Matched positions, lighting, camera and idle phase within each row",
              font=regular, fill=ink)
    y = 97
    results = {}
    for view in VIEWS:
        background_file = frames / f"HEIGHT_TRIAL_{view}_EMPTY.png"
        background = np.asarray(Image.open(background_file).convert("RGB"), dtype=np.int16)
        captures = [extract(frames, f"HEIGHT_TRIAL_{view}_{role}", background) for role in LABELS]
        metrics = [capture[2] for capture in captures]
        left, top, right, bottom = [
            func([item["bbox_xyxy_exclusive"][i] for item in metrics])
            for i, func in enumerate([min, min, max, max])
        ]
        pad = {"CLOSE": 10, "LOW3": 5, "HIGH8": 4, "FAR15": 3, "MAX45": 2}[view]
        height, zoom = PANEL[view]
        draw.text((35, y), view, font=regular, fill=ink)
        for i, (role, label) in enumerate(LABELS.items()):
            image, _, data = captures[i]
            x = 35 + i * 355
            draw.text((x + 75, y), f"{label}  /  {data['height_px']} px", font=regular, fill=ink)
            bg = image.getpixel((540, max(0, top - pad - 1)))
            draw.rectangle((x, y + 23, x + 338, y + 23 + height), fill=bg)
            crop = image.crop((left - pad, top - pad, right + pad, bottom + pad))
            resized = crop.resize((round(crop.width * zoom), round(crop.height * zoom)),
                                  Image.Resampling.NEAREST if zoom >= 1 else Image.Resampling.LANCZOS)
            sheet.paste(resized, (x + 169 - resized.width // 2, y + 23 + (height - resized.height) // 2))
            draw.text((x + 169 + resized.width // 2 + 12, y + 33), f"{zoom:g}x", font=regular, fill=ink)
        y += 33 + height
        results[view] = dict(zip(LABELS, metrics))
        print(view, [(key, data["width_px"], data["height_px"]) for key, data in results[view].items()])
    sheet.save(output / "HEIGHT_TRIAL.png", optimize=True)
    (output / "HEIGHT_TRIAL.json").write_text(
        json.dumps({"vertical_display_factor": 1.12, "pairs": results}, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("frames", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.frames, args.output)
