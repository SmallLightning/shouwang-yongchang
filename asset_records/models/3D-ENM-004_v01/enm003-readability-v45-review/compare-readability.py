"""Measure and show the actors at the native 1080x720 capture scale."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

VIEWS = (("LOW3", "3 H", 248, (3, 4)), ("HIGH8", "8 H", 103, (3, 4)),
         ("FAR15", "15 H", 70, (4, 3)), ("MAX45", "45 H", 55, (4, 3)))
FONT = "C:/Windows/Fonts/msyh.ttc"


def limits(mask):
    y, x = np.where(mask)
    return [int(x.min()), int(y.min()), int(x.max())+1, int(y.max())+1]


def main(folder):
    frames = folder / "frames"
    canvas = Image.new("RGB", (813, 595), "#f4f2ec")
    draw = ImageDraw.Draw(canvas)
    label = ImageFont.truetype(FONT, 17)
    title = ImageFont.truetype(FONT, 23)
    draw.text((24, 12), "精英敌人和敌方将领 · Dora 原尺寸", fill="#24251f", font=title)
    draw.text((230, 48), "试景站位", fill="#24251f", font=label)
    draw.text((587, 48), "交换站位", fill="#24251f", font=label)
    result = {}
    y = 77
    for view, caption, height, order in VIEWS:
        empty = np.asarray(Image.open(frames / (view + "_EMPTY.png")).convert("RGB"), dtype=np.int16)
        shots = []
        actor_bounds = []
        for image_key in (view, view + "_SWAP"):
            frame = frames / (image_key + ".png")
            shot = Image.open(frame).convert("RGB")
            assert shot.size == (1080, 720)
            mask = np.max(np.abs(np.asarray(shot, dtype=np.int16) - empty), axis=2) >= 16
            left, right = mask.copy(), mask.copy()
            left[:, 540:] = False
            right[:, :540] = False
            boxes = [limits(left), limits(right)]
            assert boxes[0][2] < 540 < boxes[1][0]
            actors = order if image_key == view else order[::-1]
            result[image_key] = {
                "sha256": sha256(frame.read_bytes()).hexdigest(),
                "actors": [{"id": f"3D-ENM-00{actor}", "mask_bbox": box,
                            "px_width": box[2]-box[0], "px_height": box[3]-box[1]}
                           for actor, box in zip(actors, boxes)],
            }
            shots.append(shot)
            actor_bounds.extend(boxes)
        draw.text((27, y + height//2), caption, anchor="lm", fill="#24251f", font=label)
        bottom = max(box[3] for box in actor_bounds)
        top = min(box[1] for box in actor_bounds)
        west = min(box[0] for box in actor_bounds)
        east = max(box[2] for box in actor_bounds)
        print(view, (west, east, top, bottom), "comparison crop")
        assert bottom-top <= height and east-west < 330, (view, west, east, top, bottom)
        cy = (bottom+top)//2
        crop = (375, cy-height//2, 705, cy+(height+1)//2)
        for x, shot in zip((94, 447), shots):
            canvas.paste(shot.crop(crop), (x, y))
        y += height + 9
    canvas.save(folder / "DORA_NATIVE_SCALE.png")
    (folder / "READABILITY.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    for frame, result_frame in result.items():
        print(frame, [(row["id"], row["px_width"], row["px_height"]) for row in result_frame["actors"]])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
