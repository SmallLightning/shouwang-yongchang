"""Bake pure Chinese water-ink (水墨留白) 3D VFX GLBs for V6:
- Strict black-and-white palette (~75% watery translucent white, ~25% fine ink wisps)
- Fluid S-wave water undulation and generous negative space (留白)
- Minimalist enemy hit-slash & heavy water-ripple meshes (zero gaudy sparks)
- Preserves the delicate celadon/gold jade vortex for the prologue jade pendant
"""
from pathlib import Path
import sys, math

ROOT = Path(__file__).resolve().parents[1]
V6_DIR = ROOT / "tasks" / "YC-CAMERA-001A" / "chapter_complete" / "full_campaign_v6"
OUT_DIR = V6_DIR / "v6models"
OUT_DIR.mkdir(exist_ok=True)
sys.path.insert(0, str(ROOT / "tasks" / "YC-012A" / "tools"))
from glb import GLB


def srgb_to_lin(c: int) -> float:
    v = c / 255.0
    return ((v + 0.055) / 1.055) ** 2.4 if c > 10 else v / 12.92


def hex_rgba(h: str, a: float):
    b = bytes.fromhex(h)
    return (srgb_to_lin(b[0]), srgb_to_lin(b[1]), srgb_to_lin(b[2]), float(a))


