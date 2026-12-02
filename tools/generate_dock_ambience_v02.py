#!/usr/bin/env python3
"""Render AUD-001 v0.2 from deterministic synthesis, using only the standard library."""

import math
import random
import struct
import wave
from itertools import chain, islice
from pathlib import Path

SAMPLE_RATE = 22050
DURATION_SECONDS = 30
FRAME_COUNT = SAMPLE_RATE * DURATION_SECONDS
SEED = 2026112502
WIND_PREROLL = SAMPLE_RATE
PEAK_CEILING_DBFS = -24.0

OUTPUT = (
    Path(__file__).resolve().parent.parent
    / "assets/audio/ambience/AUD-001_dock_morning_ambience_v02.wav"
)


def amplitude(dbfs):
    return 10 ** (dbfs / 20)


def filtered_noise(samples, highpass_hz, lowpass_hz):
    """A one-pole high-pass followed by two one-pole low-pass stages."""
    high_alpha = -math.expm1(-math.tau * highpass_hz / SAMPLE_RATE)
    low_alpha = -math.expm1(-math.tau * lowpass_hz / SAMPLE_RATE)
    dc = low_a = low_b = 0.0
    for sample in samples:
        dc += high_alpha * (sample - dc)
        low_a += low_alpha * (sample - dc - low_a)
        low_b += low_alpha * (low_a - low_b)
        yield low_b


def rms_scale(samples, dbfs):
    rms = math.sqrt(math.fsum(sample * sample for sample in samples) / len(samples))
    return amplitude(dbfs) / rms


def breeze(rng, highpass_hz, lowpass_hz, dbfs, phase):
    noise = [rng.uniform(-1.0, 1.0) for _ in range(FRAME_COUNT)]
    preconditioned = chain(noise[-WIND_PREROLL:], noise)
    filtered = islice(filtered_noise(preconditioned, highpass_hz, lowpass_hz), WIND_PREROLL, None)
    samples = []
    for index, sample in enumerate(filtered):
        cycle = math.tau * index / FRAME_COUNT
        envelope = 0.80 + 0.11 * math.sin(cycle + phase) + 0.07 * math.sin(3 * cycle + phase)
        samples.append(sample * envelope)
    scale = rms_scale(samples, dbfs)
    return [sample * scale for sample in samples]


def ripple(rng, duration, lowpass_hz, pulse_hz):
    count = round(duration * SAMPLE_RATE)
    noise = (rng.uniform(-1.0, 1.0) for _ in range(count))
    samples = []
    for index, sample in enumerate(filtered_noise(noise, 85, lowpass_hz)):
        progress = index / (count - 1)
        envelope = math.sin(math.pi * progress) ** 1.8
        pulse = 0.84 + 0.12 * math.sin(math.tau * pulse_hz * index / SAMPLE_RATE)
        samples.append(sample * envelope * pulse)
    return samples


def wood_rub(rng, duration, base_hz):
    count = round(duration * SAMPLE_RATE)
    noise = (rng.uniform(-1.0, 1.0) for _ in range(count))
    phase = 0.0
    samples = []
    for index, grain in enumerate(filtered_noise(noise, 130, 980)):
        progress = index / (count - 1)
        pressure = math.sin(math.pi * progress)
        frequency = base_hz + 11 * pressure + 4 * math.sin(math.tau * progress)
        phase += math.tau * frequency / SAMPLE_RATE
        resonance = (
            0.43 * math.sin(phase)
            + 0.24 * math.sin(2.03 * phase + 0.7)
            + 0.10 * math.sin(3.01 * phase + 1.2)
        )
        friction = 2.2 * grain
        samples.append(pressure ** 2 * (resonance + friction))
    return samples


def place_event(left, right, samples, start_seconds, dbfs, pan):
    offset = round(start_seconds * SAMPLE_RATE)
    gain = rms_scale(samples, dbfs)
    left_gain = gain * math.sqrt((1 - pan) / 2)
    right_gain = gain * math.sqrt((1 + pan) / 2)
    for index, sample in enumerate(samples, offset):
        left[index] += left_gain * sample
        right[index] += right_gain * sample


def render_pcm():
    rng = random.Random(SEED)
    mid = breeze(rng, 65, 330, -41.0, 0.8)
    side = breeze(rng, 90, 280, -53.0, 2.1)
    left = [center + width for center, width in zip(mid, side)]
    right = [center - width for center, width in zip(mid, side)]

    # Three brief laps, separated by intervals with only the breeze.
    for start, duration, cutoff, pulse, gain, pan in (
        (4.20, 1.54, 510, 2.7, -34.5, -0.24),
        (13.65, 1.13, 450, 3.5, -36.0, 0.13),
        (24.35, 1.83, 570, 2.2, -35.0, -0.10),
    ):
        place_event(left, right, ripple(rng, duration, cutoff, pulse), start, gain, pan)

    for start, duration, frequency, gain, pan in (
        (8.85, 0.55, 112, -38.5, -0.23),
        (21.20, 0.73, 143, -40.0, 0.16),
    ):
        place_event(left, right, wood_rub(rng, duration, frequency), start, gain, pan)

    peak = max(abs(value) for value in chain(left, right))
    attenuation = min(1.0, amplitude(PEAK_CEILING_DBFS) / peak)
    pcm = bytearray()
    factor = attenuation * 32767
    for left_sample, right_sample in zip(left, right):
        pcm.extend(struct.pack("<hh", round(left_sample * factor), round(right_sample * factor)))
    return pcm


def main():
    pcm = render_pcm()
    with OUTPUT.open("xb") as file, wave.open(file, "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(pcm)
    print(f"Created {OUTPUT.name}")


if __name__ == "__main__":
    main()
