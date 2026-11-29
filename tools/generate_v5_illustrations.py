#!/usr/bin/env python3
"""
Deterministic Ming-dynasty Wenzhou voxel-art illustration & battle-report badge generator
for 《守望·永昌》 V5 (Codex illustrations + Settlement medals).
Outputs crisp 320x180 (16:9) codex cards and 96x96 RGBA battle medals scaled from
pixel-art grids with NEAREST resampling, strictly matching the Ming warm-ink palette.
"""
import hashlib
import os
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(r"C:\Users\章智皓\AppData\Roaming\IppClub\DoraSSR\守望·永昌")
OUT_DIR = ROOT / "assets" / "ui" / "illustrations"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Ming Wenzhou palette
P = {
    "paper": (239, 232, 214, 255),
    "paper_dark": (218, 206, 180, 255),
    "ink": (44, 38, 32, 255),
    "ink_soft": (74, 65, 54, 255),
    "vermilion": (184, 62, 48, 255),
    "vermilion_hi": (218, 92, 68, 255),
    "gold": (216, 174, 86, 255),
    "gold_hi": (244, 214, 128, 255),
    "jade": (86, 178, 152, 255),
    "jade_hi": (148, 232, 206, 255),
    "water": (78, 148, 158, 255),
    "water_hi": (122, 186, 192, 255),
    "water_deep": (52, 112, 124, 255),
    "roof": (56, 68, 76, 255),
    "roof_hi": (88, 102, 112, 255),
    "wall": (236, 228, 212, 255),
    "stone": (152, 146, 134, 255),
    "stone_dark": (106, 100, 92, 255),
    "stone_hi": (190, 184, 170, 255),
    "wood": (126, 86, 54, 255),
    "wood_dark": (84, 56, 36, 255),
    "hill_far": (146, 168, 156, 255),
    "hill_mid": (102, 134, 114, 255),
    "hill_near": (72, 104, 82, 255),
    "grass": (132, 158, 102, 255),
    "sky_top": (224, 216, 194, 255),
    "sky_bot": (242, 236, 218, 255),
    "fire": (236, 128, 46, 255),
    "fire_hi": (252, 216, 92, 255),
    "smoke": (96, 92, 88, 220),
    "clear": (0, 0, 0, 0),
}


def make_card_canvas(w=80, h=45):
    img = Image.new("RGBA", (w, h), P["sky_top"])
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(P["sky_top"][i] * (1 - t) + P["sky_bot"][i] * t) for i in range(3)) + (255,)
        d.line([(0, y), (w - 1, y)], fill=c)
    return img, d


def draw_hills(d, w, h, base_y=24):
    # Far hills
    for x in range(w):
        y1 = base_y - 6 - int(3 * ((x * 7 % 29) / 29.0)) - (2 if 10 < x < 35 else 0) - (3 if 50 < x < 72 else 0)
        d.line([(x, y1), (x, h)], fill=P["hill_far"])
    # Mid hills
    for x in range(w):
        y2 = base_y - 2 - (3 if 0 <= x < 24 else 0) - (2 if 42 < x < 68 else 0)
        d.line([(x, y2), (x, h)], fill=P["hill_mid"])


def add_frame(img, border_color=P["wood_dark"], accent=P["gold"]):
    w, h = img.size
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, h - 1], outline=border_color)
    d.rectangle([1, 1, w - 2, h - 2], outline=accent)
    # Stepped corner notches
    for cx, cy in [(0, 0), (w - 2, 0), (0, h - 2), (w - 2, h - 2)]:
        d.rectangle([cx, cy, cx + 1, cy + 1], fill=P["ink"])
    return img


def save_scaled(img, path, scale=4):
    w, h = img.size
    out = img.resize((w * scale, h * scale), Image.Resampling.NEAREST)
    out.save(path)


# --- 6 Codex Illustrations (80x45 -> 320x180) ---