class MeshBuilder:
    def __init__(self):
        self.v = []
        self.c = []
        self.idx = []

    def add_quad(self, p0, p1, p2, p3, c0, c1, c2, c3):
        k = len(self.v)
        self.v.extend((p0, p1, p2, p3))
        self.c.extend((c0, c1, c2, c3))
        self.idx.extend((k, k + 1, k + 2, k, k + 2, k + 3))

    def add_tri(self, p0, p1, p2, c0, c1, c2):
        k = len(self.v)
        self.v.extend((p0, p1, p2))
        self.c.extend((c0, c1, c2))
        self.idx.extend((k, k + 1, k + 2))

    def add_needle(self, cx, cy, cz, rx, ry, rz, col_tip, col_mid, col_tail, yaw=0.0, pitch=0.0):
        cyw, syw = math.cos(yaw), math.sin(yaw)
        cpt, spt = math.cos(pitch), math.sin(pitch)

        def xf(x, y, z):
            y1 = y * cpt - z * spt
            z1 = y * spt + z * cpt
            x2 = x * cyw + z1 * syw
            z2 = -x * syw + z1 * cyw
            return (cx + x2, cy + y1, cz + z2)

        top = xf(0, ry, 0)
        bot = xf(0, -ry, 0)
        ring = [xf(rx, 0, 0), xf(0, 0, rz), xf(-rx, 0, 0), xf(0, 0, -rz)]
        for i in range(4):
            a, b = ring[i], ring[(i + 1) % 4]
            self.add_tri(top, a, b, col_tip, col_mid, col_mid)
            self.add_tri(bot, b, a, col_tail, col_mid, col_mid)

    def add_filigree_ring(self, radius, width, tilt_x=0.0, tilt_z=0.0, cy=0.0,
                          col_edge=None, col_fade=None, segs=56, wave_amp=0.0, wave_freq=3):
        cx_r, sx_r = math.cos(tilt_x), math.sin(tilt_x)
        cz_r, sz_r = math.cos(tilt_z), math.sin(tilt_z)

        def xf(x, y, z):
            x1 = x * cz_r - y * sz_r
            y1 = x * sz_r + y * cz_r
            y2 = y1 * cx_r - z * sx_r
            z2 = y1 * sx_r + z * cx_r
            return (x1, cy + y2, z2)

        for i in range(segs):
            a0 = math.tau * i / segs
            a1 = math.tau * (i + 1) / segs
            c0, s0 = math.cos(a0), math.sin(a0)
            c1, s1 = math.cos(a1), math.sin(a1)
            r0 = radius + wave_amp * math.sin(a0 * wave_freq)
            r1 = radius + wave_amp * math.sin(a1 * wave_freq)
            p_o0 = xf(r0 * c0, 0, r0 * s0)
            p_o1 = xf(r1 * c1, 0, r1 * s1)
            p_i0 = xf((r0 - width) * c0, 0, (r0 - width) * s0)
            p_i1 = xf((r1 - width) * c1, 0, (r1 - width) * s1)
            self.add_quad(p_o0, p_o1, p_i1, p_i0, col_edge, col_edge, col_fade, col_fade)
            v_t0 = xf((r0 - width * 0.25) * c0, width * 0.22, (r0 - width * 0.25) * s0)
            v_t1 = xf((r1 - width * 0.25) * c1, width * 0.22, (r1 - width * 0.25) * s1)
            self.add_quad(p_o0, p_o1, v_t1, v_t0, col_edge, col_edge, col_fade, col_fade)

    def add_water_ink_wave(self, r_max, width_max, arc_start, arc_end, y_base=0.0,
                           wave_y=0.18, wave_r=0.08, tilt_x=0.0, tilt_z=0.0,
                           ink_ratio=0.24, white_alpha=0.88, segs=56):
        """Fluid water-ink crescent: ~75% watery translucent white, ~25% fine ink edge/wisp."""
        cx_r, sx_r = math.cos(tilt_x), math.sin(tilt_x)
        cz_r, sz_r = math.cos(tilt_z), math.sin(tilt_z)

        def xf(x, y, z):
            x1 = x * cz_r - y * sz_r
            y1 = x * sz_r + y * cz_r
            y2 = y1 * cx_r - z * sx_r
            z2 = y1 * sx_r + z * cx_r
            return (x1, y_base + y2, z2)

        for i in range(segs):
            u0, u1 = i / segs, (i + 1) / segs
            a0 = arc_start + (arc_end - arc_start) * u0
            a1 = arc_start + (arc_end - arc_start) * u1

            def prof(u):
                env = (math.sin(math.pi * u) ** 0.85) * (0.42 + 0.58 * (u ** 0.55))
                # Gentle liquid S-wave ripple along radius & height
                ripple_r = wave_r * math.sin(u * math.tau * 1.5)
                ripple_y = wave_y * math.sin((u - 0.35) * math.tau * 0.75)
                r_out = r_max * (0.86 + 0.14 * math.sin(math.pi * u)) + ripple_r
                w = width_max * env
                alp = min(1.0, (math.sin(math.pi * u) ** 0.72) * 1.22)
                return r_out, w, ripple_y, alp

            ro0, w0, ly0, al0 = prof(u0)
            ro1, w1, ly1, al1 = prof(u1)

            def pt(r, a, y):
                return xf(r * math.sin(a), y, r * math.cos(a))

            # Water-first radial gradient:
            # 1) outer crisp water-white crest (#fcfcfa, high alpha)
            # 2) wide translucent watery white mist (#eef1f0, soft alpha) -> gives liquid feel!
            # 3) thin delicate dark ink brush spine (#15181a) -> ONLY ink_ratio wide!
            # 4) feathered water-wash fade to 0
            p0_0, p0_1 = pt(ro0, a0, ly0), pt(ro1, a1, ly1)
            p1_0, p1_1 = pt(ro0 - w0 * 0.42, a0, ly0 + 0.03), pt(ro1 - w1 * 0.42, a1, ly1 + 0.03)
            p2_0, p2_1 = pt(ro0 - w0 * (0.42 + ink_ratio), a0, ly0 + 0.01), pt(ro1 - w1 * (0.42 + ink_ratio), a1, ly1 + 0.01)
            p3_0, p3_1 = pt(ro0 - w0, a0, ly0 - 0.02), pt(ro1 - w1, a1, ly1 - 0.02)

            cw0, cw1 = hex_rgba("fcfcfa", white_alpha * al0), hex_rgba("fcfcfa", white_alpha * al1)
            cm0, cm1 = hex_rgba("e6eae9", 0.42 * white_alpha * al0), hex_rgba("e6eae9", 0.42 * white_alpha * al1)
            ci0, ci1 = hex_rgba("14171a", 0.76 * al0), hex_rgba("14171a", 0.76 * al1)
            cf0, cf1 = hex_rgba("dfe4e3", 0.0), hex_rgba("dfe4e3", 0.0)

            self.add_quad(p0_0, p0_1, p1_1, p1_0, cw0, cw1, cm1, cm0)
            self.add_quad(p1_0, p1_1, p2_1, p2_0, cm0, cm1, ci1, ci0)
            self.add_quad(p2_0, p2_1, p3_1, p3_0, ci0, ci1, cf1, cf0)

            # Vertical translucent water-spray veil rising off the white crest
            pf0 = pt(ro0 - w0 * 0.14, a0, ly0 + w0 * 0.24)
            pf1 = pt(ro1 - w1 * 0.14, a1, ly1 + w1 * 0.24)
            self.add_quad(p0_0, p0_1, pf1, pf0, hex_rgba("f8faf9", 0.52 * al0), hex_rgba("f8faf9", 0.52 * al1), cf1, cf0)

    def save(self, name: str):
        g = GLB()
        g.d["materials"] = [
            dict(
                doubleSided=True,
                alphaMode="BLEND",
                extensions={"KHR_materials_unlit": {}},
            )
        ]
        g.d["extensionsUsed"] = ["KHR_materials_unlit"]
        g.d["meshes"] = [
            {
                "primitives": [
                    dict(
                        attributes={
                            "POSITION": g.acc(self.v, "VEC3"),
                            "COLOR_0": g.acc(self.c, "VEC4"),
                        },
                        indices=g.acc(self.idx, "SCALAR", 5125),
                        material=0,
                    )
                ]
            }
        ]
        g.d["nodes"] = [{"mesh": 0}]
        path = OUT_DIR / f"{name}.glb"
        g.save(path)
        print(f"Baked {path.name}: {len(self.v)} verts, {len(self.idx)//3} tris, {path.stat().st_size} bytes")


