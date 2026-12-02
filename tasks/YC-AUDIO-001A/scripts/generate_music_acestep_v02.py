#!/usr/bin/env python3
"""
Generate v0.2 Core Themes for YC-AUDIO-001A (《守望·永昌》) via local ACE-Step 1.5 server
(http://127.0.0.1:8089, acestep.cpp 9eb75e8, CUDA GPU).

Preserves v0.1 in music/archive_v01/ and saves raw ACE-Step outputs in music/raw_acestep_v02/
before mastering clean 48kHz 16-bit WAV previews, seamless loops, motifs, and jade segments.
"""

from __future__ import annotations

import json
import math
import re
import time
import urllib.request
import wave
from pathlib import Path
import numpy as np

from dsp_core import (
    SR,
    fade_in_out,
    make_seamless_loop,
    normalize_peak_rms,
    soft_limit,
    write_wav_16bit,
)

BASE_DIR = Path(__file__).resolve().parent.parent
MUSIC_DIR = BASE_DIR / "music"
RAW_DIR = MUSIC_DIR / "raw_acestep_v02"
ACE_URL = "http://127.0.0.1:8089"


def post_json(endpoint: str, payload: dict, timeout: int = 300) -> tuple[bytes, str]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{ACE_URL}{endpoint}",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        ctype = resp.headers.get("Content-Type", "")
        return resp.read(), ctype


def extract_wav_from_response(raw: bytes, content_type: str) -> bytes:
    """Extract WAV payload from either direct audio/wav or multipart/mixed response."""
    if raw[:4] == b"RIFF":
        return raw
    if "multipart" in content_type.lower():
        m = re.search(r"boundary=([^\s;]+)", content_type, re.I)
        if m:
            boundary = m.group(1).strip('"').encode("ascii")
            parts = raw.split(b"--" + boundary)
            for part in parts:
                if b"RIFF" in part:
                    idx = part.find(b"RIFF")
                    # Strip trailing CRLF before next boundary
                    blob = part[idx:]
                    if blob.endswith(b"\r\n"):
                        blob = blob[:-2]
                    return blob
    # Fallback: locate RIFF header directly
    idx = raw.find(b"RIFF")
    if idx != -1:
        return raw[idx:]
    raise RuntimeError(f"No RIFF WAV found in ACE-Step response (content-type={content_type}, len={len(raw)})")


def read_wav_float(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as wf:
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        sr = wf.getframerate()
        n = wf.getnframes()
        raw = wf.readframes(n)
    if sw == 2:
        arr = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    elif sw == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        vals = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16))
        vals = np.where(vals >= 0x800000, vals - 0x1000000, vals)
        arr = vals.astype(np.float64) / 8388608.0
    elif sw == 4:
        arr = np.frombuffer(raw, dtype="<i4").astype(np.float64) / 2147483648.0
    else:
        raise ValueError(f"Unsupported sample width: {sw}")
    if ch > 1:
        arr = arr.reshape(-1, ch)
    else:
        arr = np.column_stack([arr, arr])
    return arr, sr


def submit_and_wait(endpoint: str, payload: dict, timeout: int = 360) -> tuple[bytes, str]:
    """Submit an async job to ace-server (/lm or /synth), poll /job?id=..., and fetch &result=1."""
    raw, ct = post_json(endpoint, payload, timeout=60)
    if "json" in ct.lower():
        resp = json.loads(raw.decode("utf-8"))
        if isinstance(resp, dict) and "id" in resp and len(resp) <= 2:
            jid = resp["id"]
            deadline = time.time() + timeout
            while time.time() < deadline:
                with urllib.request.urlopen(f"{ACE_URL}/job?id={jid}", timeout=15) as r:
                    st = json.loads(r.read().decode("utf-8"))
                status = st.get("status", "")
                if status in ("done", "succeeded"):
                    with urllib.request.urlopen(f"{ACE_URL}/job?id={jid}&result=1", timeout=120) as rr:
                        return rr.read(), rr.headers.get("Content-Type", "")
                if status in ("failed", "error", "cancelled"):
                    raise RuntimeError(f"ACE-Step job {jid} ({endpoint}) failed: {st}")
                time.sleep(0.8)
            raise TimeoutError(f"ACE-Step job {jid} ({endpoint}) timed out after {timeout}s")
    return raw, ct


