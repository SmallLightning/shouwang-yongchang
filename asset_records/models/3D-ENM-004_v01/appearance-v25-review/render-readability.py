import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import os, sys
sys.path.insert(0, os.environ.get("YC_ANALYSIS_DIR", str(Path(__file__).resolve().parents[1] / "comparison-enm003-v01")))
from analyze import extract

LABELS = {
    "ENM003": "ENM-003 Elite",
    "ENM004": "ENM-004 v24",
    "ENM004_V25": "ENM-004 v25",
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
    draw.text((35, 23), "Same-camera silhouette / v25 editable proportions", font=title, fill=ink)
    draw.text((35, 67), "Dora 1.10.2.17  /  Matched positions, lighting, camera and idle phase within each row",
              font=regular, fill=ink)
    y = 97
    results = {}
    for view in VIEWS:
        background_file = frames / f"PROPORTION_{view}_EMPTY.png"
        background = np.asarray(Image.open(background_file).convert("RGB"), dtype=np.int16)
        captures = [extract(frames, f"PROPORTION_{view}_{role}", background) for role in LABELS]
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
    sheet.save(output / "READABILITY_V25.png", optimize=True)
    (output / "READABILITY_V25.json").write_text(
        json.dumps({"shared_xyz_scale": 16 / 33.585, "pairs": results}, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("frames", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.frames, args.output)