def bake_slash_arc():
    """1. Pure black-and-white water-ink sword arc (75% watery white, 25% fine ink wisp)."""
    m = MeshBuilder()

    # Main sweeping watery-white crescent with subtle ink spine
    m.add_water_ink_wave(
        r_max=2.38, width_max=0.96,
        arc_start=math.radians(-128), arc_end=math.radians(112),
        y_base=0.0, wave_y=0.16, wave_r=0.07,
        ink_ratio=0.18, white_alpha=0.90, segs=56
    )

    # Secondary wispy white water-spray ribbon floating just above
    m.add_water_ink_wave(
        r_max=2.56, width_max=0.22,
        arc_start=math.radians(-70), arc_end=math.radians(104),
        y_base=0.12, wave_y=0.10, wave_r=0.05, tilt_x=math.radians(5),
        ink_ratio=0.08, white_alpha=0.72, segs=36
    )

    # Single slender trailing dark-ink calligraphy stroke (飞白)
    m.add_water_ink_wave(
        r_max=2.08, width_max=0.16,
        arc_start=math.radians(-122), arc_end=math.radians(55),
        y_base=-0.07, wave_y=-0.09, wave_r=0.04, tilt_x=math.radians(-5),
        ink_ratio=0.45, white_alpha=0.55, segs=32
    )

    m.save("vfx3d_slash_arc")


def bake_whirlwind():
    """2. Airy 3-tier pure white water-ink whirlwind ([R] 回风落雁诀) with generous 留白."""
    m = MeshBuilder()

    # 3 spacious, flowing water-ink arcs rising cleanly with plenty of breathing space
    m.add_water_ink_wave(
        r_max=3.35, width_max=0.78, arc_start=-2.3, arc_end=1.6,
        y_base=0.35, wave_y=0.18, wave_r=0.09, tilt_x=math.radians(7), tilt_z=math.radians(-5),
        ink_ratio=0.20, white_alpha=0.88, segs=44
    )
    m.add_water_ink_wave(
        r_max=2.85, width_max=0.66, arc_start=0.2, arc_end=4.0,
        y_base=1.18, wave_y=0.20, wave_r=0.08, tilt_x=math.radians(-8), tilt_z=math.radians(7),
        ink_ratio=0.16, white_alpha=0.82, segs=44
    )
    m.add_water_ink_wave(
        r_max=2.25, width_max=0.52, arc_start=2.4, arc_end=5.9,
        y_base=2.02, wave_y=0.15, wave_r=0.06, tilt_x=math.radians(6), tilt_z=math.radians(6),
        ink_ratio=0.14, white_alpha=0.76, segs=40
    )

    # Translucent pure-white water ripple on the ground (like skimming water)
    m.add_filigree_ring(
        radius=3.50, width=0.52, cy=0.06,
        col_edge=hex_rgba("f8faf9", 0.78), col_fade=hex_rgba("e2e7e6", 0.0),
        segs=56, wave_amp=0.08, wave_freq=4
    )
    m.add_filigree_ring(
        radius=2.35, width=0.18, cy=0.08,
        col_edge=hex_rgba("1b2024", 0.52), col_fade=hex_rgba("e2e7e6", 0.0),
        segs=48, wave_amp=0.05, wave_freq=3
    )

    m.save("vfx3d_whirlwind")