def generate_acestep_track(
    tag: str,
    caption: str,
    negative_prompt: str,
    duration_s: float,
    bpm: int,
    keyscale: str,
    seed: int,
) -> tuple[Path, dict]:
    print(f"\n[ACE-Step] Starting {tag} ({duration_s}s, {bpm} BPM, {keyscale}, seed={seed})...", flush=True)
    t0 = time.time()

    lm_req = {
        "caption": caption,
        "lyrics": "[Instrumental]",
        "bpm": bpm,
        "duration": float(duration_s),
        "keyscale": keyscale,
        "timesignature": "4",
        "vocal_language": "unknown",
        "lm_model": "acestep-5Hz-lm-1.7B-Q8_0.gguf",
        "lm_batch_size": 1,
        "lm_temperature": 0.80,
        "lm_cfg_scale": 2.2,
        "lm_top_p": 0.9,
        "lm_negative_prompt": negative_prompt,
        "lm_seed": seed,
        "use_cot_caption": False,
        "lm_mode": "generate",
    }
    lm_raw, lm_ct = submit_and_wait("/lm", lm_req, timeout=240)
    lm_res = json.loads(lm_raw.decode("utf-8"))
    if isinstance(lm_res, list):
        spec = lm_res[0]
    else:
        spec = lm_res
    t_lm = time.time() - t0
    print(f"  /lm completed in {t_lm:.1f}s (codes len={len(spec.get('audio_codes', ''))})", flush=True)

    # Configure DiT + VAE synthesis (Q8_0 turbo, 8 steps, WAV 16-bit 48kHz)
    spec["synth_model"] = "acestep-v15-turbo-Q8_0.gguf"
    spec["vae"] = "vae-BF16.gguf"
    spec["output_format"] = "wav16"
    spec["inference_steps"] = 8
    spec["guidance_scale"] = 1.0
    spec["shift"] = 3.0
    spec["seed"] = seed
    spec["synth_batch_size"] = 1

    t1 = time.time()
    synth_raw, synth_ct = submit_and_wait("/synth", spec, timeout=360)
    wav_bytes = extract_wav_from_response(synth_raw, synth_ct)
    t_synth = time.time() - t1

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    raw_path = RAW_DIR / f"{tag}_raw.wav"
    raw_path.write_bytes(wav_bytes)
    print(f"  /synth completed in {t_synth:.1f}s -> {raw_path.name} ({len(wav_bytes):,} bytes)", flush=True)

    meta_record = {
        "tag": tag,
        "platform": "Local ACE-Step Studio 3.8.5 / acestep.cpp 9eb75e8",
        "lm_model": "acestep-5Hz-lm-1.7B-Q8_0.gguf",
        "dit_model": "acestep-v15-turbo-Q8_0.gguf",
        "vae_model": "vae-BF16.gguf",
        "caption": caption,
        "negative_prompt": negative_prompt,
        "bpm": bpm,
        "keyscale": keyscale,
        "requested_duration_s": duration_s,
        "seed": seed,
        "lm_time_s": round(t_lm, 2),
        "synth_time_s": round(t_synth, 2),
        "raw_file": raw_path.relative_to(BASE_DIR).as_posix(),
    }
    return raw_path, meta_record