def gen_codex_watergate():
    img, d = make_card_canvas()
    draw_hills(d, 80, 45, 22)
    # River
    d.rectangle([0, 26, 80, 44], fill=P["water"])
    for rx in range(4, 76, 9):
        d.line([(rx, 31), (rx + 4, 31)], fill=P["water_hi"])
        d.line([(rx + 2, 37), (rx + 6, 37)], fill=P["water_hi"])
    # Left & right fortress walls sealed to watergate
    d.rectangle([0, 16, 26, 30], fill=P["stone"])
    d.rectangle([54, 16, 80, 30], fill=P["stone"])
    for x in range(2, 26, 4):
        d.rectangle([x, 14, x + 2, 16], fill=P["stone_hi"])
    for x in range(56, 78, 4):
        d.rectangle([x, 14, x + 2, 16], fill=P["stone_hi"])
    # Watergate arch bridge
    d.rectangle([24, 14, 56, 22], fill=P["stone_hi"])
    d.rectangle([24, 12, 56, 14], fill=P["roof"])
    d.rectangle([26, 22, 31, 32], fill=P["stone_dark"])
    d.rectangle([49, 22, 54, 32], fill=P["stone_dark"])
    # Arch cutout with water
    d.pieslice([31, 19, 49, 35], 180, 360, fill=P["water_deep"])
    d.rectangle([31, 27, 49, 34], fill=P["water"])
    # Wooden gate bars
    for gx in range(34, 48, 3):
        d.line([(gx, 21), (gx, 28)], fill=P["wood_dark"])
    # Small patrol boat
    d.rectangle([34, 34, 46, 36], fill=P["wood"])
    d.rectangle([38, 31, 41, 34], fill=P["vermilion"])
    d.rectangle([38, 29, 40, 31], fill=P["paper"])
    save_scaled(add_frame(img), OUT_DIR / "codex_watergate.png", 4)


def gen_codex_watertown():
    img, d = make_card_canvas()
    draw_hills(d, 80, 45, 20)
    # Grass & canal
    d.rectangle([0, 22, 80, 44], fill=P["grass"])
    d.rectangle([0, 30, 80, 38], fill=P["water"])
    for rx in range(3, 76, 11):
        d.line([(rx, 33), (rx + 5, 33)], fill=P["water_hi"])
    # Stone bridge
    d.rectangle([32, 27, 48, 40], fill=P["stone_hi"])
    d.rectangle([33, 27, 34, 40], fill=P["stone_dark"])
    d.rectangle([46, 27, 47, 40], fill=P["stone_dark"])
    # White-wall black-tile Ming houses
    for hx, hy in [(6, 16), (18, 17), (52, 16), (64, 18)]:
        d.rectangle([hx, hy + 4, hx + 10, hy + 12], fill=P["wall"])
        d.polygon([(hx - 1, hy + 4), (hx + 5, hy), (hx + 11, hy + 4)], fill=P["roof"])
        d.rectangle([hx + 4, hy + 8, hx + 6, hy + 12], fill=P["wood"])
    # Lanterns
    for lx in [15, 29, 51]:
        d.rectangle([lx, 24, lx + 1, 26], fill=P["vermilion_hi"])
    save_scaled(add_frame(img), OUT_DIR / "codex_watertown.png", 4)


def gen_codex_jade():
    img = Image.new("RGBA", (80, 45), P["ink"])
    d = ImageDraw.Draw(img)
    # Radial jade glow
    for r, col in [(22, (36, 58, 54, 255)), (16, (48, 92, 82, 255)), (11, P["jade"]), (7, P["jade_hi"])]:
        d.ellipse([40 - r, 22 - r, 40 + r, 22 + r], fill=col)
    # Jade bi ring
    d.ellipse([28, 10, 52, 34], fill=P["jade_hi"], outline=P["gold"])
    d.ellipse([35, 17, 45, 27], fill=P["ink"], outline=P["gold"])
    # Crack + gold kintsugi line
    d.line([(40, 10), (42, 17)], fill=P["gold_hi"])
    d.line([(36, 27), (33, 33)], fill=P["gold_hi"])
    # Converging light particles
    for px, py in [(14, 12), (20, 32), (62, 14), (66, 30), (24, 8), (56, 36), (10, 22), (70, 22)]:
        d.rectangle([px, py, px + 1, py + 1], fill=P["jade_hi"])
        d.point((px + 2, py), fill=P["gold_hi"])
    # Red tassel
    d.line([(40, 34), (40, 41)], fill=P["vermilion"])
    d.line([(39, 38), (38, 42)], fill=P["vermilion_hi"])
    d.line([(41, 38), (42, 42)], fill=P["vermilion_hi"])
    save_scaled(add_frame(img, P["ink"], P["jade"]), OUT_DIR / "codex_jade.png", 4)