def bake_rally_pillar():
    """3. Unified pure white water-ink mist waves rising cleanly ([Q] 众志成城)."""
    m = MeshBuilder()

    # 2 delicate white-ink water ripples expanding outward
    m.add_filigree_ring(
        radius=2.45, width=0.38, cy=0.08,
        col_edge=hex_rgba("fafbf9", 0.85), col_fade=hex_rgba("dfe5e4", 0.0),
        segs=56, wave_amp=0.06, wave_freq=3
    )
    m.add_filigree_ring(
        radius=1.70, width=0.16, cy=0.78,
        col_edge=hex_rgba("202528", 0.48), col_fade=hex_rgba("f0f3f2", 0.0),
        segs=48, wave_amp=0.04, wave_freq=3
    )

    # 3 airy ascending white-mist water ribbons with whisper-thin ink edge
    segs = 38
    for arm in range(3):
        phase = arm * math.tau / 3.0
        for i in range(segs):
            u0, u1 = i / segs, (i + 1) / segs
            e0 = math.sin(math.pi * u0) ** 0.85
            e1 = math.sin(math.pi * u1) ** 0.85
            a0 = phase + u0 * math.tau * 0.78
            a1 = phase + u1 * math.tau * 0.78
            r0 = 1.68 - 0.42 * u0 + 0.07 * math.sin(u0 * math.tau * 2)
            r1 = 1.68 - 0.42 * u1 + 0.07 * math.sin(u1 * math.tau * 2)
            y0, y1 = 0.08 + 3.05 * u0, 0.08 + 3.05 * u1
            w0, w1 = 0.16 * e0, 0.16 * e1

            p_o0 = ((r0 + w0) * math.cos(a0), y0, (r0 + w0) * math.sin(a0))
            p_o1 = ((r1 + w1) * math.cos(a1), y1, (r1 + w1) * math.sin(a1))
            p_i0 = ((r0 - w0) * math.cos(a0), y0 + 0.07, (r0 - w0) * math.sin(a0))
            p_i1 = ((r1 - w1) * math.cos(a1), y1 + 0.07, (r1 - w1) * math.sin(a1))
            m.add_quad(
                p_o0, p_o1, p_i1, p_i0,
                hex_rgba("fafbf9", 0.82 * e0),
                hex_rgba("fafbf9", 0.82 * e1),
                hex_rgba("22272a", 0.0),
                hex_rgba("22272a", 0.0),
            )

    m.save("vfx3d_rally_pillar")


def bake_hit_slash():
    """4. Minimalist Chinese 留白 enemy hit: 1 razor white flash line + 3 tiny ink droplets."""
    m = MeshBuilder()

    # Razor-thin pure white cut line (2.1m long, 0.055m max width, tapered to needle points)
    segs = 18
    for i in range(segs):
        u0, u1 = i / segs, (i + 1) / segs
        x0, x1 = (u0 - 0.5) * 2.1, (u1 - 0.5) * 2.1
        w0 = 0.055 * (math.sin(math.pi * u0) ** 1.1)
        w1 = 0.055 * (math.sin(math.pi * u1) ** 1.1)
        a0 = math.sin(math.pi * u0) ** 0.7
        a1 = math.sin(math.pi * u1) ** 0.7
        cw0, cw1 = hex_rgba("ffffff", 0.96 * a0), hex_rgba("ffffff", 0.96 * a1)
        cf0, cf1 = hex_rgba("eef2f1", 0.0), hex_rgba("eef2f1", 0.0)
        # Crossed planes (XY and XZ) so the white cut line reads razor-sharp from any angle
        m.add_quad((x0, 0, 0), (x1, 0, 0), (x1, w1, 0), (x0, w0, 0), cw0, cw1, cf1, cf0)
        m.add_quad((x0, 0, 0), (x1, 0, 0), (x1, -w1, 0), (x0, -w0, 0), cw0, cw1, cf1, cf0)
        m.add_quad((x0, 0, 0), (x1, 0, 0), (x1, 0, w1), (x0, 0, w0), cw0, cw1, cf1, cf0)
        m.add_quad((x0, 0, 0), (x1, 0, 0), (x1, 0, -w1), (x0, 0, -w0), cw0, cw1, cf1, cf0)

        # Whisper-thin parallel dark-ink brush echo offset slightly
        if 0.15 < u0 < 0.85:
            iw0 = 0.022 * math.sin(math.pi * u0)
            iw1 = 0.022 * math.sin(math.pi * u1)
            ci0, ci1 = hex_rgba("14171a", 0.68 * a0), hex_rgba("14171a", 0.68 * a1)
            m.add_quad((x0, 0.05, 0), (x1, 0.05, 0), (x1, 0.05 + iw1, 0), (x0, 0.05 + iw0, 0), ci0, ci1, cf1, cf0)

    # 3 tiny, airy ink-and-water droplets flicking off the cut (generous 留白)
    drops = [
        (0.55, 0.14, 0.08, 0.016, 0.085, True),
        (-0.48, -0.10, -0.06, 0.014, 0.070, False),
        (0.82, -0.08, 0.04, 0.012, 0.060, True),
    ]
    for dx, dy, dz, r, ln, is_ink in drops:
        c_top = hex_rgba("181c1f" if is_ink else "ffffff", 0.82)
        c_mid = hex_rgba("3a4044" if is_ink else "e8eceb", 0.45)
        c_bot = hex_rgba("e8eceb", 0.0)
        m.add_needle(dx, dy, dz, r, ln, r, c_top, c_mid, c_bot, yaw=0.4, pitch=1.2)

    m.save("vfx3d_hit_slash")


