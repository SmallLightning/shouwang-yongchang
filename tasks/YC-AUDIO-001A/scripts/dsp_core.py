#!/usr/bin/env python3
"""
Core DSP & Physical Modeling Synthesis Library for YC-AUDIO-001A (《守望·永昌》).
Uses Python 3.12 + NumPy only. Deterministic, 48 kHz 16-bit PCM WAV output.
"""

from __future__ import annotations

import math
import wave
from pathlib import Path
import numpy as np

SR = 48000


def db_to_lin(db: float) -> float:
    return 10.0 ** (db / 20.0)


def lin_to_db(lin: float) -> float:
    return 20.0 * math.log10(max(lin, 1e-12))


def midi_to_hz(midi: float) -> float:
    return 440.0 * (2.0 ** ((midi - 69.0) / 12.0))


def note_to_hz(name: str) -> float:
    """Convert note name like 'D4', 'F#3', 'Bb4' to Hz."""
    notes = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    p = name[0].upper()
    idx = 1
    acc = 0
    if idx < len(name) and name[idx] in "#b":
        acc = 1 if name[idx] == "#" else -1
        idx += 1
    octave = int(name[idx:])
    midi = (octave + 1) * 12 + notes[p] + acc
    return midi_to_hz(midi)


# ---------------------------------------------------------------------------
# Basic Filters (Vectorized FFT & IIR)
# ---------------------------------------------------------------------------

def fft_bandpass(x: np.ndarray, low_hz: float | None = None, high_hz: float | None = None,
                 order: float = 2.0, sr: int = SR) -> np.ndarray:
    """Smooth zero-phase Butterworth-like frequency-domain filter."""
    n = len(x)
    if n == 0:
        return x.copy()
    nfft = 1 << (n - 1).bit_length()
    freqs = np.fft.rfftfreq(nfft, 1.0 / sr)
    spec = np.fft.rfft(x, nfft)
    gain = np.ones_like(freqs)
    if low_hz is not None and low_hz > 0:
        gain *= 1.0 / np.sqrt(1.0 + (low_hz / np.maximum(freqs, 1e-6)) ** (2.0 * order))
        gain[0] = 0.0
    if high_hz is not None and high_hz > 0:
        gain *= 1.0 / np.sqrt(1.0 + (freqs / high_hz) ** (2.0 * order))
    out = np.fft.irfft(spec * gain, nfft)[:n]
    return out


def remove_dc(x: np.ndarray) -> np.ndarray:
    if x.ndim == 1:
        return x - np.mean(x)
    return x - np.mean(x, axis=0, keepdims=True)


def biquad_resonator(x: np.ndarray, freq_hz: float, q: float, sr: int = SR) -> np.ndarray:
    """Apply a resonant bandpass filter via FFT transfer function for speed & stability."""
    n = len(x)
    nfft = 1 << (n - 1).bit_length()
    freqs = np.fft.rfftfreq(nfft, 1.0 / sr)
    spec = np.fft.rfft(x, nfft)
    w = freqs / max(freq_hz, 1.0)
    # 2nd order resonant bandpass response
    denom = np.sqrt((1.0 - w * w) ** 2 + (w / max(q, 0.1)) ** 2)
    h = (w / max(q, 0.1)) / np.maximum(denom, 1e-9)
    return np.fft.irfft(spec * h, nfft)[:n]


def soft_limit(x: np.ndarray, ceiling_db: float = -1.5) -> np.ndarray:
    """Transparent tanh soft limiter."""
    ceil = db_to_lin(ceiling_db)
    peak = float(np.max(np.abs(x)))
    if peak <= ceil:
        return x
    # Gentle knee compression above 0.85 * ceil
    norm = x / ceil
    out = np.tanh(norm * 0.95) / math.tanh(0.95)
    out_peak = float(np.max(np.abs(out)))
    if out_peak > 1.0:
        out /= out_peak
    return out * ceil


def normalize_peak_rms(x: np.ndarray, target_rms_db: float = -20.0,
                       peak_ceiling_db: float = -1.5) -> np.ndarray:
    """Scale to target RMS while respecting peak ceiling."""
    x = remove_dc(x)
    rms = float(np.sqrt(np.mean(x ** 2)))
    if rms < 1e-12:
        return x
    gain = db_to_lin(target_rms_db) / rms
    y = x * gain
    peak = float(np.max(np.abs(y)))
    ceil = db_to_lin(peak_ceiling_db)
    if peak > ceil:
        y = y * (ceil / peak)
    return y


