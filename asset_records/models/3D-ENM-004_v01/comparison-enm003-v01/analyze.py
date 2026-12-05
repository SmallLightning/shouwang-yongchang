import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SHOTS = {
    "CLOSE": "Close  /  15 deg",
    "LOW3": "3H  /  42 deg",
    "HIGH8": "8H  /  56 deg",
    "FAR15": "15H  /  56 deg",
    "MAX45": "45H  /  72 deg",
}
PAIRS = {
    "BODY_IDLE": ("ENM003", "ENM004"),
    "STATIC_FIT": ("ENM003_CLOTH", "ENM004"),
}
BLIND = {"CLOSE": False, "LOW3": True, "HIGH8": True, "FAR15": False, "MAX45": True}


def pixel_bbox(mask):
    ys, xs = np.where(mask)
    if not len(xs):
        raise ValueError("Missing rendered foreground")
    return [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]


def extract(frames, name, bg):
    path = frames / f"{name}.png"
    image = Image.open(path).convert("RGB")
    pixels = np.asarray(image, dtype=np.int16)
    if pixels.shape != bg.shape:
        raise ValueError(f"Capture resolution mismatch: {path}")
    delta = np.abs(pixels - bg).max(axis=2)
    threshold_counts = {}
    for threshold in (4, 8, 16):
        threshold_masks = delta >= threshold
        threshold_counts[str(threshold)] = {
            "bbox_xyxy_exclusive": pixel_bbox(threshold_masks),
            "area_px2": int(threshold_masks.sum()),
        }
    mask = delta >= 8
    left, top, right, bottom = pixel_bbox(mask)
    width, height = right - left, bottom - top
    if left <= 0 or top <= 0 or right >= image.width or bottom >= image.height:
        raise ValueError(f"Clipped actor: {path}")
    if abs((left + right) / 2 - image.width / 2) > 45:
        raise ValueError(f"Actor is unexpectedly off center: {path}")
    data = {
        "path": path.name,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "bbox_xyxy_exclusive": [left, top, right, bottom],
        "width_px": width,
        "height_px": height,
        "aspect_w_over_h": round(width / height, 4),
        "area_px2": int(mask.sum()),
        "median_rgb": [int(value) for value in np.median(pixels[mask], axis=0)],
        "threshold_sensitivity": threshold_counts,
    }
    return image, mask, data


