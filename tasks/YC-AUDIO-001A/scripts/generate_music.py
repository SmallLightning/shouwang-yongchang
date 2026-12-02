#!/usr/bin/env python3
"""
Generate all original music themes and variants for YC-AUDIO-001A (《守望·永昌》).
All compositions are 100% original procedural acoustic synthesis (Python + NumPy).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import numpy as np

from dsp_core import (
    SR,
    note_to_hz,
    make_ir,
    convolve_reverb,
    mix_into,
    synth_guqin,
    synth_guzheng,
    synth_pipa,
    synth_dongxiao,
    synth_strings_pad,
    synth_frame_drum,
    synth_jade_chime,
    fft_bandpass,
    fade_in_out,
    wrap_tail_for_loop,
    normalize_peak_rms,
    soft_limit,
    write_wav_16bit,
)

BASE_DIR = Path(__file__).resolve().parent.parent
MUSIC_DIR = BASE_DIR / "music"


# ---------------------------------------------------------------------------
# 1. MUS_THEME_WATER_TOWN (水乡主题) — D Major Pentatonic (宫调式), 72 BPM
# Quiet, warm, natural, lived-in, spacious (留白)
# ---------------------------------------------------------------------------

def render_water_town(loop_only: bool = False, motif_only: bool = False) -> np.ndarray:
    rng = np.random.default_rng(2026112801)
    beat = 60.0 / 72.0  # 0.8333s per beat, 4 beats = 3.3333s per bar

    if motif_only:
        total_s = 14.5
        buf = np.zeros((int(total_s * SR), 2), dtype=np.float64)
        # Signature Water Town motif: gentle rising 5th + warm pentatonic settle
        # Guqin opening pulse
        qin_notes = [
            (0.0, "D3", 3.6, 0.55, None),
            (2.0, "A3", 3.2, 0.45, None),
            (4.0, "B2", 3.6, 0.50, None),
            (6.0, "F#3", 3.0, 0.44, None),
            (8.0, "G3", 3.8, 0.52, "F#3"),
            (10.0, "A3", 3.4, 0.48, None),
            (12.0, "D3", 4.0, 0.55, None),
        ]
        for b, n, d, v, sl in qin_notes:
            clip = synth_guqin(note_to_hz(n), d * beat, v,
                               slide_from_hz=note_to_hz(sl) if sl else None, rng=rng)
            mix_into(buf, clip, b * beat, gain=0.65, pan=-0.22)

        # Dongxiao main motif
        xiao_notes = [
            (1.0, "A4", 2.4, 0.58, "F#4"),
            (3.5, "B4", 1.2, 0.52, None),
            (4.75, "A4", 1.5, 0.50, None),
            (6.5, "F#4", 2.2, 0.56, "E4"),
            (9.0, "E4", 1.6, 0.48, None),
            (10.75, "D4", 3.5, 0.54, None),
        ]
        for b, n, d, v, sl in xiao_notes:
            clip = synth_dongxiao(note_to_hz(n), d * beat, v, breathiness=0.17,
                                  slide_from_hz=note_to_hz(sl) if sl else None, rng=rng)
            mix_into(buf, clip, b * beat, gain=0.58, pan=0.14)

        ir = make_ir(rng, rt60=1.55, predelay_ms=16.0, low_cut=160, high_cut=3600)
        wet = convolve_reverb(buf, ir, wet=0.28)[:int(total_s * SR)]
        wet = fade_in_out(wet, 0.08, 1.2)
        return soft_limit(normalize_peak_rms(wet, target_rms_db=-20.5, peak_ceiling_db=-2.0))

    # Full structure: 19 bars (~63.33s for seamless loop; +tail to ~72s for preview)
    loop_bars = 19
    loop_s = loop_bars * 4.0 * beat  # 63.333s
    render_s = loop_s + 8.5
    buf = np.zeros((int(render_s * SR), 2), dtype=np.float64)

    # Section A (Bars 0–3): Spacious Guqin solo with warm breathing room
    # Section B (Bars 4–11): Dongxiao enters with lyrical water-town melody, Guzheng light water ripples
    # Section C (Bars 12–15): Soft strings warmth + Guqin/Guzheng dialogue
    # Section A' (Bars 16–18): Returning to quiet reflection & negative space (留白)

    # 1) Guqin accompaniment & bass anchors (sparse, never crowded)
    qin_pattern = [
        # Bar 0–3: quiet dock morning
        (0.0, "D3", 4.5, 0.52, None), (2.5, "A3", 3.5, 0.42, None),
        (4.0, "B2", 4.5, 0.48, None), (7.0, "F#3", 3.2, 0.40, None),
        (8.0, "G2", 4.5, 0.50, None), (10.5, "D3", 3.5, 0.42, None),
        (12.0, "A2", 4.2, 0.46, None), (14.5, "E3", 3.0, 0.38, "D3"),
        # Bar 4–7
        (16.0, "D3", 4.2, 0.54, None), (18.5, "A3", 3.2, 0.44, None),
        (20.0, "B2", 4.2, 0.50, None), (22.5, "F#3", 3.2, 0.42, None),
        (24.0, "G2", 4.2, 0.52, None), (26.5, "D3", 3.2, 0.44, None),
        (28.0, "A2", 4.2, 0.48, None), (30.5, "D3", 3.5, 0.44, None),
        # Bar 8–11
        (32.0, "D3", 4.0, 0.55, None), (34.0, "F#3", 3.0, 0.44, None),
        (36.0, "E3", 4.2, 0.50, "D3"), (38.5, "B3", 3.0, 0.42, None),
        (40.0, "G2", 4.2, 0.52, None), (42.5, "D3", 3.2, 0.44, None),
        (44.0, "A2", 4.5, 0.48, None), (46.5, "E3", 3.0, 0.40, None),
        # Bar 12–15
        (48.0, "B2", 4.5, 0.50, None), (50.5, "F#3", 3.4, 0.44, None),
        (52.0, "G2", 4.5, 0.52, None), (54.5, "D3", 3.4, 0.44, None),
        (56.0, "D3", 4.5, 0.52, None), (58.5, "A3", 3.2, 0.44, None),
        (60.0, "A2", 4.5, 0.48, None), (62.5, "E3", 3.2, 0.40, None),
        # Bar 16–18 (spacious return)
        (64.0, "D3", 5.0, 0.50, None), (67.0, "A3", 3.8, 0.38, None),
        (68.0, "G2", 4.5, 0.44, None), (71.0, "D3", 4.0, 0.40, None),
        (72.0, "A2", 4.5, 0.42, None), (74.5, "D3", 4.2, 0.44, None),
    ]
    for b, n, d, v, sl in qin_pattern:
        clip = synth_guqin(note_to_hz(n), d * beat, v,
                           slide_from_hz=note_to_hz(sl) if sl else None, rng=rng)
        mix_into(buf, clip, b * beat, gain=0.62, pan=-0.24)

    # 2) Dongxiao melody (generous pauses between phrases for ambient water & village space)
    xiao_phrases = [
        # Phrase 1 (Bars 4–7)
        (17.0, "A4", 2.2, 0.56, "F#4"),
        (19.5, "B4", 1.2, 0.50, None),
        (20.75, "A4", 1.6, 0.48, None),
        (22.5, "F#4", 2.4, 0.54, "E4"),
        (26.0, "E4", 1.5, 0.46, None),
        (27.5, "D4", 3.2, 0.52, None),
        # Phrase 2 (Bars 8–11, slightly higher gentle arch)
        (33.5, "D5", 2.2, 0.55, "B4"),
        (36.0, "B4", 1.4, 0.50, None),
        (37.5, "A4", 2.0, 0.52, None),
        (40.5, "F#4", 1.6, 0.48, None),
        (42.25, "A4", 1.4, 0.48, None),
        (44.0, "E4", 3.2, 0.48, "F#4"),
        # Phrase 3 (Bars 13–15, warm resolution)
        (52.5, "F#4", 2.0, 0.50, "E4"),
        (54.75, "A4", 1.8, 0.52, None),
        (56.75, "B4", 1.2, 0.48, None),
        (58.0, "A4", 2.2, 0.50, None),
        (60.5, "F#4", 1.6, 0.46, None),
        (62.25, "D4", 3.6, 0.50, None),
    ]
    for b, n, d, v, sl in xiao_phrases:
        clip = synth_dongxiao(note_to_hz(n), d * beat, v, breathiness=0.17,
                              slide_from_hz=note_to_hz(sl) if sl else None, rng=rng)
        mix_into(buf, clip, b * beat, gain=0.56, pan=0.15)

    # 3) Guzheng delicate water-ripple accents (very selective, never busy)
    zheng_accents = [
        (3.0, ["D4", "F#4", "A4"], 0.16, 0.34),
        (11.0, ["B3", "D4", "A4"], 0.18, 0.30),
        (24.5, ["G4", "A4", "D5"], 0.15, 0.34),
        (31.0, ["A4", "F#4", "D4"], 0.17, 0.30),
        (39.0, ["E4", "A4", "B4"], 0.16, 0.32),
        (47.0, ["D4", "F#4", "A4", "D5"], 0.14, 0.35),
        (55.5, ["G4", "B4", "D5"], 0.16, 0.32),
        (66.0, ["F#4", "A4", "D5"], 0.20, 0.28),
    ]
    for start_b, chord, step_b, vel in zheng_accents:
        for i, n in enumerate(chord):
            clip = synth_guzheng(note_to_hz(n), 3.4 * beat, vel * (0.9 + 0.08 * i), rng=rng)
            mix_into(buf, clip, (start_b + i * step_b) * beat, gain=0.42, pan=0.30 - 0.06 * i)

    # 4) Soft warm strings pad (only in middle sections for subtle warmth)
    pads = [
        (16.0, ["D3", "A3", "F#4"], 8.0, 0.16),
        (24.0, ["G3", "D4", "B3"], 8.0, 0.16),
        (32.0, ["D3", "A3", "E4"], 8.0, 0.17),
        (40.0, ["G3", "D4", "A3"], 8.0, 0.17),
        (48.0, ["B2", "F#3", "D4"], 8.0, 0.18),
        (56.0, ["D3", "A3", "F#4"], 8.5, 0.16),
    ]
    for start_b, notes, dur_b, vel in pads:
        clip = synth_strings_pad([note_to_hz(n) for n in notes], dur_b * beat, vel=vel,
                                 attack_s=1.4, release_s=1.8, rng=rng)
        mix_into(buf, clip, start_b * beat, gain=0.65, pan=0.0)

    # Warm chamber reverb (leaves plenty of clarity for dialogue)
    ir = make_ir(rng, rt60=1.65, predelay_ms=18.0, low_cut=160, high_cut=3400)
    wet = convolve_reverb(buf, ir, wet=0.28)

    if loop_only:
        loop_samples = int(round(loop_s * SR))
        looped = wrap_tail_for_loop(wet, loop_samples)
        return soft_limit(normalize_peak_rms(looped, target_rms_db=-21.0, peak_ceiling_db=-2.0))

    # Full preview version (~72s) with natural ending chord
    end_clip = synth_guqin(note_to_hz("D3"), 6.0, 0.50, rng=rng)
    end_harm = synth_guzheng(note_to_hz("A4"), 5.5, 0.28, rng=rng)
    end_buf = np.zeros((int(72.0 * SR), 2), dtype=np.float64)
    n_copy = min(wet.shape[0], end_buf.shape[0])
    end_buf[:n_copy] = wet[:n_copy]
    mix_into(end_buf, end_clip, loop_s, gain=0.55, pan=-0.20)
    mix_into(end_buf, end_harm, loop_s + 0.35, gain=0.35, pan=0.22)
    end_buf = fade_in_out(end_buf, 0.12, 2.2)
    return soft_limit(normalize_peak_rms(end_buf, target_rms_db=-20.5, peak_ceiling_db=-2.0))


# ---------------------------------------------------------------------------
# 2. MUS_THEME_WATCH (守望主题) — D Dorian / 羽调式, 68 BPM
# Core game theme: steadfast, responsibility, homeland, restrained solemnity
# Signature 5-note Watch Motif: D4 -> A4 -> G4 -> F4 -> E4 -> D4
# ---------------------------------------------------------------------------

def render_watch_theme(variant: str = "full") -> np.ndarray:
    rng = np.random.default_rng(2026112802)
    beat = 60.0 / 68.0  # 0.88235s per beat

    if variant == "motif":
        total_s = 16.0
        buf = np.zeros((int(total_s * SR), 2), dtype=np.float64)
        # Pure memorable Watch motif for chapters 1–4 variations
        qin = [
            (0.0, "D2", 4.5, 0.65, None), (2.0, "A2", 3.5, 0.52, None),
            (4.0, "Bb2", 4.0, 0.58, None), (6.0, "F3", 3.5, 0.48, None),
            (8.0, "C3", 4.0, 0.58, None), (10.0, "G3", 3.5, 0.48, None),
            (12.0, "D2", 5.5, 0.68, None), (12.0, "A2", 5.5, 0.50, None),
        ]
        for b, n, d, v, sl in qin:
            mix_into(buf, synth_guqin(note_to_hz(n), d * beat, v, rng=rng), b * beat, 0.62, -0.22)

        xiao = [
            (0.5, "D4", 1.8, 0.62, "C4"),
            (2.4, "A4", 2.4, 0.68, "G4"),
            (5.0, "G4", 1.4, 0.60, None),
            (6.5, "F4", 1.8, 0.62, None),
            (8.5, "E4", 1.6, 0.56, None),
            (10.2, "D4", 4.2, 0.64, None),
        ]
        for b, n, d, v, sl in xiao:
            mix_into(buf, synth_dongxiao(note_to_hz(n), d * beat, v, breathiness=0.15,
                                         slide_from_hz=note_to_hz(sl) if sl else None, rng=rng),
                     b * beat, 0.62, 0.10)

        pad = synth_strings_pad([note_to_hz("D3"), note_to_hz("A3")], 14.0, vel=0.22, attack_s=1.2, release_s=2.2, rng=rng)
        mix_into(buf, pad, 0.4, 0.55, 0.0)

        ir = make_ir(rng, rt60=1.8, predelay_ms=20.0, low_cut=140, high_cut=3600)
        wet = convolve_reverb(buf, ir, wet=0.30)[:int(total_s * SR)]
        wet = fade_in_out(wet, 0.08, 1.8)
        return soft_limit(normalize_peak_rms(wet, target_rms_db=-19.5, peak_ceiling_db=-1.8))

    if variant == "simple":
        total_s = 42.0
        buf = np.zeros((int(total_s * SR), 2), dtype=np.float64)
        # Calm, intimate Watch theme (guqin + dongxiao + subtle low string)
        qin = [
            (0.0, "D2", 4.5, 0.60), (2.5, "A2", 3.5, 0.46),
            (4.0, "C3", 4.2, 0.52), (6.5, "G3", 3.2, 0.44),
            (8.0, "Bb2", 4.5, 0.56), (10.5, "F3", 3.5, 0.44),
            (12.0, "A2", 4.5, 0.54), (14.5, "E3", 3.5, 0.44),
            (16.0, "D2", 4.5, 0.62), (18.5, "A2", 3.5, 0.48),
            (20.0, "F2", 4.5, 0.56), (22.5, "C3", 3.5, 0.46),
            (24.0, "G2", 4.5, 0.56), (26.5, "D3", 3.5, 0.46),
            (28.0, "A2", 4.5, 0.58), (30.5, "E3", 3.5, 0.46),
            (32.0, "D2", 5.5, 0.64), (34.5, "A2", 4.5, 0.48),
            (36.0, "Bb2", 4.5, 0.54), (38.5, "A2", 4.0, 0.48),
            (40.0, "D2", 6.5, 0.62), (40.5, "A2", 6.0, 0.46),
        ]
        for b, n, d, v in qin:
            mix_into(buf, synth_guqin(note_to_hz(n), d * beat, v, rng=rng), b * beat, 0.62, -0.20)

        xiao = [
            # Statement 1
            (1.0, "D4", 2.0, 0.58, "C4"), (3.2, "A4", 2.6, 0.64, "G4"),
            (6.0, "G4", 1.5, 0.56, None), (7.6, "F4", 2.0, 0.58, None),
            (10.0, "E4", 1.8, 0.54, None), (12.0, "D4", 3.2, 0.56, None),
            # Statement 2 (rising resolve)
            (17.0, "D4", 1.6, 0.60, None), (18.7, "F4", 1.6, 0.62, None),
            (20.5, "A4", 2.4, 0.66, "G4"), (23.2, "C5", 2.0, 0.64, "A4"),
            (25.5, "A4", 1.8, 0.60, None), (27.5, "G4", 1.6, 0.56, None),
            (29.3, "E4", 2.4, 0.56, None),
            # Quiet close
            (33.0, "D4", 2.2, 0.56, "C4"), (35.5, "A4", 2.0, 0.58, None),
            (37.8, "G4", 1.4, 0.52, None), (39.3, "F4", 1.4, 0.50, None),
            (40.8, "D4", 4.5, 0.54, None),
        ]
        for b, n, d, v, sl in xiao:
            mix_into(buf, synth_dongxiao(note_to_hz(n), d * beat, v, breathiness=0.16,
                                         slide_from_hz=note_to_hz(sl) if sl else None, rng=rng),
                     b * beat, 0.58, 0.12)

        for sb, ch, db, vel in [
            (0.0, ["D2", "A2"], 16.0, 0.18),
            (16.0, ["D3", "F3", "A3"], 16.0, 0.22),
            (32.0, ["D2", "A2", "D3"], 14.0, 0.20),
        ]:
            mix_into(buf, synth_strings_pad([note_to_hz(n) for n in ch], db * beat, vel, 1.5, 2.0, rng=rng),
                     sb * beat, 0.60, 0.0)

        ir = make_ir(rng, rt60=1.8, predelay_ms=20.0, low_cut=130, high_cut=3500)
        wet = convolve_reverb(buf, ir, wet=0.30)[:int(total_s * SR)]
        wet = fade_in_out(wet, 0.12, 2.2)
        return soft_limit(normalize_peak_rms(wet, target_rms_db=-20.0, peak_ceiling_db=-1.8))

    # Full preview (~76s):
    # Bars 0–5: Quiet contemplation (Guqin + soft low string)
    # Bars 6–11: Dongxiao introduces Watch motif (责任与记忆)
    # Bars 12–17: Pipa pulse + restrained frame drum + rising resolve (守望的坚定)
    # Bars 18–21: Restrained solemn return & legacy cadence (传承)
    total_s = 76.0
    buf = np.zeros((int(total_s * SR), 2), dtype=np.float64)

    # 1) Guqin foundation across all 21 bars (84 beats)
    bass_prog = [
        ("D2", "A2"), ("C3", "G3"), ("Bb2", "F3"), ("A2", "E3"),
        ("D2", "A2"), ("F2", "C3"), ("G2", "D3"), ("A2", "E3"),
        ("D2", "A2"), ("Bb2", "F3"), ("C3", "G3"), ("D2", "A2"),
        ("D2", "A2"), ("F2", "C3"), ("G2", "D3"), ("A2", "E3"),
        ("Bb2", "F3"), ("C3", "G3"), ("D2", "A2"), ("A2", "E3"),
        ("D2", "A2"),
    ]
    for bar_idx, (root, fifth) in enumerate(bass_prog):
        b = bar_idx * 4.0
        vel = 0.56 if bar_idx < 6 else (0.64 if bar_idx < 12 else (0.72 if bar_idx < 18 else 0.58))
        mix_into(buf, synth_guqin(note_to_hz(root), 4.6 * beat, vel, rng=rng), b * beat, 0.62, -0.24)
        mix_into(buf, synth_guqin(note_to_hz(fifth), 3.4 * beat, vel * 0.78, rng=rng), (b + 2.0) * beat, 0.54, -0.18)

    # 2) Dongxiao melodic arc
    xiao_full = [
        # Bars 4–7: First quiet statement of Watch motif
        (16.5, "D4", 2.0, 0.58, "C4"), (18.8, "A4", 2.6, 0.64, "G4"),
        (21.6, "G4", 1.5, 0.58, None), (23.2, "F4", 2.0, 0.60, None),
        (25.5, "E4", 1.8, 0.56, None), (27.5, "D4", 3.2, 0.60, None),
        # Bars 8–11: Expanding horizon
        (32.5, "D4", 1.6, 0.62, None), (34.2, "F4", 1.6, 0.64, None),
        (36.0, "A4", 2.4, 0.68, "G4"), (38.6, "C5", 2.2, 0.68, "A4"),
        (41.0, "A4", 2.0, 0.64, None), (43.2, "G4", 1.6, 0.60, None),
        (45.0, "A4", 2.6, 0.62, None),
        # Bars 12–17: Steadfast climax (restrained, noble, never melodramatic)
        (48.5, "D5", 2.2, 0.72, "C5"), (51.0, "C5", 1.5, 0.68, None),
        (52.6, "A4", 2.2, 0.70, None), (55.0, "G4", 1.6, 0.66, None),
        (56.8, "F4", 1.8, 0.66, None), (58.8, "G4", 1.6, 0.66, None),
        (60.6, "A4", 3.0, 0.72, "G4"),
        (64.5, "Bb4", 1.8, 0.68, "A4"), (66.5, "A4", 1.8, 0.66, None),
        (68.5, "G4", 1.6, 0.62, None), (70.2, "F4", 1.6, 0.60, None),
        (72.0, "E4", 2.2, 0.58, None),
        # Bars 19–20: Final quiet legacy echo
        (76.0, "D4", 2.0, 0.56, "C4"), (78.2, "A4", 2.2, 0.58, None),
        (80.6, "D4", 4.5, 0.55, None),
    ]
    for b, n, d, v, sl in xiao_full:
        mix_into(buf, synth_dongxiao(note_to_hz(n), d * beat, v, breathiness=0.15,
                                     slide_from_hz=note_to_hz(sl) if sl else None, rng=rng),
                 b * beat, 0.62, 0.10)

    # 3) Pipa rhythmic resolve in Bars 12–17 (beats 48–72)
    pipa_rhythm = [
        (0.0, "D4", 0.55), (1.0, "A3", 0.45), (1.5, "D4", 0.50), (2.5, "F4", 0.48), (3.0, "A3", 0.42),
    ]
    for bar_idx in range(12, 18):
        b0 = bar_idx * 4.0
        for off, n, v in pipa_rhythm:
            mix_into(buf, synth_pipa(note_to_hz(n), 0.75 * beat, v, rng=rng),
                     (b0 + off) * beat, 0.44, 0.28)

    # 4) Restrained frame drum pulse in Bars 12–17 (quiet heartbeat, not war bombast)
    for bar_idx in range(12, 18):
        b0 = bar_idx * 4.0
        mix_into(buf, synth_frame_drum(0.85, 68.0, 0.52, rng=rng), b0 * beat, 0.48, -0.08)
        mix_into(buf, synth_frame_drum(0.65, 74.0, 0.32, rng=rng), (b0 + 2.5) * beat, 0.36, 0.08)

    # 5) Strings warmth (gradually building, then receding)
    str_sections = [
        (0.0, ["D2", "A2"], 16.0, 0.14),
        (16.0, ["D3", "A3"], 16.0, 0.20),
        (32.0, ["D3", "F3", "A3"], 16.0, 0.25),
        (48.0, ["D2", "D3", "F3", "A3"], 16.0, 0.32),
        (64.0, ["Bb2", "F3", "A3"], 8.0, 0.26),
        (72.0, ["D2", "A2", "D3"], 12.0, 0.18),
    ]
    for sb, ch, db, vel in str_sections:
        mix_into(buf, synth_strings_pad([note_to_hz(n) for n in ch], db * beat, vel, 1.6, 2.2, rng=rng),
                 sb * beat, 0.62, 0.0)

    ir = make_ir(rng, rt60=1.85, predelay_ms=22.0, low_cut=130, high_cut=3600)
    wet = convolve_reverb(buf, ir, wet=0.30)[:int(total_s * SR)]
    wet = fade_in_out(wet, 0.12, 2.5)
    return soft_limit(normalize_peak_rms(wet, target_rms_db=-19.5, peak_ceiling_db=-1.8))


# ---------------------------------------------------------------------------
# 3. MUS_THEME_JADE (残时玉主题) — Time, destiny, crystal clarity, restraint
# Derived from Watch intervals (D-A-E-F) rendered in jade chimes & reverse space
# ---------------------------------------------------------------------------

def render_jade_theme(variant: str = "full") -> np.ndarray:
    rng = np.random.default_rng(2026112803)
    # Crystalline shimmer IR (longer, airy, distinct from wooden hall)
    ir = make_ir(rng, rt60=2.3, predelay_ms=28.0, low_cut=240, high_cut=6800, early_density=16)

    if variant == "motif":
        # 7.5s signature jade motif
        total_s = 7.5
        buf = np.zeros((int(total_s * SR), 2), dtype=np.float64)
        # Soft sub-warmth
        t = np.arange(int(total_s * SR)) / SR
        sub = np.sin(2.0 * np.pi * note_to_hz("D2") * t) * np.sin(np.pi * t / total_s) ** 1.5 * 0.14
        buf += np.column_stack([sub, sub])

        # Sparse jade motif notes (Watch interval echo: D5 -> A5 -> E5 -> F5)
        notes = [
            (0.25, "D5", 4.2, 0.62, -0.22, False),
            (1.65, "A5", 4.0, 0.56, 0.25, False),
            (3.10, "E5", 3.8, 0.52, -0.15, False),
            (4.30, "F5", 3.0, 0.45, 0.18, True),  # subtle reverse-swell shimmer
        ]
        for st, n, d, v, pan, rev in notes:
            c = synth_jade_chime(note_to_hz(n), d, v, shimmer=0.45, reverse_swell=rev, rng=rng)
            mix_into(buf, c, st, 0.68, pan)

        wet = convolve_reverb(buf, ir, wet=0.38)[:int(total_s * SR)]
        wet = fade_in_out(wet, 0.08, 1.2)
        return soft_limit(normalize_peak_rms(wet, target_rms_db=-21.0, peak_ceiling_db=-2.0))

    if variant == "charge":
        # 9.0s energy gathering segment
        total_s = 9.0
        buf = np.zeros((int(total_s * SR), 2), dtype=np.float64)
        t = np.arange(int(total_s * SR)) / SR
        # Rising warm low harmonic swell (NOT sci-fi synth)
        f_low = note_to_hz("D2") * (1.0 + 0.06 * (t / total_s) ** 2)
        ph = 2.0 * np.pi * np.cumsum(f_low) / SR
        swell = (0.75 * np.sin(ph) + 0.25 * np.sin(2.0 * ph)) * ((t / total_s) ** 1.6) * 0.26
        buf += np.column_stack([swell, swell])

        # Reverse-envelope jade crystals converging faster toward end
        chime_events = [
            (0.4, "D5", 3.2, 0.35, -0.35),
            (1.8, "A5", 2.8, 0.42, 0.32),
            (3.0, "E5", 2.6, 0.48, -0.25),
            (4.1, "A5", 2.4, 0.54, 0.22),
            (5.1, "D6", 2.2, 0.58, -0.18),
            (5.9, "E6", 2.0, 0.62, 0.15),
            (6.6, "A5", 1.8, 0.66, 0.0),
        ]
        for st, n, d, v, pan in chime_events:
            c = synth_jade_chime(note_to_hz(n), d, v, shimmer=0.55, reverse_swell=True, rng=rng)
            mix_into(buf, c, st, 0.65, pan)

        wet = convolve_reverb(buf, ir, wet=0.40)[:int(total_s * SR)]
        wet = fade_in_out(wet, 0.25, 0.35)
        return soft_limit(normalize_peak_rms(wet, target_rms_db=-19.5, peak_ceiling_db=-1.8))

    if variant == "release":
        # 8.0s rewind release segment: brief vacuum pull -> crystal bloom -> airy flow
        total_s = 8.0
        buf = np.zeros((int(total_s * SR), 2), dtype=np.float64)
        # 0.0–1.2s reverse inhale
        inhale = synth_jade_chime(note_to_hz("D5"), 1.25, 0.65, shimmer=0.6, reverse_swell=True, rng=rng)
        mix_into(buf, inhale, 0.0, 0.72, 0.0)
        # 1.25s release bloom (deep jade gong-like fundamental + crystalline crown)
        t_rel = np.arange(int(6.5 * SR)) / SR
        bloom_low = np.sin(2.0 * np.pi * note_to_hz("D2") * t_rel) * np.exp(-t_rel * 0.75) * 0.38
        mix_into(buf, bloom_low, 1.25, 0.85, 0.0)
        for n, pan, v, off in [("D5", -0.25, 0.65, 1.25), ("A5", 0.25, 0.60, 1.32),
                               ("E6", -0.12, 0.45, 1.45), ("F5", 0.18, 0.50, 2.20)]:
            c = synth_jade_chime(note_to_hz(n), 5.5, v, shimmer=0.55, reverse_swell=False, rng=rng)
            mix_into(buf, c, off, 0.65, pan)

        wet = convolve_reverb(buf, ir, wet=0.42)[:int(total_s * SR)]
        wet = fade_in_out(wet, 0.05, 1.4)
        return soft_limit(normalize_peak_rms(wet, target_rms_db=-19.5, peak_ceiling_db=-1.8))

    if variant == "tail":
        # 10.0s post-rewind settling resonance tail
        total_s = 10.0
        buf = np.zeros((int(total_s * SR), 2), dtype=np.float64)
        for st, n, d, v, pan in [
            (0.0, "A5", 7.5, 0.46, 0.18),
            (0.4, "D5", 8.0, 0.52, -0.18),
            (2.8, "E5", 6.0, 0.32, 0.10),
        ]:
            c = synth_jade_chime(note_to_hz(n), d, v, shimmer=0.35, reverse_swell=False, rng=rng)
            mix_into(buf, c, st, 0.65, pan)
        wet = convolve_reverb(buf, ir, wet=0.45)[:int(total_s * SR)]
        wet = fade_in_out(wet, 0.05, 2.4)
        return soft_limit(normalize_peak_rms(wet, target_rms_db=-24.0, peak_ceiling_db=-3.0))

    # Full 56s Jade Theme preview
    total_s = 56.0
    buf = np.zeros((int(total_s * SR), 2), dtype=np.float64)
    t = np.arange(int(total_s * SR)) / SR

    # Soft breathing sub-drone (D2 -> A2)
    drone_env = np.sin(np.pi * t / total_s) ** 0.7 * (0.75 + 0.25 * np.sin(2.0 * np.pi * t / 14.0))
    drone_l = (0.72 * np.sin(2.0 * np.pi * note_to_hz("D2") * t)
               + 0.24 * np.sin(2.0 * np.pi * note_to_hz("A2") * t + 0.4)) * drone_env * 0.16
    drone_r = (0.72 * np.sin(2.0 * np.pi * note_to_hz("D2") * t + 0.15)
               + 0.24 * np.sin(2.0 * np.pi * note_to_hz("A2") * t + 1.1)) * drone_env * 0.16
    buf += np.column_stack([drone_l, drone_r])

    # Sparse crystalline phrases + occasional reverse-swell time echoes + distant guqin harmonics
    events = [
        (1.0, "D5", 5.5, 0.55, -0.25, False),
        (3.8, "A5", 5.0, 0.50, 0.28, False),
        (7.2, "E5", 4.8, 0.46, -0.18, False),
        (10.5, "F5", 4.5, 0.44, 0.20, True),
        (15.2, "D5", 5.5, 0.58, -0.22, False),
        (17.8, "A5", 5.2, 0.54, 0.24, False),
        (20.6, "G5", 4.5, 0.48, -0.15, False),
        (23.0, "F5", 5.0, 0.50, 0.15, False),
        (26.2, "E5", 4.8, 0.48, -0.28, True),
        (31.0, "D6", 5.0, 0.44, 0.30, False),
        (33.5, "A5", 5.5, 0.56, -0.20, False),
        (36.8, "E5", 5.0, 0.50, 0.22, False),
        (40.2, "D5", 6.0, 0.56, -0.12, True),
        (46.0, "A5", 6.0, 0.48, 0.18, False),
        (48.5, "D5", 7.0, 0.50, -0.15, False),
    ]
    for st, n, d, v, pan, rev in events:
        c = synth_jade_chime(note_to_hz(n), d, v, shimmer=0.48, reverse_swell=rev, rng=rng)
        mix_into(buf, c, st, 0.65, pan)

    # Very sparse distant guqin overtone anchors (connecting jade to human memory)
    for st, n in [(14.8, "D3"), (25.5, "A3"), (39.5, "D3")]:
        q = synth_guqin(note_to_hz(n), 5.5, 0.36, rng=rng)
        mix_into(buf, q, st, 0.42, -0.10)

    # Airy distant wind shimmer
    air = fft_bandpass(rng.standard_normal(int(total_s * SR)), 1200, 3800, order=2.0) * 0.008 * drone_env
    buf += np.column_stack([air, np.roll(air, 420)])

    wet = convolve_reverb(buf, ir, wet=0.40)[:int(total_s * SR)]
    wet = fade_in_out(wet, 0.35, 3.0)
    return soft_limit(normalize_peak_rms(wet, target_rms_db=-21.0, peak_ceiling_db=-2.0))


# ---------------------------------------------------------------------------
# 4. P1 Drafts: MUS_THEME_WANG (王氏主题初稿) & MUS_THEME_BATTLE (战场主题初稿)
# ---------------------------------------------------------------------------

def render_wang_draft() -> np.ndarray:
    """Steady, dignified, orderly clan heritage theme (NO imperial/palace clichés)."""
    rng = np.random.default_rng(2026112804)
    beat = 60.0 / 64.0  # 0.9375s, dignified walking pace
    total_s = 48.0
    buf = np.zeros((int(total_s * SR), 2), dtype=np.float64)

    # Orderly guqin bass + midrange cadence (A minor / 商-羽 dignified feel)
    prog = [
        ("A2", "E3", "A3"), ("F2", "C3", "A3"), ("G2", "D3", "B3"), ("E2", "B2", "G3"),
        ("A2", "E3", "C4"), ("D2", "A2", "F3"), ("E2", "B2", "E3"), ("A2", "E3", "A3"),
        ("F2", "C3", "A3"), ("G2", "D3", "B3"), ("A2", "E3", "A3"), ("A2", "E3", "A3"),
    ]
    for i, (r, f, t3) in enumerate(prog):
        b = i * 4.0
        mix_into(buf, synth_guqin(note_to_hz(r), 4.4 * beat, 0.62, rng=rng), b * beat, 0.62, -0.22)
        mix_into(buf, synth_guqin(note_to_hz(f), 3.2 * beat, 0.48, rng=rng), (b + 1.5) * beat, 0.54, -0.10)
        mix_into(buf, synth_guqin(note_to_hz(t3), 3.0 * beat, 0.44, rng=rng), (b + 3.0) * beat, 0.50, 0.08)

    # Measured Dongxiao melody (deliberate, reflective, clan counsel)
    xiao = [
        (4.5, "E4", 2.2, 0.56, "D4"), (7.0, "A4", 2.4, 0.60, "G4"),
        (9.8, "G4", 1.8, 0.54, None), (12.0, "E4", 2.8, 0.54, None),
        (16.5, "C5", 2.2, 0.60, "A4"), (19.0, "A4", 1.8, 0.56, None),
        (21.0, "G4", 2.0, 0.56, None), (23.2, "E4", 2.4, 0.54, None),
        (28.5, "D4", 1.8, 0.54, None), (30.5, "E4", 2.0, 0.56, None),
        (32.8, "A4", 2.6, 0.60, "G4"), (36.0, "G4", 1.6, 0.54, None),
        (38.0, "E4", 2.0, 0.52, None), (40.5, "A4", 4.2, 0.56, None),
    ]
    for b, n, d, v, sl in xiao:
        mix_into(buf, synth_dongxiao(note_to_hz(n), d * beat, v, breathiness=0.14,
                                     slide_from_hz=note_to_hz(sl) if sl else None, rng=rng),
                 b * beat, 0.58, 0.12)

    # Low warm strings grounding (ancestral hall stillness)
    for sb, ch, db in [(0.0, ["A2", "E3"], 16.0), (16.0, ["F2", "C3", "A3"], 16.0), (32.0, ["A2", "E3", "A3"], 16.0)]:
        mix_into(buf, synth_strings_pad([note_to_hz(n) for n in ch], db * beat, 0.20, 1.5, 2.0, rng=rng),
                 sb * beat, 0.60, 0.0)

    ir = make_ir(rng, rt60=1.4, predelay_ms=14.0, low_cut=150, high_cut=3200)
    wet = convolve_reverb(buf, ir, wet=0.25)[:int(total_s * SR)]
    wet = fade_in_out(wet, 0.12, 2.2)
    return soft_limit(normalize_peak_rms(wet, target_rms_db=-20.5, peak_ceiling_db=-2.0))


def render_battle_draft() -> np.ndarray:
    """Tense, escalating battle theme draft with Watch motif fragments (combat system pending)."""
    rng = np.random.default_rng(2026112805)
    beat = 60.0 / 108.0  # 0.5556s, tense urgent pulse
    total_s = 48.0
    buf = np.zeros((int(total_s * SR), 2), dtype=np.float64)

    bars = 21  # ~46.7s
    # Escalating tension across 3 intensity tiers (bars 0-6, 7-13, 14-20)
    for bar in range(bars):
        b0 = bar * 4.0
        tier = 0 if bar < 7 else (1 if bar < 14 else 2)
        # War drum pulse
        drum_vel = 0.52 + 0.14 * tier
        mix_into(buf, synth_frame_drum(0.75, 64.0, drum_vel, rng=rng), b0 * beat, 0.62, -0.06)
        mix_into(buf, synth_frame_drum(0.50, 76.0, drum_vel * 0.72, rng=rng), (b0 + 1.5) * beat, 0.50, 0.10)
        if tier >= 1:
            mix_into(buf, synth_frame_drum(0.55, 68.0, drum_vel * 0.85, rng=rng), (b0 + 2.5) * beat, 0.55, -0.10)
        if tier >= 2:
            mix_into(buf, synth_frame_drum(0.40, 82.0, drum_vel * 0.68, rng=rng), (b0 + 3.5) * beat, 0.48, 0.12)

        # Pipa tense ostinato (D minor)
        ost_notes = ["D4", "A3", "D4", "F4", "E4", "D4", "C4", "A3"]
        if tier >= 1:
            for k, n in enumerate(ost_notes):
                vel = (0.44 + 0.12 * tier) * (1.0 if k % 2 == 0 else 0.78)
                mix_into(buf, synth_pipa(note_to_hz(n), 0.48 * beat, vel, rng=rng),
                         (b0 + k * 0.5) * beat, 0.48, 0.25 if k % 2 == 0 else -0.20)
        else:
            for k in (0, 3, 5):
                mix_into(buf, synth_pipa(note_to_hz(ost_notes[k]), 0.65 * beat, 0.44, rng=rng),
                         (b0 + k * 0.5) * beat, 0.45, 0.22)

    # Low urgent strings tension bed
    for sb, ch, db, vel in [
        (0.0, ["D2", "A2"], 28.0, 0.24),
        (28.0, ["D2", "F2", "A2"], 28.0, 0.30),
        (56.0, ["D2", "A2", "D3", "F3"], 28.0, 0.36),
    ]:
        mix_into(buf, synth_strings_pad([note_to_hz(n) for n in ch], db * beat, vel, 0.9, 1.2, rng=rng),
                 sb * beat, 0.65, 0.0)

    # Watch motif fragments piercing through the tension (Bars 7–19)
    xiao_calls = [
        (28.0, "D5", 2.0, 0.68, "C5"), (30.2, "A4", 2.4, 0.70, None),
        (33.0, "G4", 1.5, 0.64, None), (34.8, "F4", 2.0, 0.66, None),
        (44.0, "D5", 1.8, 0.72, None), (46.0, "F5", 2.0, 0.74, "D5"),
        (48.2, "E5", 1.8, 0.70, None), (50.2, "D5", 2.6, 0.72, None),
        (60.0, "D5", 1.8, 0.76, "C5"), (62.0, "A4", 2.2, 0.76, None),
        (64.5, "Bb4", 1.8, 0.74, None), (66.5, "A4", 2.0, 0.74, None),
        (68.8, "G4", 1.6, 0.70, None), (70.5, "D5", 3.5, 0.76, None),
    ]
    for b, n, d, v, sl in xiao_calls:
        mix_into(buf, synth_dongxiao(note_to_hz(n), d * beat, v, breathiness=0.14,
                                     slide_from_hz=note_to_hz(sl) if sl else None, rng=rng),
                 b * beat, 0.60, -0.05)

    ir = make_ir(rng, rt60=1.25, predelay_ms=14.0, low_cut=140, high_cut=4000)
    wet = convolve_reverb(buf, ir, wet=0.22)[:int(total_s * SR)]
    wet = fade_in_out(wet, 0.08, 1.6)
    return soft_limit(normalize_peak_rms(wet, target_rms_db=-17.5, peak_ceiling_db=-1.5))


def main() -> None:
    MUSIC_DIR.mkdir(parents=True, exist_ok=True)
    jobs = [
        ("MUS_THEME_WATER_TOWN.wav", lambda: render_water_town(False, False)),
        ("MUS_THEME_WATER_TOWN_loop.wav", lambda: render_water_town(True, False)),
        ("MUS_THEME_WATER_TOWN_motif.wav", lambda: render_water_town(False, True)),
        ("MUS_THEME_WATCH.wav", lambda: render_watch_theme("full")),
        ("MUS_THEME_WATCH_simple.wav", lambda: render_watch_theme("simple")),
        ("MUS_THEME_WATCH_motif.wav", lambda: render_watch_theme("motif")),
        ("MUS_THEME_JADE.wav", lambda: render_jade_theme("full")),
        ("MUS_THEME_JADE_motif.wav", lambda: render_jade_theme("motif")),
        ("MUS_THEME_JADE_charge.wav", lambda: render_jade_theme("charge")),
        ("MUS_THEME_JADE_release.wav", lambda: render_jade_theme("release")),
        ("MUS_THEME_JADE_tail.wav", lambda: render_jade_theme("tail")),
        ("MUS_THEME_WANG_draft.wav", render_wang_draft),
        ("MUS_THEME_BATTLE_draft.wav", render_battle_draft),
    ]
    results = []
    for fname, fn in jobs:
        audio = fn()
        meta = write_wav_16bit(MUSIC_DIR / fname, audio)
        results.append(meta)
        print(f"[MUSIC] {fname:34s} | {meta['duration_s']:6.2f}s | peak {meta['peak_dbfs']:6.2f} dB | rms {meta['rms_dbfs']:6.2f} dB | clip {meta['clipped_samples']}")

    out_json = BASE_DIR / "logs" / "music_render_metrics.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