def master_variants(raw_paths: dict[str, Path]) -> list[dict]:
    results = []

    # 1) MUS_THEME_WATER_TOWN (Full, Loop, Motif)
    wt, sr = read_wav_float(raw_paths["MUS_THEME_WATER_TOWN"])
    assert sr == SR, f"Expected 48kHz, got {sr}"
    wt_full = soft_limit(normalize_peak_rms(fade_in_out(wt, 0.25, 2.5, sr), -19.5, -1.8))
    results.append(write_wav_16bit(MUSIC_DIR / "MUS_THEME_WATER_TOWN.wav", wt_full, sr))

    # Seamless loop (~60s from interior 4s..66s with 2.5s equal-power crossfade)
    s0 = int(4.0 * sr)
    s1 = min(len(wt), int(66.5 * sr))
    wt_loop = make_seamless_loop(wt[s0:s1], crossfade_s=2.5, sr=sr)
    wt_loop = soft_limit(normalize_peak_rms(wt_loop, -20.0, -1.8))
    results.append(write_wav_16bit(MUSIC_DIR / "MUS_THEME_WATER_TOWN_loop.wav", wt_loop, sr))

    # Motif (~14.5s clean melodic statement from 4s..18.5s)
    wt_motif = fade_in_out(wt[int(4.0 * sr):int(18.5 * sr)], 0.35, 1.8, sr)
    wt_motif = soft_limit(normalize_peak_rms(wt_motif, -19.5, -1.8))
    results.append(write_wav_16bit(MUSIC_DIR / "MUS_THEME_WATER_TOWN_motif.wav", wt_motif, sr))

    # 2) MUS_THEME_WATCH (Full, Simple, Motif)
    wa, sr = read_wav_float(raw_paths["MUS_THEME_WATCH"])
    wa_full = soft_limit(normalize_peak_rms(fade_in_out(wa, 0.25, 2.5, sr), -18.5, -1.5))
    results.append(write_wav_16bit(MUSIC_DIR / "MUS_THEME_WATCH.wav", wa_full, sr))

    ws, sr = read_wav_float(raw_paths["MUS_THEME_WATCH_simple"])
    ws_out = soft_limit(normalize_peak_rms(fade_in_out(ws, 0.25, 2.2, sr), -19.5, -1.8))
    results.append(write_wav_16bit(MUSIC_DIR / "MUS_THEME_WATCH_simple.wav", ws_out, sr))

    wa_motif = fade_in_out(ws[int(2.0 * sr):int(18.0 * sr)], 0.35, 2.0, sr)
    wa_motif = soft_limit(normalize_peak_rms(wa_motif, -19.0, -1.8))
    results.append(write_wav_16bit(MUSIC_DIR / "MUS_THEME_WATCH_motif.wav", wa_motif, sr))

    # 3) MUS_THEME_JADE (Full, Motif, Charge, Release, Tail)
    jd, sr = read_wav_float(raw_paths["MUS_THEME_JADE"])
    jd_full = soft_limit(normalize_peak_rms(fade_in_out(jd, 0.30, 2.5, sr), -20.0, -1.8))
    results.append(write_wav_16bit(MUSIC_DIR / "MUS_THEME_JADE.wav", jd_full, sr))

    # Short 8.0s motif
    jd_motif = fade_in_out(jd[int(2.0 * sr):int(10.0 * sr)], 0.30, 1.4, sr)
    jd_motif = soft_limit(normalize_peak_rms(jd_motif, -20.5, -1.8))
    results.append(write_wav_16bit(MUSIC_DIR / "MUS_THEME_JADE_motif.wav", jd_motif, sr))

    # Charge (9.0s rising energy build with subtle reverse-envelope layer)
    c_len = int(9.0 * sr)
    c_seg = jd[int(12.0 * sr):int(12.0 * sr) + c_len].copy()
    c_rev = c_seg[::-1].copy()
    t_c = np.linspace(0.0, 1.0, c_len)[:, None]
    jd_charge = (c_seg * (0.45 + 0.55 * (t_c ** 1.4)) + c_rev * (0.40 * (t_c ** 2.0)))
    jd_charge = fade_in_out(jd_charge, 0.35, 0.30, sr)
    jd_charge = soft_limit(normalize_peak_rms(jd_charge, -19.0, -1.8))
    results.append(write_wav_16bit(MUSIC_DIR / "MUS_THEME_JADE_charge.wav", jd_charge, sr))

    # Release (8.0s brief reverse-inhale into clear resonant bloom)
    r_len = int(8.0 * sr)
    inhale_n = int(1.2 * sr)
    r_seg = jd[int(22.0 * sr):int(22.0 * sr) + r_len].copy()
    inhale = r_seg[:inhale_n][::-1] * (np.linspace(0.15, 1.0, inhale_n)[:, None] ** 1.6)
    bloom = r_seg[inhale_n:] * np.exp(-np.linspace(0.0, 1.8, r_len - inhale_n)[:, None])
    jd_release = np.vstack([inhale, bloom * 1.15])
    jd_release = fade_in_out(jd_release, 0.08, 1.5, sr)
    jd_release = soft_limit(normalize_peak_rms(jd_release, -19.0, -1.8))
    results.append(write_wav_16bit(MUSIC_DIR / "MUS_THEME_JADE_release.wav", jd_release, sr))

    # Tail (10.0s gentle decaying aftermath)
    t_len = int(10.0 * sr)
    t_seg = jd[-t_len:].copy()
    t_env = np.exp(-np.linspace(0.0, 2.6, t_len)[:, None])
    jd_tail = fade_in_out(t_seg * t_env, 0.08, 2.2, sr)
    jd_tail = soft_limit(normalize_peak_rms(jd_tail, -23.0, -2.5))
    results.append(write_wav_16bit(MUSIC_DIR / "MUS_THEME_JADE_tail.wav", jd_tail, sr))

    return results