def normalize_peak(x: np.ndarray, peak_db: float = -3.0) -> np.ndarray:
    x = remove_dc(x)
    peak = float(np.max(np.abs(x)))
    if peak < 1e-12:
        return x
    return x * (db_to_lin(peak_db) / peak)


def fade_in_out(x: np.ndarray, fade_in_s: float = 0.01, fade_out_s: float = 0.02,
                sr: int = SR) -> np.ndarray:
    y = x.copy()
    n = y.shape[0]
    fi = min(int(fade_in_s * sr), n // 2)
    fo = min(int(fade_out_s * sr), n // 2)
    if fi > 0:
        ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, fi)))
        if y.ndim == 2:
            y[:fi] *= ramp[:, None]
        else:
            y[:fi] *= ramp
    if fo > 0:
        ramp = 0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, fo)))
        if y.ndim == 2:
            y[-fo:] *= ramp[:, None]
        else:
            y[-fo:] *= ramp
    return y


def make_seamless_loop(x: np.ndarray, crossfade_s: float = 1.5, sr: int = SR) -> np.ndarray:
    """Create a seamless loop by wrapping and crossfading the tail into the head."""
    cf = min(int(crossfade_s * sr), x.shape[0] // 4)
    if cf <= 0:
        return x.copy()
    body_len = x.shape[0] - cf
    out = x[:body_len].copy()
    tail = x[body_len:]
    t = np.linspace(0.0, 1.0, cf)
    fade_in = np.sin(0.5 * np.pi * t)
    fade_out = np.cos(0.5 * np.pi * t)
    if x.ndim == 2:
        out[:cf] = out[:cf] * fade_in[:, None] + tail * fade_out[:, None]
    else:
        out[:cf] = out[:cf] * fade_in + tail * fade_out
    return out


def wrap_tail_for_loop(x: np.ndarray, loop_samples: int) -> np.ndarray:
    """Fold audio beyond loop_samples back onto the beginning for exact musical loop."""
    if x.shape[0] <= loop_samples:
        pad_shape = (loop_samples,) if x.ndim == 1 else (loop_samples, x.shape[1])
        out = np.zeros(pad_shape, dtype=np.float64)
        out[:x.shape[0]] = x
        return out
    out = x[:loop_samples].copy()
    tail = x[loop_samples:]
    # Wrap tail chunks modulo loop_samples
    pos = 0
    while pos < tail.shape[0]:
        chunk = min(loop_samples, tail.shape[0] - pos)
        out[:chunk] += tail[pos:pos + chunk]
        pos += chunk
    return out


# ---------------------------------------------------------------------------
# Tailored Convolution Reverbs (Distinct Spaces per Asset Category!)
# ---------------------------------------------------------------------------

def make_ir(rng: np.random.Generator, rt60: float, predelay_ms: float = 12.0,
            low_cut: float = 180.0, high_cut: float = 4200.0,
            early_density: int = 12, stereo: bool = True, sr: int = SR) -> np.ndarray:
    """Synthesize a smooth acoustic impulse response with early reflections + diffuse tail."""
    n = int((rt60 + predelay_ms / 1000.0 + 0.1) * sr)
    channels = 2 if stereo else 1
    ir = np.zeros((n, channels), dtype=np.float64)
    pd = int(predelay_ms * sr / 1000.0)
    t = np.arange(n) / sr

    for ch in range(channels):
        noise = rng.standard_normal(n)
        # Early reflections
        er = np.zeros(n)
        for k in range(early_density):
            tap_t = (predelay_ms + 6.0 + k * (48.0 / early_density) + rng.uniform(-2.0, 2.5)) / 1000.0
            idx = int(tap_t * sr)
            if 0 <= idx < n:
                er[idx] += (0.7 ** (k * 0.45)) * rng.choice([-1.0, 1.0]) * rng.uniform(0.6, 1.0)
        # Diffuse tail with frequency-dependent decay (brighter early, darker late)
        decay_fast = np.exp(-6.91 * np.maximum(t - predelay_ms / 1000.0, 0.0) / max(rt60 * 0.55, 0.05))
        decay_slow = np.exp(-6.91 * np.maximum(t - predelay_ms / 1000.0, 0.0) / max(rt60, 0.05))
        decay_fast[:pd] = 0.0
        decay_slow[:pd] = 0.0
        bright = fft_bandpass(noise, low_cut, high_cut, order=1.5, sr=sr) * decay_fast
        warm = fft_bandpass(noise, low_cut * 0.8, high_cut * 0.45, order=1.5, sr=sr) * decay_slow
        ch_ir = er * 0.35 + (bright * 0.45 + warm * 0.55) * 0.18
        ir[:, ch] = ch_ir

    norm = np.sqrt(np.mean(np.sum(ir ** 2, axis=0))) + 1e-12
    ir /= norm
    return ir if stereo else ir[:, 0]


def convolve_reverb(x: np.ndarray, ir: np.ndarray, wet: float = 0.25) -> np.ndarray:
    """Fast FFT convolution reverb supporting mono or stereo input."""
    if x.ndim == 1 and ir.ndim == 1:
        n_out = len(x) + len(ir) - 1
        nfft = 1 << (n_out - 1).bit_length()
        wet_sig = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[:n_out]
        dry = np.pad(x, (0, n_out - len(x)))
        return dry * (1.0 - wet * 0.35) + wet_sig * wet
    # Ensure stereo
    if x.ndim == 1:
        x_st = np.column_stack([x, x])
    else:
        x_st = x
    if ir.ndim == 1:
        ir_st = np.column_stack([ir, ir])
    else:
        ir_st = ir
    n_out = x_st.shape[0] + ir_st.shape[0] - 1
    nfft = 1 << (n_out - 1).bit_length()
    out = np.zeros((n_out, 2), dtype=np.float64)
    for ch in range(2):
        wet_sig = np.fft.irfft(
            np.fft.rfft(x_st[:, ch], nfft) * np.fft.rfft(ir_st[:, ch], nfft), nfft
        )[:n_out]
        dry = np.pad(x_st[:, ch], (0, n_out - x_st.shape[0]))
        out[:, ch] = dry * (1.0 - wet * 0.30) + wet_sig * wet
    return out


# ---------------------------------------------------------------------------
# Stereo Placement
# ---------------------------------------------------------------------------

def pan_mono(x: np.ndarray, pan: float = 0.0) -> np.ndarray:
    """Equal-power pan (-1 left to +1 right)."""
    pan = max(-1.0, min(1.0, pan))
    angle = (pan + 1.0) * 0.25 * math.pi
    return np.column_stack([x * math.cos(angle), x * math.sin(angle)])


def mix_into(buf: np.ndarray, clip: np.ndarray, start_s: float, gain: float = 1.0,
             pan: float | None = None, sr: int = SR) -> None:
    """Add clip (mono or stereo) into buf (mono or stereo) at start_s."""
    idx = int(round(start_s * sr))
    if idx >= buf.shape[0]:
        return
    if buf.ndim == 2 and clip.ndim == 1:
        clip = pan_mono(clip, 0.0 if pan is None else pan)
    elif buf.ndim == 2 and clip.ndim == 2 and pan is not None:
        # Subtle balance shift
        l_g = math.cos((pan + 1.0) * 0.25 * math.pi) * math.sqrt(2)
        r_g = math.sin((pan + 1.0) * 0.25 * math.pi) * math.sqrt(2)
        clip = np.column_stack([clip[:, 0] * l_g, clip[:, 1] * r_g])

    start_clip = 0
    if idx < 0:
        start_clip = -idx
        idx = 0
    end_idx = min(buf.shape[0], idx + clip.shape[0] - start_clip)
    length = end_idx - idx
    if length <= 0:
        return
    buf[idx:end_idx] += clip[start_clip:start_clip + length] * gain


# ---------------------------------------------------------------------------
# Acoustic Chinese Traditional Instruments (Physical & Spectral Modeling)
# ---------------------------------------------------------------------------

def synth_guqin(freq_hz: float, dur_s: float, vel: float = 0.8,
                slide_from_hz: float | None = None, slide_s: float = 0.14,
                vibrato_depth: float = 0.004, rng: np.random.Generator | None = None,
                sr: int = SR) -> np.ndarray:
    """
    Warm silk-string Guqin (古琴) physical-spectral model:
    - Soft finger-flesh pluck transient + subtle string-board glide
    - Rich low-mid wooden cavity formants (220Hz, 480Hz, 950Hz)
    - Silk-string harmonic decay (higher partials decay faster)
    - Optional expressive pitch slide (吟/滑音)
    """
    if rng is None:
        rng = np.random.default_rng(101)
    n = int(dur_s * sr)
    t = np.arange(n) / sr

    # Instantaneous frequency trajectory (with optional slide & gentle vibrato)
    f_t = np.full(n, freq_hz, dtype=np.float64)
    if slide_from_hz is not None and slide_s > 0:
        sn = min(int(slide_s * sr), n)
        u = np.linspace(0.0, 1.0, sn)
        # Smooth cubic ease-out slide
        ease = 1.0 - (1.0 - u) ** 3
        f_t[:sn] = slide_from_hz + (freq_hz - slide_from_hz) * ease
    # Gentle delayed vibrato (吟)
    vib_env = np.clip((t - 0.18) / 0.35, 0.0, 1.0) * np.exp(-t * 0.45)
    f_t *= (1.0 + vibrato_depth * vib_env * np.sin(2.0 * np.pi * 4.4 * t))
    phase = 2.0 * np.pi * np.cumsum(f_t) / sr

    # Silk-string harmonic series with slight inharmonicity & woody decay
    sig = np.zeros(n, dtype=np.float64)
    n_harm = min(14, int((sr * 0.42) / max(freq_hz, 40.0)))
    for k in range(1, n_harm + 1):
        # Slight silk stiffness
        inharm = 1.0 + 0.00018 * (k * k)
        # Pluck position comb (warm, plucked around 1/6 string length)
        pluck_amp = abs(math.sin(math.pi * k * 0.18)) + 0.15 / k
        amp = (pluck_amp / (k ** 1.38)) * (0.85 + 0.15 * vel)
        decay_rate = (0.42 + 0.32 * (k ** 1.25)) * (freq_hz / 220.0) ** 0.35
        env = np.exp(-t * decay_rate)
        sig += amp * env * np.sin(k * inharm * phase + rng.uniform(0, 0.3))

    # Finger-on-silk pluck attack & subtle string slide friction
    pluck_n = min(int(0.035 * sr), n)
    pluck_noise = rng.standard_normal(pluck_n)
    pluck_noise = fft_bandpass(pluck_noise, 240, 2400, order=1.5, sr=sr)
    pluck_env = np.exp(-np.arange(pluck_n) / (0.007 * sr))
    sig[:pluck_n] += pluck_noise * pluck_env * 0.14 * vel

    # Guqin paulownia/catalpa wooden body resonance
    body = (
        0.35 * biquad_resonator(sig, 210.0, 2.8, sr)
        + 0.25 * biquad_resonator(sig, 460.0, 3.2, sr)
        + 0.14 * biquad_resonator(sig, 920.0, 4.0, sr)
    )
    out = 0.72 * sig + 0.42 * body
    # Soft attack and clean release
    out = fade_in_out(out, fade_in_s=0.006, fade_out_s=min(0.18, dur_s * 0.25), sr=sr)
    return out * vel


def synth_guzheng(freq_hz: float, dur_s: float, vel: float = 0.75,
                  rng: np.random.Generator | None = None, sr: int = SR) -> np.ndarray:
    """
    Bright, shimmering Guzheng (古筝) plucked string model:
    - Crisp nail-pick attack
    - Clear upper harmonics with lyrical sustain
    """
    if rng is None:
        rng = np.random.default_rng(102)
    n = int(dur_s * sr)
    t = np.arange(n) / sr
    # Slight pitch drop on strong pluck
    f_t = freq_hz * (1.0 + 0.004 * vel * np.exp(-t / 0.045))
    phase = 2.0 * np.pi * np.cumsum(f_t) / sr

    sig = np.zeros(n, dtype=np.float64)
    n_harm = min(18, int((sr * 0.42) / max(freq_hz, 60.0)))
    for k in range(1, n_harm + 1):
        inharm = 1.0 + 0.00012 * (k * k)
        amp = (1.0 / (k ** 1.12)) * (0.75 + 0.25 * abs(math.sin(k * 0.4)))
        decay_rate = (0.55 + 0.36 * (k ** 1.15)) * (freq_hz / 330.0) ** 0.3
        sig += amp * np.exp(-t * decay_rate) * np.sin(k * inharm * phase)

    # Crisp fingernail pluck transient
    pn = min(int(0.02 * sr), n)
    pnoise = fft_bandpass(rng.standard_normal(pn), 900, 5800, order=1.5, sr=sr)
    sig[:pn] += pnoise * np.exp(-np.arange(pn) / (0.003 * sr)) * 0.22 * vel

    body = 0.28 * biquad_resonator(sig, 310.0, 3.0, sr) + 0.18 * biquad_resonator(sig, 780.0, 3.5, sr)
    out = 0.78 * sig + 0.35 * body
    return fade_in_out(out, fade_in_s=0.003, fade_out_s=min(0.15, dur_s * 0.2), sr=sr) * vel


def synth_pipa(freq_hz: float, dur_s: float, vel: float = 0.8,
               rng: np.random.Generator | None = None, sr: int = SR) -> np.ndarray:
    """
    Crisp, articulate Pipa (琵琶) plucked lute model:
    - Percussive attack, woody resonance, shorter tighter decay for rhythmic drive
    """
    if rng is None:
        rng = np.random.default_rng(103)
    n = int(dur_s * sr)
    t = np.arange(n) / sr
    f_t = freq_hz * (1.0 + 0.009 * vel * np.exp(-t / 0.025))
    phase = 2.0 * np.pi * np.cumsum(f_t) / sr

    sig = np.zeros(n, dtype=np.float64)
    n_harm = min(16, int((sr * 0.42) / max(freq_hz, 80.0)))
    for k in range(1, n_harm + 1):
        inharm = 1.0 + 0.00025 * (k * k)
        amp = (1.0 / (k ** 1.05)) * (0.6 + 0.4 * abs(math.cos(k * 0.55)))
        decay_rate = (1.6 + 0.75 * (k ** 1.18)) * (freq_hz / 260.0) ** 0.25
        sig += amp * np.exp(-t * decay_rate) * np.sin(k * inharm * phase)

    pn = min(int(0.015 * sr), n)
    pnoise = fft_bandpass(rng.standard_normal(pn), 1200, 6800, order=1.5, sr=sr)
    sig[:pn] += pnoise * np.exp(-np.arange(pn) / (0.0022 * sr)) * 0.32 * vel

    body = 0.35 * biquad_resonator(sig, 420.0, 2.5, sr) + 0.22 * biquad_resonator(sig, 1150.0, 3.0, sr)
    out = 0.72 * sig + 0.40 * body
    return fade_in_out(out, fade_in_s=0.002, fade_out_s=min(0.08, dur_s * 0.25), sr=sr) * vel


def synth_dongxiao(freq_hz: float, dur_s: float, vel: float = 0.72,
                   breathiness: float = 0.16, slide_from_hz: float | None = None,
                   rng: np.random.Generator | None = None, sr: int = SR) -> np.ndarray:
    """
    Breathy, expressive Dongxiao (洞箫) bamboo end-blown flute:
    - Soft breath onset, warm fundamental + gentle 2nd/3rd harmonics
    - Organic air-jet turbulence bandpassed around note + 1.8–4.5kHz breath halo
    - Expressive delayed vibrato & dynamic swell
    """
    if rng is None:
        rng = np.random.default_rng(104)
    n = int(dur_s * sr)
    t = np.arange(n) / sr

    f_t = np.full(n, freq_hz, dtype=np.float64)
    if slide_from_hz is not None:
        sn = min(int(0.11 * sr), n)
        u = np.linspace(0.0, 1.0, sn)
        f_t[:sn] = slide_from_hz + (freq_hz - slide_from_hz) * (1.0 - (1.0 - u) ** 2)

    vib_env = np.clip((t - 0.25) / 0.45, 0.0, 1.0)
    vib = 1.0 + 0.0085 * vib_env * np.sin(2.0 * np.pi * 4.8 * t)
    f_t *= vib
    phase = 2.0 * np.pi * np.cumsum(f_t) / sr

    # Smooth breath swell envelope
    att = min(0.16, dur_s * 0.22)
    rel = min(0.28, dur_s * 0.28)
    env = np.ones(n, dtype=np.float64)
    att_n = int(att * sr)
    rel_n = int(rel * sr)
    if att_n > 0:
        env[:att_n] = np.sin(0.5 * np.pi * np.linspace(0.0, 1.0, att_n)) ** 1.4
    if rel_n > 0:
        env[-rel_n:] = np.cos(0.5 * np.pi * np.linspace(0.0, 1.0, rel_n)) ** 1.4
    # Natural breath contour (slight middle swell)
    env *= (0.86 + 0.14 * np.sin(np.pi * np.clip(t / max(dur_s, 0.01), 0.0, 1.0)))

    # Warm bamboo tube harmonics (fundamental-dominant, soft 2nd & 3rd)
    tone = (
        1.00 * np.sin(phase)
        + 0.28 * np.sin(2.0 * phase + 0.2) * (0.7 + 0.3 * env)
        + 0.09 * np.sin(3.0 * phase + 0.5) * env
        + 0.03 * np.sin(4.0 * phase) * env
    )

    # Air-jet breath noise (stronger during attack)
    raw_noise = rng.standard_normal(n)
    jet_narrow = biquad_resonator(raw_noise, freq_hz, 7.0, sr)
    jet_air = fft_bandpass(raw_noise, 1400, 4800, order=1.5, sr=sr)
    attack_puff = 1.0 + 1.4 * np.exp(-t / 0.09)
    breath = (0.55 * jet_narrow + 0.45 * jet_air) * breathiness * attack_puff

    out = (tone * 0.82 + breath) * env * vel
    return out


def synth_strings_pad(freqs_hz: list[float], dur_s: float, vel: float = 0.35,
                      attack_s: float = 0.85, release_s: float = 1.1,
                      rng: np.random.Generator | None = None, sr: int = SR) -> np.ndarray:
    """
    Warm, restrained bowed string ensemble pad (subtle, never cinematic bombast).
    """
    if rng is None:
        rng = np.random.default_rng(105)
    n = int(dur_s * sr)
    t = np.arange(n) / sr
    out = np.zeros(n, dtype=np.float64)

    for f in freqs_hz:
        # 3 slightly detuned bowed voices per note
        for det in (-0.0022, 0.0, 0.0024):
            vib = 1.0 + 0.003 * np.sin(2.0 * np.pi * (4.6 + det * 100) * t + rng.uniform(0, 6.28))
            ph = 2.0 * np.pi * np.cumsum(f * (1.0 + det) * vib) / sr
            voice = (
                0.70 * np.sin(ph)
                + 0.34 * np.sin(2.0 * ph)
                + 0.16 * np.sin(3.0 * ph)
                + 0.07 * np.sin(4.0 * ph)
                + 0.03 * np.sin(5.0 * ph)
            )
            out += voice / (3.0 * max(len(freqs_hz), 1))

    # Warm low-pass so strings sit smoothly behind solo instruments & future dialogue
    out = fft_bandpass(out, 75.0, 2200.0, order=1.5, sr=sr)
    out = fade_in_out(out, fade_in_s=min(attack_s, dur_s * 0.45),
                      fade_out_s=min(release_s, dur_s * 0.45), sr=sr)
    return out * vel


def synth_frame_drum(dur_s: float = 0.9, base_hz: float = 72.0, vel: float = 0.7,
                     rng: np.random.Generator | None = None, sr: int = SR) -> np.ndarray:
    """Restrained traditional Chinese leather frame drum (堂鼓/扁鼓, soft mallet)."""
    if rng is None:
        rng = np.random.default_rng(106)
    n = int(dur_s * sr)
    t = np.arange(n) / sr
    # Pitch drop on skin strike
    f_t = base_hz * (1.0 + 0.42 * np.exp(-t / 0.032))
    phase = 2.0 * np.pi * np.cumsum(f_t) / sr
    # Circular membrane modes (1.0, 1.59, 2.14)
    body = (
        0.80 * np.sin(phase) * np.exp(-t * 4.2)
        + 0.25 * np.sin(1.59 * phase) * np.exp(-t * 9.5)
        + 0.10 * np.sin(2.14 * phase) * np.exp(-t * 15.0)
    )
    # Soft felt mallet thud
    thud = fft_bandpass(rng.standard_normal(n), 90, 900, order=1.5, sr=sr) * np.exp(-t * 38.0)
    out = (body + 0.35 * thud) * vel
    return fade_in_out(out, fade_in_s=0.002, fade_out_s=0.05, sr=sr)


def synth_jade_chime(freq_hz: float, dur_s: float, vel: float = 0.7,
                     shimmer: float = 0.35, reverse_swell: bool = False,
                     rng: np.random.Generator | None = None, sr: int = SR) -> np.ndarray:
    """
    Nephrite Jade / Bianqing (青玉/玉磬) modal resonance:
    Pure crystalline stone modes (1.0, 2.756, 5.404, 8.93) + subtle metallic halo.
    NO electronic synth buzz — organic acoustic stone/crystal timbre.
    """
    if rng is None:
        rng = np.random.default_rng(107)
    n = int(dur_s * sr)
    t = np.arange(n) / sr

    # Acoustic stone bar / jade pendant modal ratios
    modes = [
        (1.000, 1.00, 0.55),
        (2.002, 0.24, 0.95),
        (2.756, 0.32 * shimmer + 0.12, 1.45),
        (4.008, 0.14 * shimmer, 2.10),
        (5.404, 0.16 * shimmer, 2.85),
        (6.810, 0.07 * shimmer, 3.80),
    ]
    sig = np.zeros(n, dtype=np.float64)
    for ratio, amp, decay in modes:
        f = freq_hz * ratio
        if f >= sr * 0.45:
            continue
        # Subtle slow beating between paired modes for living crystal feel
        beat = 1.0 + 0.08 * np.sin(2.0 * np.pi * (0.45 * ratio) * t + rng.uniform(0, 6.28))
        sig += amp * beat * np.exp(-t * decay) * np.sin(2.0 * np.pi * f * t + rng.uniform(0, 0.4))

    # Delicate glassy contact ping at onset
    if not reverse_swell:
        pn = min(int(0.015 * sr), n)
        ping = fft_bandpass(rng.standard_normal(pn), 2200, 8500, order=1.5, sr=sr)
        sig[:pn] += ping * np.exp(-np.arange(pn) / (0.0025 * sr)) * 0.10
        sig = fade_in_out(sig, fade_in_s=0.003, fade_out_s=min(0.25, dur_s * 0.2), sr=sr)
    else:
        sig = sig[::-1].copy()
        sig = fade_in_out(sig, fade_in_s=min(0.3, dur_s * 0.3), fade_out_s=0.04, sr=sr)

    return sig * vel


# ---------------------------------------------------------------------------
# WAV I/O & Audio Verification Metrics
# ---------------------------------------------------------------------------

def write_wav_16bit(path: Path, audio: np.ndarray, sr: int = SR) -> dict:
    """Write mono or stereo float64 array in [-1, 1] to 16-bit PCM WAV and return metrics."""
    path.parent.mkdir(parents=True, exist_ok=True)
    audio = np.asarray(audio, dtype=np.float64)
    if audio.ndim == 1:
        channels = 1
        data = audio
    else:
        channels = audio.shape[1]
        data = audio

    # Safety clamp
    clipped = int(np.sum(np.abs(data) >= 0.9999))
    data_clipped = np.clip(data, -0.9999, 0.9999)
    pcm = np.round(data_clipped * 32767.0).astype("<i2")

    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

    peak = float(np.max(np.abs(data_clipped)))
    rms = float(np.sqrt(np.mean(data_clipped ** 2)))
    dc = float(np.mean(data_clipped))
    dur = data_clipped.shape[0] / sr
    return {
        "path": str(path),
        "channels": channels,
        "sample_rate": sr,
        "bit_depth": 16,
        "duration_s": round(dur, 3),
        "peak_dbfs": round(lin_to_db(peak), 2),
        "rms_dbfs": round(lin_to_db(rms), 2),
        "dc_offset": round(dc, 6),
        "clipped_samples": clipped,
        "file_bytes": path.stat().st_size,
    }
