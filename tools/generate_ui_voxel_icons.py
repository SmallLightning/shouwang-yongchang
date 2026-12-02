#!/usr/bin/env python3
"""
Generate 15 crisp 64x64 RGBA Ming-Jiangnan voxel-art icons for 《守望·永昌》 R8:
- 6 Item icons (jade, grain, crate, weapon, intel, basket)
- 5 HUD bottom-bar icons (map, bag, codex, pause, guide)
- 4 Military unit icons (archer, spear, shield, reserve)
Strict palette: warm ink #2E2924, moon white #F1EEE4, honey wood #C89B63,
sandalwood #8A5A3B, vermilion #B5402F, willow green #A5AE6A, jade teal #6FA597, indigo #384C6B.
"""
from __future__ import annotations
import hashlib
from pathlib import Path
from PIL import Image, ImageDraw

OUT_DIR = Path(r"C:\Users\章智皓\AppData\Roaming\IppClub\DoraSSR\守望·永昌\assets\ui\icons")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# 16x16 pixel-voxel grids scaled 4x with subtle top-left highlight & bottom-right bevel -> crisp 64x64 voxel icons
PAL = {
    ".": None,
    "K": (46, 41, 36, 255),      # warm ink outline
    "W": (241, 238, 228, 255),   # moon white
    "P": (228, 217, 196, 255),   # parchment
    "H": (200, 155, 99, 255),    # honey wood
    "D": (138, 90, 59, 255),     # sandalwood
    "B": (96, 61, 40, 255),      # dark bark
    "R": (181, 64, 47, 255),     # vermilion
    "r": (136, 44, 33, 255),     # deep vermilion
    "J": (111, 165, 151, 255),   # jade teal
    "j": (162, 214, 200, 255),   # bright jade highlight
    "d": (68, 114, 104, 255),    # deep jade
    "G": (165, 174, 106, 255),   # willow green
    "g": (118, 128, 72, 255),    # deep willow
    "I": (56, 76, 107, 255),     # indigo
    "i": (92, 118, 156, 255),    # light indigo
    "Y": (222, 184, 104, 255),   # muted gold
    "S": (176, 182, 188, 255),   # steel light
    "s": (118, 125, 134, 255),   # steel dark
}