def bake_hit_heavy():
    """5. Minimalist Chinese 留白 heavy/break hit: 1 pure-white water-ripple ring + crisp ink arc."""
    m = MeshBuilder()

    # Expanding translucent white water ring
    m.add_filigree_ring(
        radius=1.35, width=0.22, tilt_x=math.radians(18),
        col_edge=hex_rgba("ffffff", 0.90), col_fade=hex_rgba("e6eae9", 0.0),
        segs=48, wave_amp=0.04, wave_freq=3
    )
    # Single crisp black-and-white diagonal brush cut
    m.add_water_ink_wave(
        r_max=1.55, width_max=0.34,
        arc_start=math.radians(-75), arc_end=math.radians(75),
        y_base=0.0, wave_y=0.08, wave_r=0.04, tilt_x=math.radians(24),
        ink_ratio=0.28, white_alpha=0.92, segs=36
    )

    m.save("vfx3d_hit_heavy")


def bake_jade_vortex():
    """6. Preserve the delicate prologue jade armillary vortex."""
    m = MeshBuilder()
    m.add_needle(
        0, 0, 0, 0.13, 0.24, 0.13,
        hex_rgba("f2fffb", 0.88),
        hex_rgba("74bfa9", 0.58),
        hex_rgba("d6b874", 0.72)
    )
    m.add_filigree_ring(
        radius=1.12, width=0.055, tilt_x=math.radians(32), tilt_z=math.radians(16),
        col_edge=hex_rgba("9de0cd", 0.90), col_fade=hex_rgba("2c5e54", 0.0), segs=56
    )
    m.add_filigree_ring(
        radius=1.46, width=0.048, tilt_x=math.radians(-40), tilt_z=math.radians(24),
        col_edge=hex_rgba("e0c280", 0.86), col_fade=hex_rgba("639e92", 0.0), segs=56
    )
    m.add_filigree_ring(
        radius=1.82, width=0.042, tilt_x=math.radians(15), tilt_z=math.radians(-46),
        col_edge=hex_rgba("d8f2ea", 0.74), col_fade=hex_rgba("1d4039", 0.0), segs=56
    )
    golden_angle = 2.39996323
    for k in range(28):
        t = (k + 0.5) / 28.0
        ang = k * golden_angle
        elev = (t - 0.5) * 1.65
        rad = 0.58 + 1.32 * (1.0 - abs(t - 0.5) * 1.15)
        x = rad * math.cos(ang)
        z = rad * math.sin(ang)
        is_gold = (k % 3 == 0)
        m.add_needle(
            x, elev, z, 0.018, 0.14 + 0.06 * (k % 3), 0.018,
            hex_rgba("f7ecd0" if is_gold else "e6fff7", 0.92),
            hex_rgba("cfb06d" if is_gold else "6cb5a2", 0.65),
            hex_rgba("2a4d46", 0.0),
            yaw=ang, pitch=0.35 * math.sin(k)
        )
    m.save("vfx3d_jade_vortex")


if __name__ == "__main__":
    bake_slash_arc()
    bake_whirlwind()
    bake_rally_pillar()
    bake_hit_slash()
    bake_hit_heavy()
    bake_jade_vortex()
    print("All 6 pure water-ink & jade 3D VFX GLBs baked successfully!")