def gen_codex_formation():
    img, d = make_card_canvas()
    d.rectangle([0, 0, 80, 45], fill=P["paper"])
    # Tactical grid
    for x in range(8, 76, 8):
        d.line([(x, 4), (x, 41)], fill=P["paper_dark"])
    for y in range(6, 42, 8):
        d.line([(4, y), (76, y)], fill=P["paper_dark"])
    # Yuanyang-style Ming squad formation: shield front, spear mid, bow rear
    for sx, sy in [(22, 14), (22, 26)]:
        d.rectangle([sx, sy, sx + 5, sy + 6], fill=P["vermilion"], outline=P["ink"])
        d.rectangle([sx + 2, sy + 2, sx + 3, sy + 4], fill=P["gold"])
    for sx, sy in [(35, 11), (35, 20), (35, 29)]:
        d.rectangle([sx, sy, sx + 4, sy + 4], fill=P["water_deep"])
        d.line([(sx + 4, sy + 2), (sx + 10, sy + 2)], fill=P["wood_dark"])
        d.point((sx + 11, sy + 2), fill=P["stone_hi"])
    for sx, sy in [(52, 14), (52, 26)]:
        d.rectangle([sx, sy, sx + 4, sy + 5], fill=P["hill_near"])
        d.arc([sx + 4, sy - 1, sx + 8, sy + 6], 270, 90, fill=P["wood"])
    # Directional red tactical arrows
    for ay in [16, 28]:
        d.line([(62, ay), (72, ay)], fill=P["vermilion"])
        d.polygon([(72, ay - 2), (75, ay), (72, ay + 2)], fill=P["vermilion"])
    save_scaled(add_frame(img), OUT_DIR / "codex_formation.png", 4)


def gen_codex_beacon():
    img, d = make_card_canvas()
    draw_hills(d, 80, 45, 26)
    d.rectangle([0, 28, 80, 44], fill=P["hill_near"])
    # Beacon tower on ridge
    d.rectangle([32, 16, 48, 34], fill=P["stone"])
    d.rectangle([30, 14, 50, 16], fill=P["stone_hi"])
    d.rectangle([34, 18, 46, 34], outline=P["stone_dark"])
    # Wolf-smoke & flame
    d.ellipse([35, 8, 45, 15], fill=P["fire"])
    d.ellipse([37, 10, 43, 14], fill=P["fire_hi"])
    for sx, sy, sr in [(42, 6, 4), (48, 4, 5), (56, 3, 6)]:
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=P["smoke"])
    # Banner
    d.line([(26, 18), (26, 34)], fill=P["wood_dark"])
    d.rectangle([20, 19, 26, 24], fill=P["vermilion"])
    save_scaled(add_frame(img), OUT_DIR / "codex_beacon.png", 4)


def gen_codex_homestead():
    img, d = make_card_canvas()
    draw_hills(d, 80, 45, 20)
    d.rectangle([0, 22, 80, 44], fill=P["grass"])
    # Three-bay Ming villa
    d.rectangle([20, 16, 60, 28], fill=P["wall"])
    d.polygon([(17, 16), (40, 8), (63, 16)], fill=P["roof"])
    d.line([(20, 16), (60, 16)], fill=P["roof_hi"])
    d.rectangle([36, 21, 44, 28], fill=P["vermilion"])
    d.rectangle([24, 20, 30, 24], fill=P["wood"])
    d.rectangle([50, 20, 56, 24], fill=P["wood"])
    # Courtyard golden crop plots
    for cx in range(12, 68, 10):
        d.rectangle([cx, 32, cx + 7, 39], fill=P["wood"])
        for row in range(33, 39, 2):
            d.line([(cx + 1, row), (cx + 6, row)], fill=P["gold"])
    save_scaled(add_frame(img), OUT_DIR / "codex_homestead.png", 4)