ICONS: dict[str, list[str]] = {
    # 1. Broken Jade Ring (残时玉)
    "icon_jade": [
        "......KKKK......",
        "....KKjjJJKK....",
        "...KjJjjJJJdK...",
        "..KjJKKKKKKJdK..",
        "..KJK..KK..KdK..",
        ".KjJK..KK...KK..",
        ".KJK............",
        ".KJK......KK....",
        ".KJdK....KdK....",
        "..KdK...KdJK....",
        "..KddKKKdJK.....",
        "...KddddJK......",
        "....KKKKK.......",
        "......KRRK......",
        "......KrRK......",
        "......KKKK......",
    ],
    # 2. Grain Sack (粮草/米袋)
    "icon_grain": [
        ".....KKKKKK.....",
        "....KPPPPPPK....",
        ".....KRRRRK.....",
        "....KPPWWPPK....",
        "...KPWWPPPPPK...",
        "..KPPWPPPPPPPK..",
        "..KPPPHHHPPPPK..",
        "..KPPPHGHPPPPK..",
        "..KPPPHHHPPPPK..",
        "..KPPPPPPPPDDK..",
        "..KPPPPPPPDDDK..",
        "..KPPPPPDDDDDK..",
        "...KDDDDDDDDK...",
        "....KKKKKKKK....",
        "................",
        "................",
    ],
    # 3. Wooden Supply Crate (木箱物资)
    "icon_crate": [
        "................",
        "..KKKKKKKKKKKK..",
        ".KHHHHHHHHHHHHK.",
        ".KHDDHHHHHHHHHK.",
        ".KHDDDDDDDDDDHK.",
        ".KHDDHWWWWHDHHK.",
        ".KHDDHWDDWHDHHK.",
        ".KHDDHWWWWHDHHK.",
        ".KHDDDDDDDDDDHK.",
        ".KHDDHHHHHHHHHK.",
        ".KHDDHBBBBHBBHK.",
        ".KHDDDDDDDDDDHK.",
        ".KBBBBBBBBBBBBK.",
        "..KKKKKKKKKKKK..",
        "................",
        "................",
    ],
    # 4. Militia Blade (修缮兵器)
    "icon_weapon": [
        "............KK..",
        "...........KSSK.",
        "..........KSSsK.",
        ".........KSSsK..",
        "........KSSsK...",
        ".......KSSsK....",
        "......KSSsK.....",
        ".....KSSsK......",
        "...KKYSsK.......",
        "..KYYYYK........",
        "...KKDK.........",
        "..KDRDK.........",
        ".KDRDK..........",
        ".KYYK...........",
        "..KK............",
        "................",
    ],
    # 5. Intel Scroll (哨报密信)
    "icon_intel": [
        "....KKKKKKKKK...",
        "...KHHHHHHHHHK..",
        "..KPPPPPPPPPPK..",
        "..KPPKKKKKKPPK..",
        "..KPPPPPPPPPPK..",
        "..KPPKKKKKPPPK..",
        "..KPPPPPPPPPPK..",
        "..KPPKKKPPPRRK..",
        "..KPPPPPPPRRRK..",
        "..KPPPPPPPRRK...",
        "..KPPDDDDDDPK...",
        "...KDDDDDDDDK...",
        "....KKKKKKKK....",
        "................",
        "................",
        "................",
    ],
    # 6. Bamboo Basket (竹筐)
    "icon_basket": [
        ".....KKKKKK.....",
        "....KHHHHHHK....",
        "...KHKK..KKHK...",
        "..KHK......KHK..",
        ".KKKKKKKKKKKKKK.",
        ".KHHHHHHHHHHHHK.",
        ".KHDHDHDHDHDHDK.",
        ".KDHDHDHDHDHDHK.",
        "..KHDHDHDHDHDK..",
        "..KDHDHDHDHDHK..",
        "...KDDDDDDDDK...",
        "...KBBBBBBBBK...",
        "....KKKKKKKK....",
        "................",
        "................",
        "................",
    ],
    # 7. HUD Map Scroll (舆图)
    "icon_map": [
        "................",
        ".KKKK.KKKK.KKKK.",
        "KPPPPKPPPPKPPPPK",
        "KPJJPKPGGPKPPPRK",
        "KPPJPKPGGPKPPRPK",
        "KPPJPKPPPPKPPPPK",
        "KPPPJKPJJPKPPPPK",
        "KPPPPKJPPJKPGGPK",
        "KPDDPKPPPPKPGGPK",
        "KPDDPKPDDPKPPPPK",
        "KPPPPKPPPPKPPPPK",
        "KDDDDKDDDDKDDDDK",
        ".KKKK.KKKK.KKKK.",
        "................",
        "................",
        "................",
    ],
    # 8. HUD Inventory Bag (行囊)
    "icon_bag": [
        ".....KKKKKK.....",
        "....KDDDDDDK....",
        ".....KYYYYK.....",
        "...KKHHHHHHKK...",
        "..KHHHHHHHHHHK..",
        ".KHHDDDDDDDDHHK.",
        ".KHDHHHHHHHHHDK.",
        ".KHDHHHRRHHHHDK.",
        ".KHDHHHRRHHHHDK.",
        ".KHDHHHHHHHHHDK.",
        ".KHHDDDDDDDDHHK.",
        ".KDDDDDDDDDDDDK.",
        "..KBBBBBBBBBBK..",
        "...KKKKKKKKKK...",
        "................",
        "................",
    ],
    # 9. HUD Codex Book (典籍)
    "icon_codex": [
        "................",
        "..KKKKKKKKKKKK..",
        ".KRRKPPPPPPPPPK.",
        ".KRRKPPWWWWPPPK.",
        ".KRRKPPPPPPPPPK.",
        ".KRRKPPKKKKPPPK.",
        ".KRRKPPPPPPPPPK.",
        ".KRRKPPKKKKPPPK.",
        ".KRRKPPPPPPPPPK.",
        ".KRRKPPDDDDPPPK.",
        ".KrrKPPPPPPPPPK.",
        ".KrrKDDDDDDDDDK.",
        "..KKKKKKKKKKKK..",
        "................",
        "................",
        "................",
    ],
    # 10. HUD Pause Seal (暂停印章)
    "icon_pause": [
        "................",
        "..KKKKKKKKKKKK..",
        ".KRRRRRRRRRRRRK.",
        ".KRWWWRRRRWWWRK.",
        ".KRWWWRRRRWWWRK.",
        ".KRWWWRRRRWWWRK.",
        ".KRWWWRRRRWWWRK.",
        ".KRWWWRRRRWWWRK.",
        ".KRWWWRRRRWWWRK.",
        ".KRWWWRRRRWWWRK.",
        ".KRWWWRRRRWWWRK.",
        ".KrrrrrrrrrrrrK.",
        "..KKKKKKKKKKKK..",
        "................",
        "................",
        "................",
    ],
    # 11. HUD Guide Compass (引路罗盘)
    "icon_guide": [
        ".....KKKKKK.....",
        "...KKHHHHHHKK...",
        "..KHHPPPPPPDHK..",
        ".KHPPPKPPKPPPDK.",
        ".KHPPRRPPPPPDDK.",
        ".KHPPRRRPPPPDDK.",
        ".KHPPRRWWPPPDDK.",
        ".KHPPPWWJJPPDDK.",
        ".KHPPPPJJJPPDDK.",
        ".KHPPPPPJJPPDDK.",
        ".KDPPPKPPKPPPDK.",
        "..KDDPPPPPPDDK..",
        "...KKDDDDDDKK...",
        ".....KKKKKK.....",
        "................",
        "................",
    ],
    # 12. Unit Archer (弓队)
    "icon_unit_archer": [
        "........KKKK....",
        "......KKHHHHK...",
        ".....KHHKKKK....",
        "....KHK...KSK...",
        "...KHK...KSSK...",
        "..KHK...KSSKK...",
        "..KHK..KHHK.....",
        "..KHK.KHHK......",
        "..KHKKHHK.......",
        "..KHHKHK........",
        "..KHK.KHK.......",
        ".KRRK..KHK......",
        ".KWWK...KHHKK...",
        "..KK.....KKKK...",
        "................",
        "................",
    ],
    # 13. Unit Spear (枪队)
    "icon_unit_spear": [
        "...........KK...",
        "..........KSSK..",
        ".........KSSSK..",
        "........KSSsK...",
        ".......KRRRK....",
        "......KRRrRK....",
        ".....KHHKKK.....",
        "....KHHK........",
        "...KHHK.........",
        "..KHHK..........",
        ".KHHK...........",
        ".KDK............",
        "..K.............",
        "................",
        "................",
        "................",
    ],
    # 14. Unit Blade & Shield (刀盾队)
    "icon_unit_shield": [
        "................",
        "...KKKKKKKKKK...",
        "..KYYYYYYYYYYK..",
        ".KYRRRRRRRRRRYK.",
        ".KYRKKKKKKKKRYK.",
        ".KYRKIIWWIIKRYK.",
        ".KYRKIWWWWIKRYK.",
        ".KYRKIIWWIIKRYK.",
        ".KYRKKKKKKKKRYK.",
        "..KYRRRRRRRRYK..",
        "..KYrrrrrrrrYK..",
        "...KYrrrrrrYK...",
        "....KYYYYYYK....",
        ".....KKKKKK.....",
        "................",
        "................",
    ],
    # 15. Unit Reserve Banner (预备队战旗)
    "icon_unit_reserve": [
        "..KK............",
        ".KYYK...........",
        "..KHK.KKKKKKKK..",
        "..KHKGGGGGGGGGK.",
        "..KHKGWWWWWWWGK.",
        "..KHKGWWGGGWWGK.",
        "..KHKGWWWWWWWGK.",
        "..KHKGGGGGGGGGK.",
        "..KHKgggggggggK.",
        "..KHK.KKKKKKKK..",
        "..KHK...........",
        "..KHK...........",
        "..KHK...........",
        "..KDK...........",
        "..KK............",
        "................",
    ],
}


