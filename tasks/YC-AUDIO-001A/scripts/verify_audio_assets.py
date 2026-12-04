#!/usr/bin/env python3
"""
Automated QA & SHA-256 Verification for YC-AUDIO-001A (《守望·永昌》).
Checks:
- WAV header integrity (48kHz, 16-bit PCM, expected channel count)
- Peak dBFS, RMS dBFS, DC offset, clipped sample count (must be 0)
- Loop boundary discontinuity (tail-to-head step delta in dB) for loopable assets
- SHA-256 checksums for every WAV file
Outputs:
- ASSET_SHA256SUMS.txt
- logs/qa_verification_report.json
"""

from __future__ import annotations

import hashlib
import json
import math
import wave
from pathlib import Path
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent

LOOP_ASSETS = {
    "MUS_THEME_WATER_TOWN_loop.wav",
    "MUS_THEME_WANG_loop.wav",
    "MUS_THEME_BATTLE_prep.wav",
    "MUS_THEME_BATTLE_low.wav",
    "MUS_THEME_BATTLE_high.wav",
    "SFX_JADE_IDLE.wav",
    "SFX_REWIND_LOOP.wav",
    "AMB_DOCK_WATER_SOFT.wav",
    "AMB_REEDS_WIND.wav",
    "AMB_VILLAGE_FAR.wav",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def inspect_wav(path: Path) -> dict:
    with wave.open(str(path), "rb") as wf:
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        sr = wf.getframerate()
        nframes = wf.getnframes()
        raw = wf.readframes(nframes)

    arr = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    if ch > 1:
        arr = arr.reshape(-1, ch)

    peak = float(np.max(np.abs(arr))) if arr.size else 0.0
    rms = float(np.sqrt(np.mean(arr ** 2))) if arr.size else 0.0
    dc = float(np.mean(arr)) if arr.size else 0.0
    clipped = int(np.sum(np.abs(arr) >= 0.9999))
    dur = nframes / sr if sr else 0.0

    # Loop boundary continuity check (difference between last sample and first sample)
    loop_seam_db = None
    is_loop = path.name in LOOP_ASSETS
    if is_loop and nframes > 10:
        head = arr[0]
        tail = arr[-1]
        step = float(np.max(np.abs(head - tail)))
        loop_seam_db = round(20.0 * math.log10(max(step, 1e-12)), 2)

    issues = []
    if sr != 48000:
        issues.append(f"unexpected_sr:{sr}")
    if sw != 2:
        issues.append(f"unexpected_bitdepth:{sw*8}")
    if clipped > 0:
        issues.append(f"clipped_samples:{clipped}")
    if abs(dc) > 0.005:
        issues.append(f"dc_offset:{dc:.5f}")
    if peak < 1e-4:
        issues.append("near_silent")
    if is_loop and loop_seam_db is not None and loop_seam_db > -28.0:
        issues.append(f"loop_seam_high:{loop_seam_db}dB")

    rel_path = path.relative_to(BASE_DIR).as_posix()
    return {
        "file": rel_path,
        "name": path.name,
        "channels": ch,
        "channel_layout": "Stereo" if ch == 2 else "Mono",
        "sample_rate": sr,
        "bit_depth": sw * 8,
        "duration_s": round(dur, 3),
        "file_bytes": path.stat().st_size,
        "peak_dbfs": round(20.0 * math.log10(max(peak, 1e-12)), 2),
        "rms_dbfs": round(20.0 * math.log10(max(rms, 1e-12)), 2),
        "dc_offset": round(dc, 6),
        "clipped_samples": clipped,
        "is_loop": is_loop,
        "loop_seam_delta_db": loop_seam_db,
        "sha256": sha256_file(path),
        "status": "PASS" if not issues else "WARN:" + ",".join(issues),
    }


def main() -> None:
    all_wavs = sorted(BASE_DIR.rglob("*.wav"))
    active_wavs = [
        p for p in all_wavs
        if "archive_v01" not in p.parts and "raw_acestep_v02" not in p.parts
    ]
    archive_raw_wavs = [p for p in all_wavs if p not in active_wavs]

    (BASE_DIR / "logs").mkdir(exist_ok=True)
    records = [inspect_wav(p) for p in active_wavs]

    sha_lines = [f"{r['sha256']}  {r['file']}" for r in records]
    (BASE_DIR / "ASSET_SHA256SUMS.txt").write_text("\n".join(sha_lines) + "\n", encoding="utf-8")
    (BASE_DIR / "logs" / "qa_verification_report.json").write_text(
        json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    if archive_raw_wavs:
        arch_lines = [f"{sha256_file(p)}  {p.relative_to(BASE_DIR).as_posix()}" for p in archive_raw_wavs]
        (BASE_DIR / "logs" / "SHA256SUMS_ARCHIVE_AND_RAW.txt").write_text(
            "\n".join(arch_lines) + "\n", encoding="utf-8"
        )

    passed = sum(1 for r in records if r["status"] == "PASS")
    print(f"Verified {len(records)} active WAV files: {passed}/{len(records)} PASS (plus {len(archive_raw_wavs)} archived/raw WAVs hashed)")
    for r in records:
        seam = f" | seam {r['loop_seam_delta_db']:6.1f} dB" if r["is_loop"] else ""
        print(f"  {r['status']:6s} | {r['file']:44s} | {r['duration_s']:6.2f}s | {r['channel_layout']:6s} | pk {r['peak_dbfs']:6.2f} | rms {r['rms_dbfs']:6.2f}{seam}")


if __name__ == "__main__":
    main()
