#!/usr/bin/env python3
"""
Generate v0.2.1 Wang Clan Ancestral Hall (MUS_THEME_WANG) and Shangjin Battle
(MUS_THEME_BATTLE + PREP/LOW/HIGH seamless loops) via local ACE-Step 1.5 GPU server
(http://127.0.0.1:8089), preserving all existing v0.1/v0.2 files untouched so active
R3 integration is never disrupted.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from dsp_core import (
    SR,
    fade_in_out,
    make_seamless_loop,
    normalize_peak_rms,
    soft_limit,
    write_wav_16bit,
)
from generate_music_acestep_v02 import (
    BASE_DIR,
    MUSIC_DIR,
    RAW_DIR,
    generate_acestep_track,
    read_wav_float,
)


def resample_if_needed(arr: np.ndarray, sr: int) -> np.ndarray:
    if sr == SR:
        return arr
    n_old = arr.shape[0]
    n_new = int(round(n_old * SR / sr))
    x_old = np.linspace(0.0, 1.0, n_old)
    x_new = np.linspace(0.0, 1.0, n_new)
    out = np.zeros((n_new, arr.shape[1]), dtype=np.float64)
    for c in range(arr.shape[1]):
        out[:, c] = np.interp(x_new, x_old, arr[:, c])
    return out


def master_full(arr: np.ndarray, target_rms_db: float, fade_in: float = 0.8, fade_out: float = 2.0) -> np.ndarray:
    x = arr - np.mean(arr, axis=0, keepdims=True)
    x = fade_in_out(x, fade_in, fade_out)
    x = normalize_peak_rms(x, target_rms_db=target_rms_db, peak_ceiling_db=-1.8)
    x = soft_limit(x, ceiling_db=-1.8)
    return x


def slice_loop(arr: np.ndarray, start_s: float, dur_s: float, crossfade_s: float, target_rms_db: float) -> np.ndarray:
    i0 = int(start_s * SR)
    i1 = min(arr.shape[0], i0 + int((dur_s + crossfade_s) * SR))
    seg = arr[i0:i1].copy()
    seg = seg - np.mean(seg, axis=0, keepdims=True)
    looped = make_seamless_loop(seg, crossfade_s)
    looped = normalize_peak_rms(looped, target_rms_db=target_rms_db, peak_ceiling_db=-1.8)
    looped = soft_limit(looped, ceiling_db=-1.8)
    return looped


def get_or_generate(tag: str, caption: str, neg: str, duration_s: float, bpm: int, keyscale: str, seed: int) -> tuple[Path, dict]:
    existing = RAW_DIR / f"{tag}_raw.wav"
    if existing.exists() and existing.stat().st_size > 100000:
        print(f"[ACE-Step] Reusing existing raw WAV: {existing.name}", flush=True)
        return existing, {
            "tag": tag,
            "platform": "Local ACE-Step Studio 3.8.5 / acestep.cpp 9eb75e8",
            "lm_model": "acestep-5Hz-lm-1.7B-Q8_0.gguf",
            "dit_model": "acestep-v15-turbo-Q8_0.gguf",
            "vae_model": "vae-BF16.gguf",
            "caption": caption,
            "negative_prompt": neg,
            "bpm": bpm,
            "keyscale": keyscale,
            "requested_duration_s": duration_s,
            "seed": seed,
            "raw_file": existing.relative_to(BASE_DIR).as_posix(),
        }
    return generate_acestep_track(tag, caption, neg, duration_s, bpm, keyscale, seed)


def main() -> None:
    neg = (
        "vocals, singing, voice, choir, synth, chiptune, 8-bit, retro game, electronic, "
        "EDM, pop drums, electric guitar, modern rock, loud distortion, imperial palace fanfare"
    )

    wang_caption = (
        "Pure traditional Chinese chamber instrumental, Ming dynasty Jiangnan ancestral hall, "
        "solemn dignified clan heritage, calm wooden courtyard acoustics, solo guqin plucking, "
        "warm low cello and bass erhu drone, restrained bamboo xiao, subtle bronze bianqing chimes, "
        "spacious meditative restraint, no vocals, no modern synths, no imperial palace pomp"
    )
    battle_prep_caption = (
        "Pure traditional Chinese tactical preparation instrumental, Ming dynasty coastal village "
        "before battle, tense restrained anticipation, rhythmic soft woodblock and distant tanggu "
        "frame drum pulse, poised pipa tremolos, low bowed strings, focused strategic calm, "
        "no vocals, no electronic synths, no Hollywood brass"
    )
    battle_high_caption = (
        "Pure traditional Chinese historical defense battle instrumental, Ming dynasty militia "
        "defending coastal water-town against raiders, urgent resolute heroism, driving tanggu "
        "war drums, crisp percussive pipa, intense bowing erhu and low strings, bamboo dizi accents, "
        "clear rhythmic momentum, no vocals, no electronic synths, no metal guitars"
    )

    records = []

    wang_raw, wang_meta = get_or_generate(
        tag="MUS_THEME_WANG_v021",
        caption=wang_caption,
        neg=neg,
        duration_s=64.0,
        bpm=68,
        keyscale="A minor",
        seed=2026112805,
    )
    records.append(wang_meta)

    prep_raw, prep_meta = get_or_generate(
        tag="MUS_THEME_BATTLE_PREP_v021",
        caption=battle_prep_caption,
        neg=neg,
        duration_s=52.0,
        bpm=96,
        keyscale="D minor",
        seed=2026112806,
    )
    records.append(prep_meta)

    high_raw, high_meta = get_or_generate(
        tag="MUS_THEME_BATTLE_HIGH_v021",
        caption=battle_high_caption,
        neg=neg,
        duration_s=64.0,
        bpm=124,
        keyscale="D minor",
        seed=2026112807,
    )
    records.append(high_meta)

    # Master Wang theme + seamless loop
    w_arr, w_sr = read_wav_float(wang_raw)
    w_arr = resample_if_needed(w_arr, w_sr)
    write_wav_16bit(MUSIC_DIR / "MUS_THEME_WANG.wav", master_full(w_arr, target_rms_db=-20.0))
    write_wav_16bit(
        MUSIC_DIR / "MUS_THEME_WANG_loop.wav",
        slice_loop(w_arr, start_s=4.0, dur_s=48.0, crossfade_s=2.5, target_rms_db=-20.0),
    )

    # Master Battle Prep loop
    p_arr, p_sr = read_wav_float(prep_raw)
    p_arr = resample_if_needed(p_arr, p_sr)
    write_wav_16bit(
        MUSIC_DIR / "MUS_THEME_BATTLE_prep.wav",
        slice_loop(p_arr, start_s=3.0, dur_s=40.0, crossfade_s=2.0, target_rms_db=-19.0),
    )

    # Master Battle main, low (opening/mid intensity loop), and high (peak combat loop)
    h_arr, h_sr = read_wav_float(high_raw)
    h_arr = resample_if_needed(h_arr, h_sr)
    write_wav_16bit(MUSIC_DIR / "MUS_THEME_BATTLE.wav", master_full(h_arr, target_rms_db=-17.5, fade_in=0.4, fade_out=1.8))
    write_wav_16bit(
        MUSIC_DIR / "MUS_THEME_BATTLE_low.wav",
        slice_loop(h_arr, start_s=2.0, dur_s=36.0, crossfade_s=2.0, target_rms_db=-19.0),
    )
    write_wav_16bit(
        MUSIC_DIR / "MUS_THEME_BATTLE_high.wav",
        slice_loop(h_arr, start_s=14.0, dur_s=40.0, crossfade_s=2.0, target_rms_db=-17.5),
    )

    log_path = BASE_DIR / "logs" / "acestep_v021_generation.json"
    log_path.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\n[OK] Generated & mastered 6 v0.2.1 WAV files (Wang + Battle tiers).")


if __name__ == "__main__":
    main()
