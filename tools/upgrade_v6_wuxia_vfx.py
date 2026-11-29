#!/usr/bin/env python3
"""
Generates razor-sharp (ZERO Gaussian blur) Chinese calligraphy ink-brush (水墨飞白)
VFX textures for 《守望·永昌》 V6: deep ink outer sweep, dry-brush flying-white streaks,
jade/gold/vermilion razor inner edge, and ink splatter droplets.
"""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

FX_DIR = Path(r"C:\Users\章智皓\AppData\Roaming\IppClub\DoraSSR\守望·永昌\tasks\YC-CAMERA-001A\chapter_complete\full_campaign_v6\effects")
S = 256


def hash1d(n):
    x = math.sin(n * 127.1 + 311.7) * 43758.5453
    return x - math.floor(x)


def make_ink_crescent(col_ink, col_mid, col_edge, seed=1):
    """Razor-sharp Chinese ink-brush crescent slash with dry-brush flying-white (飞白) & ink splatters."""
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    px = im.load()
    cx, cy = S * 0.5, S * 0.5
    for y in range(S):
        for x in range(S):
            dx, dy = x - cx, y - cy
            r = math.hypot(dx, dy) / (S * 0.47)
            ang = math.atan2(dy, dx)
            rel = ang + math.pi * 0.25
            while rel > math.pi:
                rel -= 2 * math.pi
            while rel < -math.pi:
                rel += 2 * math.pi
            span = math.pi * 0.78
            if abs(rel) < span:
                taper = math.cos((rel / span) * math.pi * 0.5) ** 0.95
                # Crisp dry-brush radial bristle modulation (飞白)
                bristle = hash1d(int(r * 65) + seed * 19) * 0.5 + hash1d(int(r * 130) + seed * 7) * 0.5
                r_center = 0.70 + 0.03 * math.sin(rel * 5.0)
                half_w = 0.24 * taper
                dr = r - r_center
                if abs(dr) < half_w:
                    u = abs(dr) / max(1e-5, half_w)
                    # Dry-brush tail gaps near outer edges (飞白效果)
                    if u > 0.62 and bristle > (1.0 - (u - 0.62) * 2.1):
                        continue
                    # Sharp outer ink border -> vivid mid color -> razor bright inner blade edge
                    if dr > half_w * 0.35:
                        # Outer cutting edge: razor-bright highlight
                        col = col_edge
                        a = 255
                    elif u < 0.48:
                        # Rich calligraphic ink core
                        col = col_ink
                        a = 248
                    else:
                        # Mid accent sweep (jade / gold / vermilion)
                        col = col_mid
                        a = int(235 * (1.0 - (u - 0.48) * 0.7))
                    px[x, y] = (col[0], col[1], col[2], max(0, min(255, a)))
    # Crisp ink splatter droplets flung off the outer arc
    d = ImageDraw.Draw(im)
    rng = random.Random(seed * 97)
    for _ in range(28):
        a = rng.uniform(-math.pi * 0.85, math.pi * 0.35)
        rr = rng.uniform(S * 0.36, S * 0.47)
        sx = cx + math.cos(a) * rr
        sy = cy + math.sin(a) * rr
        rad = rng.uniform(1.2, 4.2)
        c = col_ink if rng.random() < 0.65 else col_edge
        d.ellipse([sx - rad, sy - rad, sx + rad, sy + rad], fill=(c[0], c[1], c[2], 240))
    return im


def make_ink_starburst(col_ink, col_mid, col_core, rays=8, seed=2):
    """Razor-sharp polygonal ink + gold/jade starburst flash (ZERO blur)."""
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = S * 0.5, S * 0.5
    # Outer ink spikes
    pts_ink = []
    pts_mid = []
    pts_core = []
    for i in range(rays * 2):
        ang = i * math.pi / rays
        major = (i % 2 == 0)
        r_ink = (S * 0.47 if (i % 4 == 0) else S * 0.37) if major else S * 0.085
        r_mid = r_ink * 0.78 if major else S * 0.065
        r_core = r_ink * 0.48 if major else S * 0.045
        pts_ink.append((cx + math.cos(ang) * r_ink, cy + math.sin(ang) * r_ink))
        pts_mid.append((cx + math.cos(ang) * r_mid, cy + math.sin(ang) * r_mid))
        pts_core.append((cx + math.cos(ang) * r_core, cy + math.sin(ang) * r_core))
    d.polygon(pts_ink, fill=(col_ink[0], col_ink[1], col_ink[2], 238))
    d.polygon(pts_mid, fill=(col_mid[0], col_mid[1], col_mid[2], 250))
    d.polygon(pts_core, fill=(col_core[0], col_core[1], col_core[2], 255))
    # Crisp ink & gold flecks
    rng = random.Random(seed * 31)
    for _ in range(22):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(S * 0.22, S * 0.46)
        sx, sy = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        rad = rng.uniform(1.5, 3.8)
        c = col_ink if rng.random() < 0.5 else col_mid
        d.ellipse([sx - rad, sy - rad, sx + rad, sy + rad], fill=(c[0], c[1], c[2], 245))
    return im


