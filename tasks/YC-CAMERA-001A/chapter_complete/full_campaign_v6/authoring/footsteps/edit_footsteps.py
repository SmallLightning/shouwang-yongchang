from array import array
from hashlib import sha256
import json
import math
from pathlib import Path
import sys
import wave

ROOT = Path(__file__).resolve().parent
OUT = Path(sys.argv[1])
RATE = 48000
TABLE = {
    "stone": ("stone", "Fission9", 521590, (.10, .71, 1.27, 1.81), 67, 4500, .225, -10.5),
    "wood": ("wood", "OBXJohn", 253090, (.51, 1.30, 4.03, 6.12), 52, 4400, .243, -10.0),
    "soil": ("soil-light", "sturmankin", 278914, (.74, 1.55, 3.11, 3.89), 77, 5850, .233, -11.5),
    "water": ("water", "ChristopherJngs", 861369, (.98, 1.50, 3.65, 4.86), 92, 6650, .273, -11.0),
}
LICENSE = "https://creativecommons.org/publicdomain/zero/1.0/"


def read(path):
    with wave.open(str(path)) as f:
        assert (f.getnchannels(), f.getsampwidth(), f.getframerate()) == (1, 2, RATE)
        signal = array("h", f.readframes(f.getnframes()))
    return [v / 32768 for v in signal]


def write(path, data):
    with wave.open(str(path), "wb") as f:
        f.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        pcm = array("h", (round(max(-.999, min(.999, x)) * 32767) for x in data))
        f.writeframes(pcm.tobytes())


def soften(data, low, high):
    slow, fast = 1 - math.exp(-2 * math.pi * low / RATE), 1 - math.exp(-2 * math.pi * high / RATE)
    base = filtered = 0
    result = []
    for v in data:
        base += (v - base) * slow
        filtered += (v - base - filtered) * fast
        result.append(filtered)
    return result


def contact(data, approximate, seconds, target):
    hop = RATE // 250
    mid = round(approximate * RATE / hop)
    def rms(i):
        chunk = data[i * hop:(i + 1) * hop]
        return math.sqrt(sum(x*x for x in chunk) / hop)
    nearby = range(mid - 8, mid + 7)
    attack = max(nearby, key=rms)
    top = rms(attack)
    onset = attack
    while onset > attack - 18 and rms(onset - 1) > top * .17:
        onset -= 1
    start = max(0, onset * hop - int(.005 * RATE))
    selected = data[start:start + round(seconds * RATE)]
    assert len(selected) == round(seconds * RATE) and top > .002
    mean = sum(selected) / len(selected)
    head = round(.004 * RATE)
    tail = round((.09 if seconds > .25 else .076) * RATE)
    for i, v in enumerate(selected):
        fade = min(1, i / head, (len(selected) - i - 1) / tail)
        selected[i] = (v - mean) * (.5 - .5 * math.cos(math.pi * fade))
    peak = max(abs(v) for v in selected)
    gain = 10 ** (target / 20) / peak
    return [x * gain for x in selected], start / RATE


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    details = []
    for material, (raw, artist, ident, anchors, highpass, lowpass, seconds, peak) in TABLE.items():
        source = ROOT / "source"
        edited = soften(read(source / (raw + ".wav")), highpass, lowpass)
        files = []
        for i, landmark in enumerate(anchors, 1):
            samples, start = contact(edited, landmark, seconds, peak + (.2, -.7, .0, -.45)[i-1])
            filename = f"{material}_{i}.wav"
            write(OUT / filename, samples)
            files.append({"file": filename, "start_s": round(start, 4), "duration_s": seconds,
                          "sha256": sha256((OUT / filename).read_bytes()).hexdigest()})
        details.append({"surface": material, "author": artist, "license": LICENSE,
                        "author_page": f"https://freesound.org/people/{artist}/sounds/{ident}/",
                        "download": (source / (raw + ".url")).read_text(),
                        "download_format": "Freesound public HQ MP3 preview",
                        "download_sha256": sha256((source / (raw + ".mp3")).read_bytes()).hexdigest(),
                        "highpass_hz": highpass, "lowpass_hz": lowpass, "files": files})
    (OUT / "SOURCES.json").write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")
    print("16 processed clips, ordered stone / wood / soil / water")


if __name__ == "__main__":
    main()