# --- 4 Battle Settlement Medals (24x24 -> 96x96) ---

def make_medal(filename, bg_col, rim_col, glyph_fn):
    img = Image.new("RGBA", (24, 24), P["clear"])
    d = ImageDraw.Draw(img)
    # Octagonal Ming seal plaque
    d.polygon([(6, 1), (17, 1), (22, 6), (22, 17), (17, 22), (6, 22), (1, 17), (1, 6)], fill=bg_col, outline=P["ink"])
    d.polygon([(7, 3), (16, 3), (20, 7), (20, 16), (16, 20), (7, 20), (3, 16), (3, 7)], outline=rim_col)
    glyph_fn(d)
    save_scaled(img, OUT_DIR / filename, 4)


def gen_medals():
    # S / Jia (Gold-vermilion seal)
    def g_jia(d):
        d.rectangle([8, 6, 15, 13], outline=P["gold_hi"])
        d.line([(11, 6), (11, 18)], fill=P["gold_hi"])
        d.line([(12, 6), (12, 18)], fill=P["gold_hi"])
        d.line([(8, 9), (15, 9)], fill=P["gold_hi"])
    make_medal("medal_grade_jia.png", P["vermilion"], P["gold_hi"], g_jia)

    # A / Yi (Jade-gold seal)
    def g_yi(d):
        d.line([(7, 7), (15, 7)], fill=P["paper"])
        d.line([(15, 7), (9, 15)], fill=P["paper"])
        d.line([(9, 15), (16, 15)], fill=P["paper"])
        d.line([(16, 15), (16, 13)], fill=P["paper"])
    make_medal("medal_grade_yi.png", P["jade"], P["gold"], g_yi)

    # Victory crossed swords emblem
    def g_sword(d):
        d.line([(6, 17), (17, 6)], fill=P["gold_hi"])
        d.line([(7, 17), (17, 7)], fill=P["paper"])
        d.line([(17, 17), (6, 6)], fill=P["gold_hi"])
        d.line([(16, 17), (6, 7)], fill=P["paper"])
        d.rectangle([10, 10, 13, 13], fill=P["vermilion"])
    make_medal("medal_kill_emblem.png", P["ink_soft"], P["gold"], g_sword)

    # Shield defense emblem
    def g_shield(d):
        d.polygon([(7, 6), (16, 6), (16, 13), (11, 18), (7, 13)], fill=P["gold"], outline=P["ink"])
        d.polygon([(9, 8), (14, 8), (14, 12), (11, 15), (9, 12)], fill=P["vermilion"])
    make_medal("medal_defense_emblem.png", P["water_deep"], P["gold_hi"], g_shield)


def main():
    gen_codex_watergate()
    gen_codex_watertown()
    gen_codex_jade()
    gen_codex_formation()
    gen_codex_beacon()
    gen_codex_homestead()
    gen_medals()

    # Build preview sheet
    cards = [
        "codex_watergate.png", "codex_watertown.png", "codex_jade.png",
        "codex_formation.png", "codex_beacon.png", "codex_homestead.png",
    ]
    medals = [
        "medal_grade_jia.png", "medal_grade_yi.png",
        "medal_kill_emblem.png", "medal_defense_emblem.png",
    ]
    sheet = Image.new("RGBA", (320 * 3 + 40, 180 * 2 + 130), P["ink"])
    for i, name in enumerate(cards):
        im = Image.open(OUT_DIR / name)
        sheet.paste(im, (10 + (i % 3) * 330, 10 + (i // 3) * 190))
    for i, name in enumerate(medals):
        im = Image.open(OUT_DIR / name)
        sheet.paste(im, (20 + i * 120, 395), im)
    sheet.save(OUT_DIR / "illustrations_preview_sheet.png")

    # Write SHA256SUMS.txt
    lines = []
    for f in sorted(OUT_DIR.glob("*.png")):
        h = hashlib.sha256(f.read_bytes()).hexdigest()
        lines.append(f"{h}  {f.name}")
    (OUT_DIR / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Generated {len(cards)} codex cards + {len(medals)} battle medals in {OUT_DIR}")


if __name__ == "__main__":
    main()
