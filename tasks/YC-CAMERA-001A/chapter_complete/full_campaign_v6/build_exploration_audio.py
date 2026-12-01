"""Build original V6 close action Foley as dry, deterministic 48 kHz PCM."""

from array import array
import math
from pathlib import Path
import random
import wave


RATE = 48000
OUT = Path(__file__).resolve().parent / "sfx/exploration"


def silence(seconds):
    return [0.0] * round(seconds * RATE)


def add(dst, signal, when=0, gain=1):
    start = round(when * RATE)
    for i, value in enumerate(signal[:len(dst) - start], start):
        dst[i] += value * gain


def grain(rng, seconds, low, high, decay, attack=.003):
    """A short, shaped band of noise for leather, air, sand or water."""
    a = 1 - math.exp(-2 * math.pi * low / RATE)
    b = 1 - math.exp(-2 * math.pi * high / RATE)
    lo = hi = 0.0
    out = silence(seconds)
    for i in range(len(out)):
        t = i / RATE
        value = rng.uniform(-1, 1)
        lo += (value - lo) * a
        hi += (value - hi) * b
        shape = min(1, t / attack) * math.exp(-t / decay)
        out[i] = (hi - lo) * shape
    return out


def resonant(seconds, frequency, decay, shift=0):
    out = silence(seconds)
    for i in range(len(out)):
        t = i / RATE
        phase = frequency * t + .5 * shift * t * t
        out[i] = math.sin(2 * math.pi * phase) * min(1, t / .002) * math.exp(-t / decay)
    return out


def landing(surface, seed):
    rng = random.Random(seed)
    x = silence(.31)
    pressure = 1.42
    jitter = rng.uniform(.90, 1.12)
    if surface == "stone":
        add(x, grain(rng, .09, 800, 5200, .014), .004, .73)
        add(x, resonant(.10, 137 * jitter, .023, -180), .004, .36 * pressure)
        add(x, grain(rng, .065, 360, 2700, .021), .039 * jitter, .39)
        for i in range(3):
            add(x, grain(rng, .015, 1600, 5600, .005), .046 + i * .008 + rng.uniform(0,.004), .15 - i * .035)
    elif surface == "wood":
        add(x, grain(rng, .075, 360, 3500, .015), .003, .69)
        for hz, amp, tail in ((119,.38,.043),(218,.19,.033),(393,.12,.025)):
            add(x, resonant(.18, hz * jitter, tail), .004, amp * pressure)
        add(x, grain(rng, .05, 500, 2400, .014), .061 * jitter, .25)
    elif surface == "soil":
        add(x, resonant(.10, 83 * jitter, .022, -95), .005, .34 * pressure)
        add(x, grain(rng, .07, 120, 1750, .017), .004, .61)
        for i in range(11):
            add(x, grain(rng, .028, 540, 2800, .008), .015 + i * .006 + rng.uniform(0,.012), rng.uniform(.10,.27))
    else:
        add(x, grain(rng, .13, 280, 5500, .035), .005, .75)
        for i in range(13):
            t = .014 + i * .011 + rng.uniform(0,.012)
            hz = rng.uniform(425, 975)
            add(x, resonant(.052, hz, rng.uniform(.007,.013), -hz * 6), t, .15 * math.exp(-i / 7))
            add(x, grain(rng, .025, 1250, 5900, .008), t, rng.uniform(.06,.19))
        add(x, resonant(.11, 128 * jitter, .028, -180), .008, .13 * pressure)
    add(x, grain(rng, .125, 260, 3400, .029, .007), .038, .29)
    add(x, resonant(.12, 74 * jitter, .028, -92), .002, .26)
    return x


def sword(chain):
    rng = random.Random(720 + chain)
    x = silence(.23 + chain * .01)
    low, high = ((410, 5100), (310, 4500), (610, 6300))[chain - 1]
    body = grain(rng, .19, low, high, .038, .019)
    # The air rises quickly to a brief peak, then narrows into a dry tail.
    for i, value in enumerate(body):
        t = i / RATE
        body[i] = value * min(1, t / .024) * (1 + .18 * math.sin(2 * math.pi * (12 * t + 16 * t * t)))
    add(x, body, .002)
    add(x, grain(rng, .088, 1050, high + 1700, .018, .013), .013, .48)
    add(x, grain(rng, .104, 150, 2300, .026, .009), .003, .40 if chain != 3 else .28)
    return x


def cloth(dodge):
    rng = random.Random(501 if dodge else 502)
    x = silence(.19 if dodge else .145)
    add(x, grain(rng, .125, 260, 3700, .024, .009), .002, .75)
    add(x, grain(rng, .060, 540, 2950, .015, .005), .024 if dodge else .016, .47)
    if dodge:
        add(x, grain(rng, .062, 270, 2310, .019), .064, .31)
    return x


def write(name, data, peak_db):
    # Fade only the tail so onset stays aligned with the physical cue.
    tail = round(.014 * RATE)
    for i in range(tail):
        data[-tail + i] *= 1 - (i + 1) / tail
    mean = sum(data) / len(data)
    peak = max(abs(v - mean) for v in data)
    scale = 32767 * 10 ** (peak_db / 20) / peak
    pcm = array("h", (round((value - mean) * scale) for value in data))
    pcm[-1] = 0
    with wave.open(str(OUT / (name + ".wav")), "wb") as file:
        file.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        file.writeframes(pcm.tobytes())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for i, surface in enumerate(("stone", "wood", "soil", "water")):
        write(f"land_{surface}", landing(surface, 600 + i), -8)
    for chain in range(1, 4):
        write(f"swing_{chain}", sword(chain), -8)
    write("takeoff", cloth(False), -13)
    write("dodge", cloth(True), -11)


if __name__ == "__main__":
    main()