def main() -> None:
    jobs = [
        (
            "MUS_THEME_WATER_TOWN",
            (
                "Pure instrumental traditional Chinese Jiangnan water town chamber music, "
                "authentic acoustic guqin, breathy bamboo dongxiao flute, delicate guzheng plucks, "
                "gentle bamboo dizi flute, soft subtle erhu and warm chamber strings, "
                "quiet, warm, natural, lived-in Ming dynasty riverside village morning, "
                "generous breathing room and serene pauses, realistic acoustic studio recording, "
                "no vocals, no percussion, no electronic synths, no pop beat"
            ),
            "vocals, singing, voice, choir, electronic, synth, chiptune, 8-bit, pixel, pop drums, rock, EDM, fast, noisy",
            72.0,
            72,
            "D major",
            2026112801,
        ),
        (
            "MUS_THEME_WATCH",
            (
                "Pure instrumental traditional Chinese historical narrative game main theme, "
                "authentic acoustic guqin, expressive bamboo dongxiao flute, soulful erhu, "
                "crisp articulate pipa plucked lute, warm low cello and restrained chamber strings, "
                "subtle deep Chinese leather frame drum entering gently in the second half, "
                "emotional progression from quiet reflection to steadfast resolve and restrained solemnity, "
                "theme of homeland, duty, perseverance and heritage, realistic acoustic ensemble recording, "
                "no vocals, no choir, no electronic synths, no modern pop drums"
            ),
            "vocals, singing, voice, choir, electronic, synth, chiptune, 8-bit, pop beat, rock guitar, EDM, chaotic",
            76.0,
            68,
            "D minor",
            2026112802,
        ),
        (
            "MUS_THEME_WATCH_simple",
            (
                "Pure instrumental intimate traditional Chinese solo chamber music, "
                "warm acoustic guqin, expressive breathy bamboo dongxiao flute, soft low cello drone, "
                "steadfast, tender, restrained solemnity, homeland memory and quiet resolve, "
                "spacious acoustic room, realistic acoustic recording, "
                "no vocals, no drums, no electronic synths"
            ),
            "vocals, singing, choir, drums, percussion, electronic, synth, chiptune, 8-bit, loud, fast",
            42.0,
            68,
            "D minor",
            2026112803,
        ),
        (
            "MUS_THEME_JADE",
            (
                "Pure instrumental mystical traditional Chinese ambient chamber music, "
                "resonant ancient Chinese jade chimes and bianqing stone bells, sparse delicate guqin harmonics, "
                "airy breathy bamboo dongxiao whispers, subtle crystalline metallic overtones, "
                "soft warm low bowed string drone, mysterious, clear, ethereal, restrained sense of time and destiny, "
                "spacious chamber acoustics, no vocals, no sci-fi synths, no electronic beeps, no drums"
            ),
            "vocals, singing, choir, sci-fi, electronic, synth, laser, chiptune, 8-bit, drums, pop beat, loud distortion",
            56.0,
            64,
            "D minor",
            2026112804,
        ),
    ]

    raw_paths = {}
    gen_records = []
    for tag, caption, neg, dur, bpm, key, seed in jobs:
        rp, rec = generate_acestep_track(tag, caption, neg, dur, bpm, key, seed)
        raw_paths[tag] = rp
        gen_records.append(rec)

    mastered = master_variants(raw_paths)
    print("\n=== Mastered v0.2 Core Music ===")
    for m in mastered:
        print(f"  {Path(m['path']).name:34s} | {m['duration_s']:6.2f}s | pk {m['peak_dbfs']:6.2f} dB | rms {m['rms_dbfs']:6.2f} dB")

    log_path = BASE_DIR / "logs" / "acestep_v02_generation.json"
    log_path.write_text(
        json.dumps({"acestep_runs": gen_records, "mastered": mastered}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
