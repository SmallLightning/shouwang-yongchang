"""Place unchanged design and Dora captures on a common displayed height for review."""
from hashlib import sha256
from pathlib import Path
import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

VIEWS = [
    ("FRONT", "正面", 277),
    ("SIDE_L", "左侧", 588),
    ("SIDE_R", "右侧", 883),
    ("BACK", "背面*", 1190),
    ("OBLIQUE", "斜侧", 1508),
]
BACKGROUND = "#f4f2ec"
TEXT = "#282822"
FONT = "C:/Windows/Fonts/msyh.ttc"
DISPLAY_HEIGHT = 360


def centered(image, panel_width):
    return (panel_width - image.width) // 2


def actor_crop(current, empty):
    capture = np.asarray(current, dtype=np.int16)
    backdrop = np.asarray(empty, dtype=np.int16)
    ys, xs = np.where(np.max(np.abs(capture - backdrop), axis=2) > 12)
    return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)


def at_height(image, height):
    return image.resize((round(height * image.width / image.height), height), Image.Resampling.LANCZOS)


def main(asset, frames, out):
    reference = asset / "REFERENCE_MAIN_DRAFT_v01.png"
    model = asset / "step-foot-transfer-v45-review/character.glb"
    overview = Image.open(reference).convert("RGB")
    assert overview.size == (1774, 887)
    manifest = {
        "design_reference": reference.name, "design_sha256": sha256(reference.read_bytes()).hexdigest(),
        "glb_sha256": sha256(model.read_bytes()).hexdigest(), "views": {},
    }
    canvas = Image.new("RGB", (1470, 977), BACKGROUND)
    draw = ImageDraw.Draw(canvas)
    label = ImageFont.truetype(FONT, 18)
    title = ImageFont.truetype(FONT, 28)
    draw.text((40, 28), "敌方将领 · 设计候选与 Dora v45 实拍", fill=TEXT, font=title)
    draw.text((40, 72), "上排为待审设计稿，下排为同一 Idle 姿态。全身显示高度对齐，原图在证据目录。", fill=TEXT, font=label)
    for index, (key, name, center) in enumerate(VIEWS):
        actual = Image.open(frames / f"{key}_V45.png").convert("RGB")
        empty = Image.open(frames / f"{key}_EMPTY.png").convert("RGB")
        left, top, right, bottom = actor_crop(actual, empty)
        height = bottom - top
        pad_half = round(135 * height / 460)
        middle = (left + right) // 2
        model_bounds = (middle - pad_half, top, middle + pad_half, bottom)
        design_bounds = (center - 135, 18, center + 135, 478)
        manifest["views"][key] = {
            "design_crop": design_bounds, "model_crop": model_bounds,
            "model_mask_bounds": [left, top, right, bottom],
            "image_sha256": sha256((frames / f"{key}_V45.png").read_bytes()).hexdigest(),
        }
        column = 40 + index * 282
        draw.text((column + 124, 114), name, fill=TEXT, font=label, anchor="mt")
        for y, panel in ((148, at_height(overview.crop(design_bounds), DISPLAY_HEIGHT)),
                         (548, at_height(actual.crop(model_bounds), DISPLAY_HEIGHT))):
            canvas.paste(panel, (column + centered(panel, 248), y))
    draw.text((40, 932), "* 主板背面腰封方向有冲突，按腰封 v02 修正版核对。设计候选与 Dora 试景照明不同。", fill=TEXT, font=label)
    canvas.save(out / "DESIGN_DRAFT_VS_DORA_V45.jpg", quality=94, subsampling=0)
    (out / "COMPARISON_INPUTS.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
