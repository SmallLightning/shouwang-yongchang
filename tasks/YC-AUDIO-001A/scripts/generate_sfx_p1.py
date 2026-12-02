#!/usr/bin/env python3
"""
Generate P1 SFX assets for YC-AUDIO-001A (《守望·永昌》):
- sfx/objects/  (9 General Object & Material SFX, Mono 48kHz 16-bit for 3D spatialization)
- sfx/training/ (7 Training Ground Equipment SFX, Mono 48kHz 16-bit for 3D spatialization)
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np

from dsp_core import (
    SR,
    fft_bandpass,
    biquad_resonator,
    make_ir,
    convolve_reverb,
    mix_into,
    fade_in_out,
    normalize_peak,
    soft_limit,
    write_wav_16bit,
)

BASE_DIR = Path(__file__).resolve().parent.parent


# ===========================================================================
# 1. GENERAL OBJECT SFX (sfx/objects/) — Mono 48kHz 16-bit for 3D engine
# Tailored small wooden-room early reflections (distinct from outdoor/UI/Jade)
# ===========================================================================

def generate_object_sfx() -> list[dict]:
    out_dir = BASE_DIR / "sfx" / "objects"
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(2026112821)
    ir_room = make_ir(rng, rt60=0.24, predelay_ms=6.0, low_cut=180, high_cut=4200, early_density=8, stereo=False)
    results = []

    def finish_mono(sig: np.ndarray, peak_db: float = -6.0, wet: float = 0.14) -> np.ndarray:
        out = convolve_reverb(sig, ir_room, wet=wet)[:len(sig)]
        return soft_limit(normalize_peak(out, peak_db=peak_db))

    # 1) SFX_WOOD_DOOR_OPEN — 1.05s wooden latch lift + hinge creak
    n = int(1.05 * SR)
    buf = np.zeros(n, dtype=np.float64)
    # Wooden latch click at 0.04s
    ln = int(0.08 * SR)
    lt = np.arange(ln) / SR
    latch = (np.sin(2.0 * np.pi * 420 * lt) * np.exp(-lt * 55) +
             fft_bandpass(rng.standard_normal(ln), 600, 3200) * np.exp(-lt * 95) * 0.4)
    mix_into(buf, latch * 0.55, 0.04)
    # Wooden pivot/hinge creak 0.16s–0.88s
    cn = int(0.72 * SR)
    ct = np.arange(cn) / SR
    press = np.sin(np.pi * ct / 0.72)
    f_hinge = 185.0 + 75.0 * (ct / 0.72) + 18.0 * np.sin(2.0 * np.pi * 4.5 * ct)
    ph = 2.0 * np.pi * np.cumsum(f_hinge) / SR
    creak = (0.55 * np.sin(ph) + 0.30 * np.sin(2.02 * ph) + 0.15 * np.sin(3.05 * ph)) * (press ** 1.4)
    rub = fft_bandpass(rng.standard_normal(cn), 220, 1400) * press * 0.35
    mix_into(buf, (creak * 0.45 + rub) * 0.75, 0.16)
    results.append(write_wav_16bit(out_dir / "SFX_WOOD_DOOR_OPEN.wav", finish_mono(fade_in_out(buf, 0.005, 0.12), -6.5)))

    # 2) SFX_WOOD_DOOR_CLOSE — 0.70s brief swing air + solid wooden thud + latch settle
    n = int(0.70 * SR)
    buf = np.zeros(n, dtype=np.float64)
    # Air whoosh 0.02–0.22s
    wn = int(0.20 * SR)
    wt = np.arange(wn) / SR
    whoosh = fft_bandpass(rng.standard_normal(wn), 140, 620) * np.sin(np.pi * wt / 0.20) * 0.22
    mix_into(buf, whoosh, 0.02)
    # Solid wooden door frame impact at 0.22s
    tn = int(0.32 * SR)
    tt = np.arange(tn) / SR
    thud = (
        0.75 * np.sin(2.0 * np.pi * (96.0 + 38.0 * np.exp(-tt / 0.02)) * tt) * np.exp(-tt * 16.0)
        + 0.35 * np.sin(2.0 * np.pi * 215.0 * tt) * np.exp(-tt * 28.0)
        + fft_bandpass(rng.standard_normal(tn), 120, 1400) * np.exp(-tt * 34.0) * 0.55
    )
    mix_into(buf, thud, 0.22)
    # Latch settle click at 0.31s
    mix_into(buf, latch * 0.38, 0.31)
    results.append(write_wav_16bit(out_dir / "SFX_WOOD_DOOR_CLOSE.wav", finish_mono(fade_in_out(buf, 0.004, 0.10), -5.0)))

    # 3) SFX_WOOD_CRATE — 0.95s heavy wooden crate scrape + settle
    n = int(0.95 * SR)
    t = np.arange(n) / SR
    buf = np.zeros(n, dtype=np.float64)
    scrape = fft_bandpass(rng.standard_normal(n), 110, 1150, order=2.0)
    res_body = biquad_resonator(scrape, 185.0, 3.2) * 0.65 + biquad_resonator(scrape, 390.0, 3.8) * 0.40
    env = np.sin(np.pi * np.clip(t / 0.72, 0.0, 1.0)) ** 1.3 * (0.78 + 0.22 * np.sin(2.0 * np.pi * 11.0 * t))
    buf += (scrape * 0.45 + res_body) * env
    # Settle thump at 0.66s
    sn = int(0.22 * SR)
    st_arr = np.arange(sn) / SR
    settle = np.sin(2.0 * np.pi * 115 * st_arr) * np.exp(-st_arr * 24) * 0.65 + fft_bandpass(rng.standard_normal(sn), 120, 900) * np.exp(-st_arr * 35) * 0.35
    mix_into(buf, settle, 0.66)
    results.append(write_wav_16bit(out_dir / "SFX_WOOD_CRATE.wav", finish_mono(fade_in_out(buf, 0.01, 0.12), -6.5)))

    # 4) SFX_BAMBOO_BASKET — 0.52s light hollow bamboo weave set-down
    n = int(0.52 * SR)
    buf = np.zeros(n, dtype=np.float64)
    # Multiple light hollow bamboo clicks/rattles
    for st, f, amp in [(0.02, 540, 0.65), (0.065, 680, 0.48), (0.12, 480, 0.36), (0.19, 610, 0.25)]:
        bn = int(0.14 * SR)
        bt = np.arange(bn) / SR
        bclick = (
            0.60 * np.sin(2.0 * np.pi * f * bt) * np.exp(-bt * 42.0)
            + 0.32 * np.sin(2.0 * np.pi * (f * 1.88) * bt) * np.exp(-bt * 65.0)
            + fft_bandpass(rng.standard_normal(bn), 900, 4200) * np.exp(-bt * 60.0) * 0.30
        )
        mix_into(buf, bclick * amp, st)
    results.append(write_wav_16bit(out_dir / "SFX_BAMBOO_BASKET.wav", finish_mono(fade_in_out(buf, 0.003, 0.08), -7.5)))

    # 5) SFX_COIN_LIGHT — 0.62s a few Ming copper cash coins clinking lightly
    n = int(0.62 * SR)
    buf = np.zeros(n, dtype=np.float64)
    for st, f, amp in [(0.02, 3420, 0.65), (0.075, 4180, 0.55), (0.135, 3690, 0.45), (0.21, 4520, 0.32)]:
        cn = int(0.32 * SR)
        ct = np.arange(cn) / SR
        # Bronze/copper coin inharmonic modes
        coin = (
            0.60 * np.sin(2.0 * np.pi * f * ct) * np.exp(-ct * 15.0)
            + 0.35 * np.sin(2.0 * np.pi * (f * 1.47) * ct) * np.exp(-ct * 22.0)
            + 0.22 * np.sin(2.0 * np.pi * (f * 2.13) * ct) * np.exp(-ct * 30.0)
        )
        mix_into(buf, coin * amp, st)
    results.append(write_wav_16bit(out_dir / "SFX_COIN_LIGHT.wav", finish_mono(fade_in_out(buf, 0.002, 0.08), -8.5, wet=0.18)))

    # 6) SFX_PAPER_FLIP — 0.42s crisp Xuan paper / ledger page turn
    n = int(0.42 * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    p1 = fft_bandpass(noise, 1100, 5600, order=1.8) * np.sin(np.pi * np.clip(t / 0.22, 0.0, 1.0)) ** 1.3
    p2 = fft_bandpass(rng.standard_normal(n), 700, 3200, order=1.8) * np.sin(np.pi * np.clip((t - 0.14) / 0.22, 0.0, 1.0)) ** 1.5
    paper = p1 * 0.65 + p2 * 0.55
    results.append(write_wav_16bit(out_dir / "SFX_PAPER_FLIP.wav", finish_mono(fade_in_out(paper, 0.004, 0.06), -9.0, wet=0.10)))

    # 7) SFX_FOOTSTEP_STONE — 0.26s cloth-soled Ming boot on bluestone slab
    n = int(0.26 * SR)
    t = np.arange(n) / SR
    # Heel contact + brief stone grit
    heel = np.sin(2.0 * np.pi * (140 + 60 * np.exp(-t / 0.015)) * t) * np.exp(-t * 48.0) * 0.55
    grit = fft_bandpass(rng.standard_normal(n), 450, 3600, order=1.5) * np.exp(-t * 36.0) * 0.42
    # Subtle toe-off micro-scuff at 0.07s
    scuff = fft_bandpass(rng.standard_normal(n), 900, 3200) * np.exp(-((t - 0.075) / 0.028) ** 2) * 0.18
    stone = heel + grit + scuff
    results.append(write_wav_16bit(out_dir / "SFX_FOOTSTEP_STONE.wav", finish_mono(fade_in_out(stone, 0.002, 0.05), -9.0, wet=0.08)))

    # 8) SFX_FOOTSTEP_WOOD — 0.28s cloth-soled step on dock/hall wooden plank
    n = int(0.28 * SR)
    t = np.arange(n) / SR
    plank = (
        0.72 * np.sin(2.0 * np.pi * (118 + 32 * np.exp(-t / 0.018)) * t) * np.exp(-t * 26.0)
        + 0.34 * np.sin(2.0 * np.pi * 245 * t) * np.exp(-t * 38.0)
        + fft_bandpass(rng.standard_normal(n), 180, 1500) * np.exp(-t * 42.0) * 0.38
    )
    results.append(write_wav_16bit(out_dir / "SFX_FOOTSTEP_WOOD.wav", finish_mono(fade_in_out(plank, 0.002, 0.05), -8.5, wet=0.12)))

    # 9) SFX_CLOTH_MOVE — 0.45s soft linen/cotton robe rustle
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    cloth = fft_bandpass(rng.standard_normal(n), 550, 3200, order=2.0)
    env = (np.sin(np.pi * t / 0.45) ** 1.4) * (0.75 + 0.25 * np.sin(2.0 * np.pi * 6.5 * t))
    results.append(write_wav_16bit(out_dir / "SFX_CLOTH_MOVE.wav", finish_mono(fade_in_out(cloth * env, 0.01, 0.08), -13.0, wet=0.06)))

    return results


# ===========================================================================
# 2. TRAINING GROUND SFX (sfx/training/) — Mono 48kHz 16-bit
# Distinct open-courtyard reflection; clear wood/leather/string/iron materials
# ===========================================================================

def generate_training_sfx() -> list[dict]:
    out_dir = BASE_DIR / "sfx" / "training"
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(2026112822)
    ir_yard = make_ir(rng, rt60=0.42, predelay_ms=11.0, low_cut=160, high_cut=4600, early_density=10, stereo=False)
    results = []

    def finish_yard(sig: np.ndarray, peak_db: float = -4.5, wet: float = 0.16) -> np.ndarray:
        out = convolve_reverb(sig, ir_yard, wet=wet)[:len(sig)]
        return soft_limit(normalize_peak(out, peak_db=peak_db))

    # 1) SFX_BOW_DRAW — 0.95s wooden bow flex + taut string creak
    n = int(0.95 * SR)
    t = np.arange(n) / SR
    u = t / 0.95
    # Wood flex creak rising in tension
    f_creak = 190.0 + 130.0 * (u ** 1.4) + 12.0 * np.sin(2.0 * np.pi * 9.0 * t)
    ph = 2.0 * np.pi * np.cumsum(f_creak) / SR
    wood_flex = (0.50 * np.sin(ph) + 0.28 * np.sin(2.05 * ph)) * (np.sin(np.pi * u) ** 1.2) * 0.42
    # Arrow shaft sliding across wooden bow rest
    slide = fft_bandpass(rng.standard_normal(n), 750, 3200, order=2.0) * (u ** 0.8) * np.exp(-np.maximum(u - 0.8, 0) * 14) * 0.35
    bow_draw = wood_flex + slide
    results.append(write_wav_16bit(out_dir / "SFX_BOW_DRAW.wav", finish_yard(fade_in_out(bow_draw, 0.02, 0.12), -8.0, 0.12)))

    # 2) SFX_ARROW_RELEASE — 0.48s crisp bowstring twang + arrow fletching air zip
    n = int(0.48 * SR)
    t = np.arange(n) / SR
    # Bowstring twang (low damped string)
    twang_f = 135.0 * (1.0 + 0.25 * np.exp(-t / 0.02))
    ph = 2.0 * np.pi * np.cumsum(twang_f) / SR
    twang = (0.70 * np.sin(ph) + 0.35 * np.sin(2.02 * ph) + 0.18 * np.sin(3.05 * ph)) * np.exp(-t * 14.0)
    # Arrow air zip (fast sweeping bandpass)
    zip_noise = fft_bandpass(rng.standard_normal(n), 1200, 6200, order=1.8) * np.exp(-((t - 0.045) / 0.038) ** 2) * 0.55
    rel = twang * 0.65 + zip_noise
    results.append(write_wav_16bit(out_dir / "SFX_ARROW_RELEASE.wav", finish_yard(fade_in_out(rel, 0.002, 0.08), -5.0, 0.15)))

    # 3) SFX_ARROW_TARGET — 0.38s solid wooden target thunk + shaft vibration
    n = int(0.38 * SR)
    t = np.arange(n) / SR
    thunk = (
        0.80 * np.sin(2.0 * np.pi * (128.0 + 55.0 * np.exp(-t / 0.015)) * t) * np.exp(-t * 28.0)
        + 0.42 * np.sin(2.0 * np.pi * 290.0 * t) * np.exp(-t * 42.0)
        + fft_bandpass(rng.standard_normal(n), 280, 2600) * np.exp(-t * 55.0) * 0.50
    )
    # Brief wooden arrow shaft wobble (65Hz rapid decay)
    wobble = np.sin(2.0 * np.pi * 88.0 * t) * np.exp(-t * 15.0) * 0.28
    results.append(write_wav_16bit(out_dir / "SFX_ARROW_TARGET.wav", finish_yard(fade_in_out(thunk + wobble, 0.001, 0.06), -4.5, 0.14)))

    # 4) SFX_SPEAR_SWING — 0.46s long wooden shaft + iron spearhead cutting air
    n = int(0.46 * SR)
    t = np.arange(n) / SR
    # Asymmetric air sweep (builds quickly, peaks at 0.18s, decays)
    env = np.exp(-((t - 0.17) / 0.085) ** 2)
    low_air = fft_bandpass(rng.standard_normal(n), 180, 750, order=2.0) * env * 0.65
    high_tip = fft_bandpass(rng.standard_normal(n), 950, 3200, order=2.0) * np.exp(-((t - 0.19) / 0.065) ** 2) * 0.48
    results.append(write_wav_16bit(out_dir / "SFX_SPEAR_SWING.wav", finish_yard(fade_in_out(low_air + high_tip, 0.01, 0.08), -5.5, 0.14)))

    # 5) SFX_SHIELD_HIT — 0.48s layered wood/leather shield impact (distinct from pure metal!)
    n = int(0.48 * SR)
    t = np.arange(n) / SR
    wood_thump = (
        0.78 * np.sin(2.0 * np.pi * (105.0 + 48.0 * np.exp(-t / 0.018)) * t) * np.exp(-t * 20.0)
        + 0.36 * np.sin(2.0 * np.pi * 230.0 * t) * np.exp(-t * 32.0)
    )
    leather_slap = fft_bandpass(rng.standard_normal(n), 220, 1900) * np.exp(-t * 38.0) * 0.65
    # Subtle iron rim rattle
    rim = (0.18 * np.sin(2.0 * np.pi * 1480 * t) + 0.12 * np.sin(2.0 * np.pi * 2390 * t)) * np.exp(-t * 24.0)
    results.append(write_wav_16bit(out_dir / "SFX_SHIELD_HIT.wav", finish_yard(fade_in_out(wood_thump + leather_slap + rim, 0.001, 0.08), -4.0, 0.18)))

    # 6) SFX_METAL_CLASH — 0.65s crisp iron blade/spearhead clash with authentic inharmonic ring
    n = int(0.65 * SR)
    t = np.arange(n) / SR
    impact = fft_bandpass(rng.standard_normal(n), 1200, 7500, order=1.5) * np.exp(-t * 95.0) * 0.65
    ring = np.zeros(n, dtype=np.float64)
    for f, amp, dec in [
        (1180.0, 0.42, 8.5),
        (1890.0, 0.38, 10.5),
        (2740.0, 0.30, 13.0),
        (3920.0, 0.22, 16.5),
        (5410.0, 0.14, 22.0),
    ]:
        ring += amp * np.sin(2.0 * np.pi * f * t + rng.uniform(0, 6.28)) * np.exp(-t * dec)
    results.append(write_wav_16bit(out_dir / "SFX_METAL_CLASH.wav", finish_yard(fade_in_out(impact + ring, 0.001, 0.12), -4.0, 0.20)))

    # 7) SFX_TRAINING_FOOTSTEP — 0.28s firm militia boot step on compacted dirt/earth
    n = int(0.28 * SR)
    t = np.arange(n) / SR
    earth_thud = np.sin(2.0 * np.pi * (88.0 + 35.0 * np.exp(-t / 0.02)) * t) * np.exp(-t * 32.0) * 0.62
    dirt_grit = fft_bandpass(rng.standard_normal(n), 280, 2400, order=1.8) * np.exp(-t * 28.0) * 0.52
    results.append(write_wav_16bit(out_dir / "SFX_TRAINING_FOOTSTEP.wav", finish_yard(fade_in_out(earth_thud + dirt_grit, 0.002, 0.05), -7.5, 0.10)))

    return results


def main() -> None:
    all_res = []
    for label, fn in [("OBJ", generate_object_sfx), ("TRN", generate_training_sfx)]:
        res = fn()
        all_res.extend(res)
        for m in res:
            name = Path(m["path"]).name
            print(f"[{label:4s}] {name:28s} | {m['duration_s']:5.2f}s | ch={m['channels']} | peak {m['peak_dbfs']:6.2f} dB | rms {m['rms_dbfs']:6.2f} dB")

    out_json = BASE_DIR / "logs" / "sfx_p1_render_metrics.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(all_res, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
