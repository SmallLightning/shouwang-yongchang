#!/usr/bin/env python3
"""
Generate P0 SFX assets for YC-AUDIO-001A (《守望·永昌》):
- sfx/jade/        (8 Jade & Rewind SFX, Stereo 48kHz 16-bit)
- sfx/ui/          (9 UI Interaction SFX, Stereo 48kHz 16-bit)
- sfx/environment/ (7 Water Town Ambience SFX, Stereo 48kHz 16-bit)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import numpy as np

from dsp_core import (
    SR,
    note_to_hz,
    fft_bandpass,
    biquad_resonator,
    make_ir,
    convolve_reverb,
    mix_into,
    pan_mono,
    synth_jade_chime,
    synth_guqin,
    fade_in_out,
    make_seamless_loop,
    normalize_peak,
    normalize_peak_rms,
    soft_limit,
    write_wav_16bit,
)

BASE_DIR = Path(__file__).resolve().parent.parent


# ===========================================================================
# 1. JADE & REWIND SFX (sfx/jade/) — Unified nephrite stone/crystal identity
# Distinct per-event silhouettes, zero sci-fi buzz, zero ear-piercing harshness
# ===========================================================================

def generate_jade_sfx() -> list[dict]:
    out_dir = BASE_DIR / "sfx" / "jade"
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(2026112811)
    ir_jade = make_ir(rng, rt60=1.75, predelay_ms=18.0, low_cut=220, high_cut=6200, early_density=14)
    results = []

    # 1) SFX_JADE_IDLE — 6.0s seamless subtle nephrite resonance
    dur = 7.5
    n = int(dur * SR)
    t = np.arange(n) / SR
    base = np.zeros((n, 2), dtype=np.float64)
    for freq, amp, lfo_hz, pan in [
        (note_to_hz("D4"), 0.35, 0.22, -0.15),
        (note_to_hz("A4"), 0.28, 0.31, 0.18),
        (note_to_hz("E5"), 0.16, 0.43, -0.08),
        (note_to_hz("D5") * 2.756, 0.05, 0.57, 0.22),
    ]:
        mod = 0.65 + 0.35 * np.sin(2.0 * np.pi * lfo_hz * t + rng.uniform(0, 6.28))
        tone = np.sin(2.0 * np.pi * freq * t) * mod * amp
        base += pan_mono(tone, pan)
    air = fft_bandpass(rng.standard_normal(n), 1400, 4200, order=2.0) * 0.015
    base += np.column_stack([air, np.roll(air, 310)])
    idle = make_seamless_loop(base, crossfade_s=1.5)
    idle = soft_limit(normalize_peak_rms(idle, target_rms_db=-28.0, peak_ceiling_db=-6.0))
    results.append(write_wav_16bit(out_dir / "SFX_JADE_IDLE.wav", idle))

    # 2) SFX_JADE_GLOW — 2.4s clear crystalline awakening
    buf = np.zeros((int(2.4 * SR), 2), dtype=np.float64)
    mix_into(buf, synth_jade_chime(note_to_hz("D5"), 2.1, 0.62, shimmer=0.45, rng=rng), 0.05, 0.72, -0.15)
    mix_into(buf, synth_jade_chime(note_to_hz("A5"), 1.9, 0.54, shimmer=0.52, rng=rng), 0.16, 0.65, 0.18)
    mix_into(buf, synth_jade_chime(note_to_hz("E6"), 1.5, 0.30, shimmer=0.40, rng=rng), 0.28, 0.45, 0.0)
    glow = convolve_reverb(buf, ir_jade, wet=0.35)[:int(2.4 * SR)]
    glow = fade_in_out(glow, 0.02, 0.45)
    glow = soft_limit(normalize_peak(glow, peak_db=-4.0))
    results.append(write_wav_16bit(out_dir / "SFX_JADE_GLOW.wav", glow))

    # 3) SFX_JADE_CHARGE — 3.4s rising harmonic gather & reverse shimmer
    n = int(3.4 * SR)
    t = np.arange(n) / SR
    buf = np.zeros((n, 2), dtype=np.float64)
    # Warm rising harmonic core
    f_sweep = note_to_hz("D3") * (1.0 + 0.14 * (t / 3.4) ** 2.2)
    ph = 2.0 * np.pi * np.cumsum(f_sweep) / SR
    core = (0.7 * np.sin(ph) + 0.3 * np.sin(2.0 * ph)) * ((t / 3.4) ** 1.5) * 0.32
    buf += np.column_stack([core, core])
    # Converging reverse jade chimes
    for st, note, d, v, pan in [
        (0.0, "D5", 1.8, 0.38, -0.30),
        (0.5, "A5", 1.8, 0.48, 0.28),
        (1.0, "E5", 1.8, 0.54, -0.20),
        (1.4, "A5", 1.6, 0.60, 0.15),
        (1.8, "D6", 1.4, 0.64, 0.0),
    ]:
        c = synth_jade_chime(note_to_hz(note), d, v, shimmer=0.55, reverse_swell=True, rng=rng)
        mix_into(buf, c, st, 0.62, pan)
    charge = convolve_reverb(buf, ir_jade, wet=0.32)[:n]
    charge = fade_in_out(charge, 0.12, 0.12)
    charge = soft_limit(normalize_peak(charge, peak_db=-3.0))
    results.append(write_wav_16bit(out_dir / "SFX_JADE_CHARGE.wav", charge))

    # 4) SFX_JADE_CRACKLE — 1.7s delicate jade fragment harmonic micro-chimes
    n = int(1.7 * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    micro_events = [
        (0.04, 1560.0, 0.42, 0.45, -0.35),
        (0.14, 2180.0, 0.38, 0.38, 0.28),
        (0.27, 1820.0, 0.45, 0.50, -0.15),
        (0.46, 2640.0, 0.36, 0.36, 0.36),
        (0.68, 1980.0, 0.50, 0.42, -0.22),
        (0.95, 2410.0, 0.48, 0.32, 0.14),
    ]
    for st, f, d, v, pan in micro_events:
        c = synth_jade_chime(f, d, v, shimmer=0.30, rng=rng)
        mix_into(buf, c, st, 0.55, pan)
    crackle = convolve_reverb(buf, ir_jade, wet=0.25)[:n]
    crackle = fade_in_out(crackle, 0.01, 0.30)
    crackle = soft_limit(normalize_peak(crackle, peak_db=-5.5))
    results.append(write_wav_16bit(out_dir / "SFX_JADE_CRACKLE.wav", crackle))

    # 5) SFX_JADE_RELEASE — 2.5s brief vacuum pull -> crystalline bloom pulse
    n = int(2.5 * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    # 0.0-0.38s short reverse suction
    mix_into(buf, synth_jade_chime(note_to_hz("A5"), 0.40, 0.65, shimmer=0.6, reverse_swell=True, rng=rng),
             0.0, 0.72, 0.0)
    # 0.38s resonant release pulse (controlled sub + clear jade chord)
    tr = np.arange(int(2.1 * SR)) / SR
    sub = np.sin(2.0 * np.pi * 73.4 * tr) * np.exp(-tr * 2.2) * 0.42
    mix_into(buf, sub, 0.38, 0.85, 0.0)
    for note, off, pan, v in [("D5", 0.38, -0.25, 0.68), ("A5", 0.41, 0.25, 0.62), ("E6", 0.45, 0.0, 0.45)]:
        mix_into(buf, synth_jade_chime(note_to_hz(note), 1.9, v, shimmer=0.55, rng=rng), off, 0.68, pan)
    rel = convolve_reverb(buf, ir_jade, wet=0.36)[:n]
    rel = fade_in_out(rel, 0.015, 0.45)
    rel = soft_limit(normalize_peak(rel, peak_db=-2.5))
    results.append(write_wav_16bit(out_dir / "SFX_JADE_RELEASE.wav", rel))

    # 6) SFX_REWIND_START — 1.9s time-pull initiation (spatial inversion sweep)
    n = int(1.9 * SR)
    t = np.arange(n) / SR
    buf = np.zeros((n, 2), dtype=np.float64)
    # Filtered airy reverse-sweep noise (spatial pull, not sci-fi whoosh)
    noise = rng.standard_normal(n)
    whoosh_a = fft_bandpass(noise, 320, 1600, order=2.0) * (np.sin(np.pi * t / 1.9) ** 1.4) * 0.24
    whoosh_b = fft_bandpass(rng.standard_normal(n), 900, 3400, order=2.0) * ((t / 1.9) ** 1.6) * np.exp(-np.maximum(t - 1.35, 0) * 6.0) * 0.20
    buf += np.column_stack([whoosh_a + whoosh_b, np.roll(whoosh_a, 180) + whoosh_b * 0.92])
    mix_into(buf, synth_jade_chime(note_to_hz("E5"), 1.5, 0.58, shimmer=0.5, reverse_swell=True, rng=rng), 0.08, 0.65, -0.20)
    mix_into(buf, synth_jade_chime(note_to_hz("D5"), 1.2, 0.55, shimmer=0.45, reverse_swell=False, rng=rng), 0.72, 0.58, 0.20)
    rstart = convolve_reverb(buf, ir_jade, wet=0.34)[:n]
    rstart = fade_in_out(rstart, 0.04, 0.28)
    rstart = soft_limit(normalize_peak(rstart, peak_db=-3.0))
    results.append(write_wav_16bit(out_dir / "SFX_REWIND_START.wav", rstart))

    # 7) SFX_REWIND_LOOP — 6.0s seamless ethereal time-current reverse loop
    dur_raw = 7.6
    n = int(dur_raw * SR)
    t = np.arange(n) / SR
    buf = np.zeros((n, 2), dtype=np.float64)
    # Undulating filtered air current + soft reverse-grain jade pulses
    air_l = fft_bandpass(rng.standard_normal(n), 280, 1450, order=2.0) * (0.12 + 0.06 * np.sin(2.0 * np.pi * 0.55 * t))
    air_r = fft_bandpass(rng.standard_normal(n), 310, 1550, order=2.0) * (0.12 + 0.06 * np.cos(2.0 * np.pi * 0.55 * t))
    buf += np.column_stack([air_l, air_r])
    # Gentle low pulse
    sub = np.sin(2.0 * np.pi * note_to_hz("D2") * t) * (0.14 + 0.05 * np.sin(2.0 * np.pi * 0.8 * t))
    buf += np.column_stack([sub, sub])
    # Periodic reverse jade droplets
    for st, note, pan in [
        (0.3, "D5", -0.35), (1.3, "A5", 0.30), (2.2, "E5", -0.20),
        (3.3, "F5", 0.25), (4.4, "A5", -0.30), (5.5, "D5", 0.20), (6.4, "E5", -0.15),
    ]:
        c = synth_jade_chime(note_to_hz(note), 1.0, 0.36, shimmer=0.45, reverse_swell=True, rng=rng)
        mix_into(buf, c, st, 0.55, pan)
    rloop = make_seamless_loop(buf, crossfade_s=1.6)
    rloop = soft_limit(normalize_peak_rms(rloop, target_rms_db=-22.5, peak_ceiling_db=-4.0))
    results.append(write_wav_16bit(out_dir / "SFX_REWIND_LOOP.wav", rloop))

    # 8) SFX_REWIND_END — 2.6s clean settling chime into calm stillness
    n = int(2.6 * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    # Gentle descending crystal resolution (A5 -> E5 -> D5)
    mix_into(buf, synth_jade_chime(note_to_hz("A5"), 1.6, 0.48, shimmer=0.35, rng=rng), 0.02, 0.58, 0.20)
    mix_into(buf, synth_jade_chime(note_to_hz("E5"), 1.8, 0.46, shimmer=0.32, rng=rng), 0.22, 0.56, -0.18)
    mix_into(buf, synth_jade_chime(note_to_hz("D5"), 2.2, 0.56, shimmer=0.30, rng=rng), 0.44, 0.65, 0.0)
    rend = convolve_reverb(buf, ir_jade, wet=0.38)[:n]
    rend = fade_in_out(rend, 0.02, 0.65)
    rend = soft_limit(normalize_peak(rend, peak_db=-4.5))
    results.append(write_wav_16bit(out_dir / "SFX_REWIND_END.wav", rend))

    return results


# ===========================================================================
# 2. UI SFX (sfx/ui/) — Short, light, crisp; woodblock/movable-type/jade language
# Never heavy wooden thuds on every button; ultra-clean micro-room
# ===========================================================================

def _wood_tap(freq_hz: float, dur_s: float, brightness: float, rng: np.random.Generator) -> np.ndarray:
    """Delicate wood-type / bamboo micro-tap (light & refined, never clunky)."""
    n = int(dur_s * SR)
    t = np.arange(n) / SR
    sig = (
        0.72 * np.sin(2.0 * np.pi * freq_hz * t) * np.exp(-t * 48.0)
        + 0.34 * np.sin(2.0 * np.pi * (freq_hz * 1.62) * t) * np.exp(-t * 72.0)
        + 0.16 * brightness * np.sin(2.0 * np.pi * (freq_hz * 2.84) * t) * np.exp(-t * 110.0)
    )
    click = fft_bandpass(rng.standard_normal(n), 900, 4800, order=1.5) * np.exp(-t * 180.0) * 0.22 * brightness
    return fade_in_out(sig + click, 0.0015, 0.015)


def generate_ui_sfx() -> list[dict]:
    out_dir = BASE_DIR / "sfx" / "ui"
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(2026112812)
    # Ultra-short subtle woody micro-room (dry & crisp)
    ir_ui = make_ir(rng, rt60=0.14, predelay_ms=4.0, low_cut=260, high_cut=5500, early_density=6)
    results = []

    def finish_ui(sig_st: np.ndarray, peak_db: float, wet: float = 0.12) -> np.ndarray:
        out = convolve_reverb(sig_st, ir_ui, wet=wet)[:sig_st.shape[0]]
        return soft_limit(normalize_peak(out, peak_db=peak_db))

    # 1) UI_HOVER — 0.08s feather-light bamboo/paper brush
    n = int(0.08 * SR)
    t = np.arange(n) / SR
    brush = fft_bandpass(rng.standard_normal(n), 1800, 5200, order=1.5) * np.sin(np.pi * t / 0.08) ** 1.5 * 0.25
    tap = _wood_tap(920.0, 0.08, 0.5, rng) * 0.35
    hover = pan_mono(brush + tap, 0.0)
    results.append(write_wav_16bit(out_dir / "UI_HOVER.wav", finish_ui(hover, -14.0, 0.08)))

    # 2) UI_PRESS — 0.10s crisp light wood-type detent click
    tap = _wood_tap(680.0, 0.10, 0.85, rng)
    press = pan_mono(tap, 0.0)
    results.append(write_wav_16bit(out_dir / "UI_PRESS.wav", finish_ui(press, -9.0, 0.10)))

    # 3) UI_CONFIRM — 0.28s warm wood tap + subtle rising jade harmonic (D5 -> A5)
    buf = np.zeros((int(0.28 * SR), 2), dtype=np.float64)
    mix_into(buf, _wood_tap(590.0, 0.10, 0.75, rng), 0.0, 0.55, -0.06)
    mix_into(buf, synth_jade_chime(note_to_hz("D5"), 0.22, 0.35, shimmer=0.25, rng=rng), 0.015, 0.45, -0.08)
    mix_into(buf, synth_jade_chime(note_to_hz("A5"), 0.22, 0.32, shimmer=0.28, rng=rng), 0.055, 0.45, 0.08)
    results.append(write_wav_16bit(out_dir / "UI_CONFIRM.wav", finish_ui(fade_in_out(buf, 0.002, 0.05), -7.5, 0.14)))

    # 4) UI_CANCEL — 0.20s soft descending wood tap (A4 -> E4)
    buf = np.zeros((int(0.20 * SR), 2), dtype=np.float64)
    mix_into(buf, _wood_tap(520.0, 0.09, 0.55, rng), 0.0, 0.55, 0.06)
    mix_into(buf, _wood_tap(370.0, 0.12, 0.40, rng), 0.055, 0.50, -0.06)
    results.append(write_wav_16bit(out_dir / "UI_CANCEL.wav", finish_ui(fade_in_out(buf, 0.002, 0.04), -9.0, 0.10)))

    # 5) UI_ERROR — 0.26s muted low double-thud (clear rejection without harsh buzzer)
    buf = np.zeros((int(0.26 * SR), 2), dtype=np.float64)
    mix_into(buf, _wood_tap(220.0, 0.11, 0.30, rng), 0.0, 0.65, -0.05)
    mix_into(buf, _wood_tap(195.0, 0.13, 0.25, rng), 0.095, 0.70, 0.05)
    results.append(write_wav_16bit(out_dir / "UI_ERROR.wav", finish_ui(fade_in_out(buf, 0.002, 0.04), -8.0, 0.10)))

    # 6) UI_PAGE_OPEN — 0.32s soft Xuan-paper slide + delicate wooden frame settle
    n = int(0.32 * SR)
    t = np.arange(n) / SR
    buf = np.zeros((n, 2), dtype=np.float64)
    paper = fft_bandpass(rng.standard_normal(n), 950, 4600, order=1.8)
    env_p = np.sin(np.pi * np.clip(t / 0.24, 0.0, 1.0)) ** 1.3 * np.exp(-np.maximum(t - 0.16, 0) * 14.0)
    buf += pan_mono(paper * env_p * 0.38, -0.10)
    mix_into(buf, _wood_tap(540.0, 0.11, 0.55, rng), 0.14, 0.35, 0.10)
    results.append(write_wav_16bit(out_dir / "UI_PAGE_OPEN.wav", finish_ui(fade_in_out(buf, 0.005, 0.05), -8.5, 0.12)))

    # 7) UI_PAGE_CLOSE — 0.26s soft paper fold + muted lower settle
    n = int(0.26 * SR)
    t = np.arange(n) / SR
    buf = np.zeros((n, 2), dtype=np.float64)
    paper = fft_bandpass(rng.standard_normal(n), 750, 3600, order=1.8)
    env_p = np.sin(np.pi * np.clip(t / 0.20, 0.0, 1.0)) ** 1.4 * np.exp(-np.maximum(t - 0.13, 0) * 16.0)
    buf += pan_mono(paper * env_p * 0.35, 0.08)
    mix_into(buf, _wood_tap(390.0, 0.10, 0.42, rng), 0.11, 0.38, -0.08)
    results.append(write_wav_16bit(out_dir / "UI_PAGE_CLOSE.wav", finish_ui(fade_in_out(buf, 0.005, 0.05), -9.0, 0.12)))

    # 8) UI_ITEM_PICK — 0.22s tactile light click + subtle warm harmonic lift
    buf = np.zeros((int(0.22 * SR), 2), dtype=np.float64)
    mix_into(buf, _wood_tap(760.0, 0.09, 0.80, rng), 0.0, 0.55, 0.0)
    mix_into(buf, synth_jade_chime(note_to_hz("F#5"), 0.19, 0.28, shimmer=0.22, rng=rng), 0.025, 0.42, 0.06)
    results.append(write_wav_16bit(out_dir / "UI_ITEM_PICK.wav", finish_ui(fade_in_out(buf, 0.002, 0.04), -8.0, 0.12)))

    # 9) UI_TASK_COMPLETE — 1.35s restrained 3-note pentatonic guqin + jade cadence (D5-F#5-A5)
    buf = np.zeros((int(1.35 * SR), 2), dtype=np.float64)
    for st, note, pan in [(0.0, "D4", -0.15), (0.14, "F#4", 0.0), (0.28, "A4", 0.15)]:
        mix_into(buf, synth_guqin(note_to_hz(note), 1.0, 0.55, rng=rng), st, 0.58, pan)
    mix_into(buf, synth_jade_chime(note_to_hz("D5"), 1.0, 0.36, shimmer=0.30, rng=rng), 0.28, 0.45, 0.0)
    ir_task = make_ir(rng, rt60=0.85, predelay_ms=10.0, low_cut=200, high_cut=4500, early_density=10)
    out = convolve_reverb(buf, ir_task, wet=0.25)[:int(1.35 * SR)]
    out = fade_in_out(out, 0.004, 0.25)
    results.append(write_wav_16bit(out_dir / "UI_TASK_COMPLETE.wav", soft_limit(normalize_peak(out, -5.5))))

    return results


# ===========================================================================
# 3. WATER TOWN ENVIRONMENT SFX (sfx/environment/)
# Strictly honors user feedback: gentle irregular water, NO harsh noise,
# NO mechanical birds!
# ===========================================================================

def generate_environment_sfx() -> list[dict]:
    out_dir = BASE_DIR / "sfx" / "environment"
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(2026112813)
    results = []

    # 1) AMB_DOCK_WATER_SOFT — 24.0s seamless loop, ultra-gentle irregular water lapping
    raw_s = 26.0
    n = int(raw_s * SR)
    t = np.arange(n) / SR
    buf = np.zeros((n, 2), dtype=np.float64)
    # Very soft open-water air floor (low-passed at 290Hz, zero hiss!)
    air_l = fft_bandpass(rng.standard_normal(n), 55, 290, order=2.0) * (0.045 + 0.012 * np.sin(2.0 * np.pi * t / 9.3))
    air_r = fft_bandpass(rng.standard_normal(n), 60, 280, order=2.0) * (0.045 + 0.012 * np.cos(2.0 * np.pi * t / 11.7))
    buf += np.column_stack([air_l, air_r])

    # Irregular soft water laps against stone/wooden pilings (varying timings, cutoffs, stereo positions)
    laps = [
        (1.4, 1.35, 380, -0.35, 0.16),
        (4.8, 1.80, 440, 0.22, 0.14),
        (7.9, 1.15, 340, -0.18, 0.13),
        (11.6, 1.65, 420, 0.34, 0.15),
        (15.2, 1.45, 360, -0.28, 0.14),
        (18.7, 1.90, 460, 0.12, 0.16),
        (22.1, 1.30, 390, -0.15, 0.13),
    ]
    for st, dur, hi_hz, pan, amp in laps:
        ln = int(dur * SR)
        lt = np.arange(ln) / SR
        noise = fft_bandpass(rng.standard_normal(ln), 90, hi_hz, order=2.0)
        # Organic wave-crest envelope with slight secondary slosh
        env = (np.sin(np.pi * lt / dur) ** 1.9) * (0.82 + 0.18 * np.sin(2.0 * np.pi * 2.1 * lt))
        # Tiny resonant water-bubble warmth (240–420Hz)
        bubble = biquad_resonator(noise, hi_hz * 0.72, 3.5) * 0.35
        lap = (noise * 0.75 + bubble) * env * amp
        mix_into(buf, lap, st, 1.0, pan)

    water_loop = make_seamless_loop(buf, crossfade_s=2.0)
    water_loop = soft_limit(normalize_peak_rms(water_loop, target_rms_db=-32.0, peak_ceiling_db=-14.0))
    results.append(write_wav_16bit(out_dir / "AMB_DOCK_WATER_SOFT.wav", water_loop))

    # 2) AMB_BOAT_WOOD — 8.0s gentle wooden hull creak/nudge against mooring post
    n = int(8.0 * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for st, dur, f0, pan, amp in [
        (0.8, 0.75, 118.0, -0.24, 0.38),
        (3.6, 0.58, 146.0, 0.18, 0.32),
        (6.1, 0.85, 108.0, -0.12, 0.35),
    ]:
        cn = int(dur * SR)
        ct = np.arange(cn) / SR
        press = np.sin(np.pi * ct / dur)
        f_t = f0 + 14.0 * press + 4.5 * np.sin(2.0 * np.pi * 2.8 * ct)
        ph = 2.0 * np.pi * np.cumsum(f_t) / SR
        wood = (
            0.55 * np.sin(ph)
            + 0.30 * np.sin(2.04 * ph + 0.6)
            + 0.14 * np.sin(3.11 * ph + 1.1)
        )
        grain = fft_bandpass(rng.standard_normal(cn), 150, 880, order=2.0) * 0.8
        creak = (wood + grain) * (press ** 1.8) * amp
        mix_into(buf, creak, st, 1.0, pan)
    boat = fade_in_out(buf, 0.05, 0.25)
    boat = soft_limit(normalize_peak(boat, peak_db=-12.0))
    results.append(write_wav_16bit(out_dir / "AMB_BOAT_WOOD.wav", boat))

    # 3) AMB_ROPE_FRICTION — 4.5s hemp rope creaking/rubbing under gentle tension
    n = int(4.5 * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    for st, dur, f0, pan in [(0.4, 1.15, 310.0, -0.18), (2.2, 1.45, 275.0, 0.14)]:
        rn = int(dur * SR)
        rt = np.arange(rn) / SR
        # Stick-slip micro-pulses of hemp fibers
        slip_rate = 14.0 + 6.0 * np.sin(np.pi * rt / dur)
        slip_env = 0.55 + 0.45 * np.sin(2.0 * np.pi * np.cumsum(slip_rate) / SR)
        fiber = fft_bandpass(rng.standard_normal(rn), 220, 1450, order=2.0)
        res = biquad_resonator(fiber, f0, 4.5) * 0.65 + biquad_resonator(fiber, f0 * 1.9, 5.0) * 0.35
        env = np.sin(np.pi * rt / dur) ** 1.6
        mix_into(buf, (fiber * 0.45 + res) * slip_env * env, st, 0.7, pan)
    rope = fade_in_out(buf, 0.05, 0.20)
    rope = soft_limit(normalize_peak(rope, peak_db=-12.0))
    results.append(write_wav_16bit(out_dir / "AMB_ROPE_FRICTION.wav", rope))

    # 4) AMB_PADDLE_WATER — 3.2s single wooden oar dip & gentle water swirl
    n = int(3.2 * SR)
    t = np.arange(n) / SR
    buf = np.zeros((n, 2), dtype=np.float64)
    # 0.15s soft oar blade entry (low water plop)
    dn = int(0.45 * SR)
    dt = np.arange(dn) / SR
    plop = np.sin(2.0 * np.pi * (160.0 + 180.0 * (dt / 0.45)) * dt) * np.exp(-dt * 12.0) * 0.28
    splash = fft_bandpass(rng.standard_normal(dn), 180, 1400, order=2.0) * np.exp(-dt * 7.5) * 0.35
    mix_into(buf, plop + splash, 0.15, 0.85, -0.15)
    # 0.40s–2.2s gentle oar stroke water swirl
    sn = int(1.9 * SR)
    st_arr = np.arange(sn) / SR
    swirl = fft_bandpass(rng.standard_normal(sn), 110, 680, order=2.0)
    swirl_env = np.sin(np.pi * st_arr / 1.9) ** 1.5
    mix_into(buf, swirl * swirl_env * 0.42, 0.40, 0.90, 0.0)
    # 2.1s tiny water drips off lifted oar
    for dst, df, pan in [(2.15, 780, 0.10), (2.32, 920, 0.16), (2.56, 840, 0.05)]:
        gn = int(0.08 * SR)
        gt = np.arange(gn) / SR
        drip = np.sin(2.0 * np.pi * (df + 320 * gt / 0.08) * gt) * np.exp(-gt * 45.0) * 0.14
        mix_into(buf, drip, dst, 1.0, pan)
    paddle = fade_in_out(buf, 0.02, 0.25)
    paddle = soft_limit(normalize_peak(paddle, peak_db=-10.0))
    results.append(write_wav_16bit(out_dir / "AMB_PADDLE_WATER.wav", paddle))

    # 5) AMB_REEDS_WIND — 20.0s seamless loop, soft breeze rustling through lakeside reeds
    raw_s = 22.0
    n = int(raw_s * SR)
    t = np.arange(n) / SR
    # Smooth gust envelopes (asymmetric left/right)
    gust_l = 0.42 + 0.32 * np.sin(2.0 * np.pi * t / 7.8 + 0.4) + 0.18 * np.sin(2.0 * np.pi * t / 13.1)
    gust_r = 0.42 + 0.32 * np.sin(2.0 * np.pi * t / 8.4 + 1.9) + 0.18 * np.cos(2.0 * np.pi * t / 11.5)
    gust_l = np.clip(gust_l, 0.15, 1.0)
    gust_r = np.clip(gust_r, 0.15, 1.0)
    air_l = fft_bandpass(rng.standard_normal(n), 140, 520, order=2.0) * gust_l * 0.22
    air_r = fft_bandpass(rng.standard_normal(n), 150, 540, order=2.0) * gust_r * 0.22
    # Subtle soft reed-leaf rustle (bandpassed 1100–2800Hz, very low level)
    leaf_l = fft_bandpass(rng.standard_normal(n), 1100, 2700, order=2.5) * (gust_l ** 2.2) * 0.045
    leaf_r = fft_bandpass(rng.standard_normal(n), 1200, 2850, order=2.5) * (gust_r ** 2.2) * 0.045
    reeds = make_seamless_loop(np.column_stack([air_l + leaf_l, air_r + leaf_r]), crossfade_s=2.0)
    reeds = soft_limit(normalize_peak_rms(reeds, target_rms_db=-31.0, peak_ceiling_db=-14.0))
    results.append(write_wav_16bit(out_dir / "AMB_REEDS_WIND.wav", reeds))

    # 6) AMB_BIRDS_NATURAL — 18.0s ultra-sparse distant organic bird trial
    # NOTE: Explicitly documented as synth trial; default muted until CC0 field recording replaces it.
    n = int(18.0 * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    ir_far = make_ir(rng, rt60=0.95, predelay_ms=25.0, low_cut=400, high_cut=3600, early_density=8)

    def distant_bird_syllable(f_start: float, f_peak: float, f_end: float, dur_s: float) -> np.ndarray:
        bn = int(dur_s * SR)
        bt = np.arange(bn) / SR
        u = bt / max(dur_s, 1e-4)
        # Smooth organic syrinx pitch arch + slight breathy formant
        f_t = f_start + (f_peak - f_start) * np.sin(np.pi * u) ** 0.8 + (f_end - f_start) * (u ** 1.5)
        f_t *= (1.0 + 0.008 * np.sin(2.0 * np.pi * 24.0 * bt))
        ph = 2.0 * np.pi * np.cumsum(f_t) / SR
        env = (np.sin(np.pi * u) ** 1.4) * (1.0 - 0.15 * u)
        sig = (0.85 * np.sin(ph) + 0.15 * np.sin(2.0 * ph)) * env
        return fft_bandpass(sig, 1200, 4200, order=2.0)

    # Only 2 very distant, non-repeating call phrases in 18s (never mechanical!)
    for st, fs, fp, fe, d, pan, g in [
        (2.80, 2650, 3250, 2400, 0.18, -0.55, 0.14),
        (3.14, 2800, 3420, 2950, 0.14, -0.52, 0.11),
        (11.40, 2250, 2720, 2100, 0.24, 0.62, 0.12),
        (11.82, 2380, 2620, 2180, 0.19, 0.60, 0.09),
    ]:
        mix_into(buf, distant_bird_syllable(fs, fp, fe, d), st, g, pan)

    birds = convolve_reverb(buf, ir_far, wet=0.55)[:n]
    birds = fade_in_out(birds, 0.15, 0.60)
    birds = soft_limit(normalize_peak(birds, peak_db=-24.0))
    results.append(write_wav_16bit(out_dir / "AMB_BIRDS_NATURAL.wav", birds))

    # 7) AMB_VILLAGE_FAR — 20.0s seamless loop, distant muffled rural village life bed
    # No intelligible speech, soft acoustic warmth
    raw_s = 22.0
    n = int(raw_s * SR)
    t = np.arange(n) / SR
    buf = np.zeros((n, 2), dtype=np.float64)
    # Distant air + soft unintelligible murmur formants (250–900Hz)
    murmur_l = fft_bandpass(rng.standard_normal(n), 180, 780, order=2.5) * (0.07 + 0.025 * np.sin(2.0 * np.pi * t / 4.7))
    murmur_r = fft_bandpass(rng.standard_normal(n), 190, 820, order=2.5) * (0.07 + 0.025 * np.cos(2.0 * np.pi * t / 5.9))
    buf += np.column_stack([murmur_l, murmur_r])
    # Very distant wooden mallet / cart / daily activity micro-impulses (heavily low-passed)
    for st, f, pan, g in [
        (3.1, 240, -0.45, 0.06), (3.65, 255, -0.45, 0.05),
        (9.4, 310, 0.50, 0.05), (14.8, 220, -0.30, 0.06), (15.35, 230, -0.30, 0.05),
    ]:
        kn = int(0.14 * SR)
        kt = np.arange(kn) / SR
        knock = np.sin(2.0 * np.pi * f * kt) * np.exp(-kt * 28.0)
        mix_into(buf, knock, st, g, pan)
    village = make_seamless_loop(buf, crossfade_s=2.0)
    village = soft_limit(normalize_peak_rms(village, target_rms_db=-33.0, peak_ceiling_db=-16.0))
    results.append(write_wav_16bit(out_dir / "AMB_VILLAGE_FAR.wav", village))

    return results


def main() -> None:
    all_res = []
    for label, fn in [("JADE", generate_jade_sfx), ("UI", generate_ui_sfx), ("ENV", generate_environment_sfx)]:
        res = fn()
        all_res.extend(res)
        for m in res:
            name = Path(m["path"]).name
            print(f"[{label:4s}] {name:28s} | {m['duration_s']:5.2f}s | ch={m['channels']} | peak {m['peak_dbfs']:6.2f} dB | rms {m['rms_dbfs']:6.2f} dB")

    out_json = BASE_DIR / "logs" / "sfx_p0_render_metrics.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(all_res, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