def render_voxel_icon(grid: list[str], scale: int = 4) -> Image.Image:
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w * scale, h * scale), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            col = PAL.get(ch)
            if not col:
                continue
            r, g, b, a = col
            for dy in range(scale):
                for dx in range(scale):
                    # Subtle 3D voxel bevel: top/left slightly brighter, bottom/right slightly shaded
                    rr, gg, bb = r, g, b
                    if ch != "K":
                        if dy == 0 or dx == 0:
                            rr = min(255, int(r * 1.12))
                            gg = min(255, int(g * 1.12))
                            bb = min(255, int(b * 1.12))
                        elif dy == scale - 1 or dx == scale - 1:
                            rr = max(0, int(r * 0.84))
                            gg = max(0, int(g * 0.84))
                            bb = max(0, int(b * 0.84))
                    px[x * scale + dx, y * scale + dy] = (rr, gg, bb, a)
    return img


def main() -> None:
    sheet = Image.new("RGBA", (5 * 88, 3 * 88), (46, 41, 36, 255))
    draw = ImageDraw.Draw(sheet)
    lines = []
    for idx, (name, grid) in enumerate(ICONS.items()):
        img = render_voxel_icon(grid, scale=4)
        out_path = OUT_DIR / f"{name}.png"
        img.save(out_path, "PNG", optimize=True)
        sha = hashlib.sha256(out_path.read_bytes()).hexdigest()
        lines.append(f"{sha}  {name}.png")
        col = idx % 5
        row = idx // 5
        sheet.paste(img, (col * 88 + 12, row * 88 + 12), img)
    (OUT_DIR / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    sheet.save(OUT_DIR / "icon_sheet_preview.png", "PNG")
    print(f"Generated {len(ICONS)} crisp 64x64 RGBA voxel icons in {OUT_DIR}")


if __name__ == "__main__":
    main()