def draw_plate(views, file, title, labelled=True):
    font_file = Path("C:/Windows/Fonts/segoeui.ttf")
    fonts = [ImageFont.truetype(str(font_file), size) for size in (32, 18, 17)]
    title_font, regular, small = fonts
    width, margin = 1120, 34
    height = 100 + sum(row[3] + 49 for row in views) + 15
    sheet = Image.new("RGB", (width, height), (246, 243, 237))
    draw = ImageDraw.Draw(sheet)
    draw.text((margin, 27), title, font=title_font, fill=(37, 32, 29))
    draw.text(
        (margin, 68),
        "Dora 1.10.2.17  /  1080 x 720 source frames  /  Common projection and crop within each pair",
        font=small,
        fill=(90, 80, 75),
    )
    y = 106
    col_width = (width - 3 * margin) // 2
    for shot, left, right, row_height, zoom in views:
        pair = [left, right]
        if not labelled and BLIND[shot]:
            pair.reverse()
        l, t, r, b = [
            func([items[2]["bbox_xyxy_exclusive"][i] for items in pair])
            for i, func in enumerate([min, min, max, max])
        ]
        padding = 7 if not labelled else {"CLOSE": 7, "LOW3": 5, "HIGH8": 4, "FAR15": 3, "MAX45": 2}[shot]
        crop = (min(l - 8, 540 - 20), t - padding, max(r + 8, 540 + 20), b + padding)
        draw.text((margin, y), SHOTS[shot], font=regular, fill=(49, 44, 39))
        for i, (raw, label, metrics) in enumerate(pair):
            x = margin + i * (col_width + margin)
            heading = f"{label}  /  {metrics['height_px']} px tall" if labelled else f"{'AB'[i]}"
            draw.text((x + (175 if labelled else 118), y), heading, font=regular, fill=(49, 44, 39))
            crop_image = raw.crop(crop)
            background = raw.getpixel((540, max(0, t - 8)))
            draw.rectangle((x, y + 27, x + col_width - 1, y + 27 + row_height), fill=background)
            panels = [(min(1.0, (row_height - 14) / crop_image.height), x + 150), (zoom, x + 365)]
            if labelled and shot == "CLOSE":
                panels = [(min(1.0, (row_height - 35) / crop_image.height), x + col_width // 2)]
            elif labelled and shot == "LOW3":
                panels = [(1.0, x + col_width // 2)]
            for shown, center_x in panels:
                result = crop_image.resize(
                    (round(crop_image.width * shown), round(crop_image.height * shown)),
                    Image.Resampling.NEAREST if shown >= 1 else Image.Resampling.LANCZOS,
                )
                sheet.paste(result, (center_x - result.width // 2, y + 27 + (row_height - result.height) // 2))
                magnification = f"{shown:.0%}" if shown < 1 else f"{shown:g}x"
                if labelled:
                    draw.text((center_x + result.width // 2 + 9, y + 38), magnification,
                              font=small, fill=(108, 88, 70))
                else:
                    draw.text((center_x - 14, y + 29), magnification, font=small, fill=(108, 88, 70))
        y += row_height + 49
    sheet.save(file, format="PNG", optimize=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("frames", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    results, body_rows, static_rows = {}, [], []
    row_sizes = {
        "CLOSE": (310, 0.47),
        "LOW3": (216, 1.0),
        "HIGH8": (168, 2.0),
        "FAR15": (155, 3.0),
        "MAX45": (142, 5.0),
    }
    for shot in SHOTS:
        background_path = args.frames / f"BODY_IDLE_{shot}_EMPTY.png"
        background = np.asarray(Image.open(background_path).convert("RGB"), dtype=np.int16)
        for mode, roles in PAIRS.items():
            if not (args.frames / f"{mode}_{shot}_{roles[0]}.png").is_file():
                continue
            images, masks, records = zip(*[
                extract(args.frames, f"{mode}_{shot}_{role}", background) for role in roles
            ])
            actual = len(records)
            assert actual == 2
            key = f"{mode}_{shot}"
            results[key] = {
                "background_file": background_path.name,
                "roles": dict(zip(roles, records)),
                "raw_screen_silhouette_iou": round(
                    np.logical_and(*masks).sum() / np.logical_or(*masks).sum(), 4
                ),
            }
            row_height, zoom = row_sizes[shot]
            row = (shot, *zip(images, roles, records), row_height, zoom)
            (body_rows if mode == "BODY_IDLE" else static_rows).append(row)
    assert len(body_rows) == 5 and len(static_rows) == 4
    draw_plate(body_rows, args.output / "BODY_IDLE.png", "ENM-003 Elite / ENM-004 Commander")
    draw_plate(static_rows, args.output / "STATIC_FIT.png", "ENM-003 Static shoulder fit / ENM-004 Commander")
    blind_rows = [
        (shot, left, right, {"LOW3": 205, "HIGH8": 153}.get(shot, height), zoom)
        for shot, left, right, height, zoom in body_rows
    ]
    draw_plate(blind_rows, args.output / "BLIND_REVIEW.png", "Pair identification exercise", labelled=False)
    (args.output / "READABILITY.json").write_text(
        json.dumps({"frame_resolution": [1080, 720], "rgb_delta_threshold": 8, "pairs": results}, indent=2) + "\n",
        encoding="utf-8",
    )
    for key, pair in results.items():
        print(key, [(role, x["width_px"], x["height_px"], x["area_px2"], x["median_rgb"])
                    for role, x in pair["roles"].items()], pair["raw_screen_silhouette_iou"])


if __name__ == "__main__":
    main()
