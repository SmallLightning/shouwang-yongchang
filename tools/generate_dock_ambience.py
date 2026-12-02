#!/usr/bin/env python3
"""Procedural prototype ambience for Shouwang Yongchang.
Standard-library only. Reproducible deterministic synthesis; not an AI-generated recording.
"""
import math, random, wave, struct, os
from array import array

SR = 22050
DURATION = 30.0
N = int(SR * DURATION)
random.seed(20261125)

left = [0.0] * N
right = [0.0] * N

def add_mono(signal, gain=1.0, pan=0.0):
    lg = gain * math.sqrt((1.0 - pan) * 0.5)
    rg = gain * math.sqrt((1.0 + pan) * 0.5)
    for i, v in enumerate(signal):
        left[i] += v * lg
        right[i] += v * rg

# Gentle water: layered low-passed noise with slow, irregular amplitude swells.
white = [random.uniform(-1, 1) for _ in range(N)]
lp = 0.0
water = [0.0] * N
for i, x in enumerate(white):
    lp += 0.018 * (x - lp)
    swell = 0.72 + 0.18 * math.sin(2*math.pi*i/(SR*8.7)) + 0.08*math.sin(2*math.pi*i/(SR*3.1))
    water[i] = lp * swell
add_mono(water, 0.30, -0.08)

# Tiny ripples: quiet short noise bursts, spaced irregularly.
for start_s in [1.8, 5.9, 10.7, 16.1, 21.8, 26.0]:
    start = int(start_s * SR)
    length = int(0.65 * SR)
    burst = [0.0] * N
    z = 0.0
    for j in range(length):
        z = 0.10 * (random.uniform(-1,1) - z)
        env = math.sin(math.pi * j / max(1,length-1)) ** 2
        burst[start+j] = z * env
    add_mono(burst, 0.45, random.uniform(-0.7,0.7))

# Soft breeze: broad, very low-level filtered noise.
white2 = [random.uniform(-1, 1) for _ in range(N)]
lp2 = 0.0
wind = [0.0] * N
for i,x in enumerate(white2):
    lp2 += 0.0035 * (x-lp2)
    wind[i] = lp2 * (0.7 + 0.3*math.sin(2*math.pi*i/(SR*13.0)))
add_mono(wind, 0.23, 0.18)

# Distant birds: a few restrained, short rising/falling tonal chirps.
def bird(start_s, freq0, freq1, dur=0.34, pan=0.0, amp=0.045):
    start = int(start_s * SR)
    count = int(dur * SR)
    sig = [0.0] * N
    phase = 0.0
    for j in range(count):
        t = j / SR
        q = j / max(1, count-1)
        freq = freq0 + (freq1-freq0)*q
        phase += 2*math.pi*freq/SR
        env = (math.sin(math.pi*q) ** 1.6)
        sig[start+j] = math.sin(phase) * env * (0.75 + 0.25*math.sin(2*math.pi*7*t)) * amp
    add_mono(sig, 1.0, pan)

bird(3.2, 1850, 2650, 0.30, -0.45)
bird(7.8, 2350, 1950, 0.28, 0.48, 0.038)
bird(13.6, 1700, 2450, 0.38, 0.20, 0.040)
bird(19.3, 2500, 2050, 0.30, -0.25, 0.036)
bird(24.4, 1900, 2600, 0.34, 0.52, 0.040)

# Wooden boat creak: muted low harmonic rubs, not loud impacts.
def creak(start_s, dur=0.52, pan=-0.25):
    start = int(start_s * SR)
    count = int(dur * SR)
    sig = [0.0] * N
    phase = 0.0
    for j in range(count):
        q = j / max(1,count-1)
        freq = 190 + 55*math.sin(math.pi*q)
        phase += 2*math.pi*freq/SR
        env = math.sin(math.pi*q) ** 2
        sig[start+j] = (math.sin(phase) + 0.25*math.sin(phase*2.03)) * env * 0.018
    add_mono(sig, 1.0, pan)

creak(9.4, 0.58, -0.4)
creak(22.0, 0.46, 0.42)

# 0.8 s equal-power crossfade to make the ambient bed loop more smoothly.
fade = int(0.8 * SR)
for j in range(fade):
    q = j / max(1,fade-1)
    a = math.cos(q * math.pi/2)
    b = math.sin(q * math.pi/2)
    i0, i1 = j, N-fade+j
    for ch in (left, right):
        head, tail = ch[i0], ch[i1]
        mixed = tail*a + head*b
        ch[i0] = mixed
        ch[i1] = mixed

# Conservative peak normalization and 16-bit PCM export.
peak = max(max(abs(x) for x in left), max(abs(x) for x in right), 1e-9)
scale = 0.72 / peak
out = bytearray()
for l, r in zip(left, right):
    li = max(-32768, min(32767, int(l*scale*32767)))
    ri = max(-32768, min(32767, int(r*scale*32767)))
    out += struct.pack('<hh', li, ri)

dest = os.path.join(os.path.dirname(__file__), '..', 'assets', 'audio', 'ambience', 'AUD-001_dock_morning_ambience_v01.wav')
dest = os.path.abspath(dest)
os.makedirs(os.path.dirname(dest), exist_ok=True)
with wave.open(dest, 'wb') as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes(out)
print(f'created={dest}')
print(f'duration={DURATION:.1f}s sample_rate={SR} channels=2 bit_depth=16')
print(f'peak_before_normalize={peak:.6f} output_peak_target=0.72')