def make_ink_ring(col_ink, col_mid, col_edge, seed=3):
    """Crisp Chinese ink-brush enso (圆相) ring with sharp bristle texture."""
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    px = im.load()
    cx, cy = S * 0.5, S * 0.5
    for y in range(S):
        for x in range(S):
            r = math.hypot(x - cx, y - cy) / (S * 0.47)
            ang = math.atan2(y - cy, x - cx)
            bristle = hash1d(int(r * 75) + seed * 13)
            thick = 0.095 + 0.03 * math.sin(ang * 2.0 + seed)
            dr = abs(r - 0.78)
            if dr < thick:
                u = dr / thick
                if u > 0.65 and bristle > (1.0 - (u - 0.65) * 2.2):
                    continue
                if u < 0.32:
                    c = col_edge
                elif u < 0.70:
                    c = col_mid
                else:
                    c = col_ink
                px[x, y] = (c[0], c[1], c[2], 245)
            # Crisp inner accent thin ring
            dr2 = abs(r - 0.56)
            if dr2 < 0.025:
                px[x, y] = (col_edge[0], col_edge[1], col_edge[2], 230)
    return im


def make_ink_mote(col_ink, col_core):
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = S * 0.5, S * 0.5
    # Crisp calligraphic diamond/droplet spark
    d.polygon([(cx, cy - 82), (cx + 34, cy), (cx, cy + 82), (cx - 34, cy)], fill=(col_ink[0], col_ink[1], col_ink[2], 235))
    d.polygon([(cx, cy - 56), (cx + 20, cy), (cx, cy + 56), (cx - 20, cy)], fill=(col_core[0], col_core[1], col_core[2], 255))
    return im


def main():
    INK = (26, 22, 18)
    IVORY = (248, 245, 232)
    JADE = (84, 214, 178)
    GOLD = (238, 192, 82)
    VERMILION = (206, 58, 42)

    # 1. combo_heavy: 水墨飞白 + 青玉鎏金月牙斩
    make_ink_crescent(INK, JADE, GOLD, seed=1).save(FX_DIR / "fx_combo_heavy.png")
    make_ink_ring(INK, JADE, IVORY, seed=11).save(FX_DIR / "fx_combo_heavy_wake.png")
    make_ink_mote(INK, GOLD).save(FX_DIR / "fx_combo_heavy_mote.png")

    # 2. boss_break: 浓墨鎏金八芒破架斩星
    make_ink_starburst(INK, GOLD, IVORY, rays=8, seed=2).save(FX_DIR / "fx_boss_break.png")
    make_ink_ring(INK, GOLD, IVORY, seed=12).save(FX_DIR / "fx_boss_break_wake.png")
    make_ink_mote(INK, JADE).save(FX_DIR / "fx_boss_break_mote.png")

    # 3. perfect_dodge: 水墨青玉圆相灵环
    make_ink_ring(INK, JADE, IVORY, seed=3).save(FX_DIR / "fx_perfect_dodge.png")
    make_ink_crescent(INK, JADE, IVORY, seed=13).save(FX_DIR / "fx_perfect_dodge_wake.png")
    make_ink_mote(INK, JADE).save(FX_DIR / "fx_perfect_dodge_mote.png")

    # 4. rally_horn: 朱砂浓墨鎏金战意圆相
    make_ink_ring(INK, VERMILION, GOLD, seed=4).save(FX_DIR / "fx_rally_horn.png")
    make_ink_starburst(INK, VERMILION, GOLD, rays=6, seed=14).save(FX_DIR / "fx_rally_horn_wake.png")
    make_ink_mote(VERMILION, GOLD).save(FX_DIR / "fx_rally_horn_mote.png")

    # 5. oil_fire: 朱砂明焰水墨爆裂
    make_ink_starburst(INK, VERMILION, GOLD, rays=6, seed=5).save(FX_DIR / "fx_oil_fire.png")
    make_ink_ring(INK, VERMILION, GOLD, seed=15).save(FX_DIR / "fx_oil_fire_wake.png")
    make_ink_mote(VERMILION, IVORY).save(FX_DIR / "fx_oil_fire_mote.png")

    # Preview on Ming rice-paper + warm-ink split so sharpness is unmistakable
    sheet = Image.new("RGBA", (256 * 5 + 48, 280), (228, 220, 202, 255))
    names = ["fx_combo_heavy.png", "fx_boss_break.png", "fx_perfect_dodge.png", "fx_rally_horn.png", "fx_oil_fire.png"]
    for i, nm in enumerate(names):
        im = Image.open(FX_DIR / nm)
        sheet.paste(im, (8 + i * 264, 12), im)
    sheet.save(FX_DIR / "wuxia_vfx_preview.png")
    print("OK: 15 razor-sharp Chinese ink-brush (水墨飞白) VFX textures generated!")


if __name__ == "__main__":
    main()
