"""Assemble the existing ENM-003 design and model captures for visual review."""
import hashlib
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

FONT = "C:/Windows/Fonts/msyh.ttc"
SOURCES = {
    "concept": "REFERENCE_MAIN_DRAFT_v01.png",
    "cloth": "REFERENCE_DETAIL_CLOTH_DRAFT_v02.png",
    "fit": "previews/BLOCKBENCH_SHOULDER_FIT.png",
    "sides": "previews/BLOCKBENCH_SIDES.png",
    "runtime": "previews/DORA_FIT.png",
}
FRONT = {
    "concept": ((134, 25, 427, 475), (140, 137, 423, 255), (150, 338, 411, 411), 464),
    "fit": ((89, 21, 242, 370), (89, 123, 242, 180), (110, 243, 220, 298), 365),
}
PAPER = "#f7f4ee"
INK = "#282421"


def font(size):
    return ImageFont.truetype(FONT, size)


def box_width(image, box, threshold=165):
    crop = image.crop(box).convert("L")
    best = 0
    for y in range(crop.height):
        xs = [x for x in range(crop.width) if crop.getpixel((x, y)) < threshold]
        if xs:
            best = max(best, xs[-1] - xs[0] + 1)
    return best


def shoe_gap(image, bounds, row, threshold=165):
    left, _, right, _ = bounds
    middle = (left + right) // 2
    sample = image.convert("L")
    xs = [x for x in range(left, right) if sample.getpixel((x, row)) < threshold]
    return min(x for x in xs if x >= middle) - max(x for x in xs if x < middle) - 1


def make_board(title, subtitle, rows, images, output, tile_width, photo_height):
    board_width = 48 + tile_width * len(rows[0]) + 14 * (len(rows[0]) - 1)
    row_height = photo_height + 64
    canvas = Image.new("RGB", (board_width, 116 + row_height * len(rows)), PAPER)
    draw = ImageDraw.Draw(canvas)
    draw.text((24, 20), title, fill=INK, font=font(32))
    draw.text((25, 67), subtitle, fill="#635950", font=font(19))
    for iy, row in enumerate(rows):
        y = 104 + iy * row_height
        for ix, (label, source, bounds) in enumerate(row):
            x = 24 + ix * (tile_width + 14)
            draw.text((x + 6, y), label, fill=INK, font=font(20))
            crop = images[source].crop(bounds)
            method = Image.Resampling.LANCZOS if source in {"concept", "cloth"} else Image.Resampling.NEAREST
            crop = ImageOps.contain(crop, (tile_width, photo_height), method)
            canvas.paste(crop, (x + (tile_width - crop.width) // 2, y + 32))
    canvas.save(output)


def main(asset, out):
    out.mkdir(parents=True, exist_ok=True)
    images = {key: Image.open(asset / source).convert("RGB") for key, source in SOURCES.items()}
    metrics = {}
    for key, (body, upper, thigh, row) in FRONT.items():
        height = body[3] - body[1]
        measured = {}
        for threshold in (155, 165, 175):
            shoulder = box_width(images[key], upper, threshold)
            legs = box_width(images[key], thigh, threshold)
            gap = shoe_gap(images[key], body, row, threshold)
            measured[str(threshold)] = {"upper_px": shoulder, "thigh_span_px": legs, "shoe_gap_px": gap,
                                       "upper_to_height": round(shoulder / height, 4),
                                       "thigh_span_to_height": round(legs / height, 4),
                                       "shoe_gap_to_height": round(gap / height, 4)}
        metrics[key] = {"body_bounds": body, "upper_band": upper, "thigh_band": thigh, "shoe_row": row,
                        "body_height_px": height, "thresholds": measured}
    evidence = {"methods": {"coordinate_order":"left, top, right, bottom; right and bottom exclusive",
                            "height":"manually marked hair top to sole on unscaled front source",
                            "widths":"maximum occupied luminance span in anatomically chosen row bands",
                            "shoe_gap":"empty horizontal pixels between left and right soles on marked row",
                            "limitations":"Image measurements for appearance triage only. Camera, stance and threshold can affect results."},
                "sources": {key: {"file": value,
                                  "sha256": hashlib.sha256((asset / value).read_bytes()).hexdigest()}
                            for key, value in SOURCES.items()}, "views": metrics}
    (out / "MEASUREMENTS.json").write_text(json.dumps(evidence, indent=2)+"\n", encoding="utf-8")
    make_board("3D-ENM-003  精英敌人全身对照",
               "候选设定 v01 与现有 Blockbench 试装 · 全身裁切等高，保留原视图内的身形和站姿",
               [[("正面 · 候选图", "concept", (125, 23, 440, 475)),
                 ("正面 · Blockbench", "fit", (47, 20, 284, 370)),
                 ("右侧 · 候选图", "concept", (784, 23, 1018, 475)),
                 ("右侧 · Blockbench", "sides", (43, 19, 256, 360)),
                 ("背面 · 候选图", "concept", (1030, 23, 1366, 475)),
                 ("背面 · Blockbench", "fit", (47, 410, 284, 760))]],
               images, out / "APPEARANCE_COMPARISON.png", 246, 318)
    make_board("3D-ENM-003  肩布和腰绳对照",
               "v02 局部候选 · 用原视图检查布层边线和腰绳，裁切只用于并排查看",
               [[("正面 · 候选图 v02", "cloth", (182, 180, 603, 515)),
                 ("正面 · Blockbench", "fit", (84, 120, 244, 258)),
                 ("背面 · 候选图 v02", "cloth", (930, 185, 1344, 520)),
                 ("背面 · Blockbench", "fit", (84, 509, 244, 650))],
                [("肩顶 · 候选图斜俯", "cloth", (138, 574, 659, 988)),
                 ("肩顶 · Blockbench 正俯", "fit", (340, 497, 653, 675)),
                 ("右肩 · Blockbench 斜视", "fit", (429, 139, 554, 272)),
                 ("右肩 · Dora 斜视", "runtime", (335, 276, 566, 470))]],
               images, out / "CLOTH_COMPARISON.png", 273, 246)
    print(json.dumps(metrics, ensure_ascii=False, separators=(",",":")))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
