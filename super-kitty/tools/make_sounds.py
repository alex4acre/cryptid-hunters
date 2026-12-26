"""Makes everything in sounds/ and voice/. Only needed to change them, never on the Pi.

    apt install libttspico-utils ffmpeg ; pip install numpy
    python3 tools/make_sounds.py [music] [effects] [voice]

To use your own voice instead, record over any voice/<name>.ogg. What each one
says is in voice_lines.json. Running "voice" again leaves files that exist.
"""
import json
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
RATE = 32000
NAMES = ["Luna", "Sparkle", "Peanut", "Cookie", "Daisy", "Pepper", "Mittens", "Star", "Rosie", "Bubbles",
         "Ginger", "Snowball"]
rng = np.random.default_rng(4)


def save(name, data, loud=0.8):
    data = np.asarray(data, float)
    data = data / max(1e-9, np.abs(data).max()) * loud
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        with wave.open(f.name, "wb") as w:
            w.setnchannels(1), w.setsampwidth(2), w.setframerate(RATE)
            w.writeframes((data * 32767).astype("<i2").tobytes())
        ogg(f.name, HERE / "sounds" / (name + ".ogg"))


def ogg(src, dst, filters=None):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), *(["-af", filters] if filters else []),
                    "-map_metadata", "-1", "-ar", str(RATE), "-c:a", "libvorbis", "-q:a", "3", str(dst)], check=True)


def t(sec):
    return np.arange(int(sec * RATE)) / RATE


def hz(note):
    """C4, F#5 ..."""
    step = "C C# D D# E F F# G G# A A# B".split().index(note[:-1])
    return 440 * 2 ** ((step - 9) / 12 + int(note[-1]) - 4)


def pluck(f, sec, bright=0.35, fall=5.0):
    x = t(sec)
    tone = np.sin(2 * np.pi * f * x) + bright * np.sin(4 * np.pi * f * x) * np.exp(-4 * x) \
        + bright / 2 * np.sin(8 * np.pi * f * x) * np.exp(-12 * x)
    return tone * np.exp(-fall * x) * np.minimum(1, x * 200) * np.minimum(1, (sec - x) * 60)


def glide(f0, f1, sec, fall=3.0):
    x = t(sec)
    f = f0 * (f1 / f0) ** (x / sec)
    return np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-fall * x) * np.minimum(1, x * 200) \
        * np.minimum(1, (sec - x) * 80)


def seq(notes, step, sec=0.5, **kw):
    out = np.zeros(int((len(notes) * step + sec) * RATE) + 9)
    for i, n in enumerate(notes):
        if n:
            p = pluck(hz(n), sec, **kw)
            at = int(i * step * RATE)
            out[at:at + len(p)] += p
    return out


def noise(sec, smooth, fall):
    x = t(sec)
    n = np.convolve(rng.standard_normal(len(x)), np.ones(smooth) / smooth, "same")
    return n * np.exp(-fall * x) * np.minimum(1, x * 100) * np.minimum(1, (sec - x) * 80)


def effects():
    save("pick", seq(["E5", "A5"], .07, .25), .5)
    save("move", pluck(hz("E5"), .12, fall=18), .3)
    save("ok", seq(["C5", "G5"], .08, .3), .5)
    save("jump", glide(280, 720, .22, 5), .4)
    save("bounce", glide(180, 820, .4, 4), .5)
    save("flip", noise(.12, 6, 22), .35)
    save("match", seq(["C5", "E5", "G5", "C6"], .08, .4), .55)
    save("oops", seq(["E4", "D4"], .14, .3), .35)
    save("scrub", noise(.2, 12, 9), .4)
    save("pop", glide(500, 1300, .09, 10), .4)
    save("plop", glide(420, 130, .18, 9), .55)
    save("squeak", np.concatenate([glide(1500, 2300, .1, 3), np.zeros(1200), glide(1700, 2500, .13, 4)]), .3)
    save("win", np.concatenate([seq(["C5", "C5", "C5", "E5", "G5", None, "E5", "G5"], .12, .3),
                                sum(pluck(hz(n), 1.2, fall=2.5) for n in ("C5", "E5", "G5", "C6"))]), .6)
    save("rainbow", seq("C5 D5 E5 G5 A5 C6 D6 E6 G6".split(), .08, .9, fall=3), .5)
    # A little meow: a buzz with a vowel that opens and closes
    x = t(.55)
    f = 520 + 260 * np.sin(np.pi * np.minimum(1, x / .5)) - 120 * x
    phase = 2 * np.pi * np.cumsum(f) / RATE
    mouth = np.sin(np.pi * x / .55)
    meow = sum(np.sin(k * phase) * np.exp(-((k * f - (900 + 900 * mouth)) / 800) ** 2) for k in range(1, 8))
    save("meow", meow * mouth ** .6, .45)
    for i, n in enumerate(("C5", "E5", "G5", "C6")):      # the four birds
        x = t(.5)
        f = hz(n) * (1 + .012 * np.sin(2 * np.pi * 9 * x))
        p = 2 * np.pi * np.cumsum(f) / RATE
        save(f"bird{i}", (np.sin(p) + .25 * np.sin(2 * p)) * np.minimum(1, x * 60) * np.minimum(1, (.5 - x) * 8), .5)


def tune(name, beat, melody, chords, drum=True, loud=.6):
    """melody: notes one per half beat, - holds. chords: one per two beats."""
    half = beat / 2
    total = int(len(melody) * half * RATE)
    out = np.zeros(total)

    def put(at, sound, vol):        # notes at the end ring into the start, so the loop has no gap
        idx = (int(at * RATE) + np.arange(len(sound))) % total
        np.add.at(out, idx, sound * vol)

    for i, n in enumerate(melody):
        if n in "-.":
            continue
        length = 1
        while i + length < len(melody) and melody[i + length] == "-":
            length += 1
        put(i * half, pluck(hz(n), length * half + .35, fall=3.2), .5)
    triads = {"C": "C3 E4 G4", "F": "F3 F4 A4", "G": "G3 D4 G4", "Am": "A3 E4 A4", "Dm": "D3 D4 F4", "Em": "E3 E4 G4",
              "D": "D3 D4 F#4", "Bm": "B3 D4 F#4", "A": "A3 C#4 E4"}
    for i, c in enumerate(chords):
        low, *high = triads[c].split()
        put(i * beat * 2, pluck(hz(low), beat * 1.6, .5, 2.5), .45)
        put(i * beat * 2 + beat, pluck(hz(low), beat, .5, 4), .25)
        for j in range(4):
            put((i * 4 + j) * half, pluck(hz(high[j % 2]), .3, .2, 8), .16)
    if drum:
        for i in range(len(melody)):
            put(i * half, noise(.05, 1, 60), .05 if i % 2 else .02)
            if i % 4 == 2:
                put(i * half, noise(.12, 5, 25), .2)
    assert len(chords) * 4 == len(melody), (name, len(chords) * 4, len(melody))
    save(name, out, loud)


def music():
    tune("map", .44,
         ("E5 - G5 E5 C5 - D5 E5 F5 - A5 F5 D5 - . . E5 - G5 E5 A5 - G5 E5 D5 - E5 D5 G4 - . . "
          "C5 - E5 C5 A4 - C5 E5 F5 - A5 G5 F5 - E5 D5 E5 - G5 C6 B5 - G5 D5 C5 - E5 G5 C5 - . .").split(),
         "C C F Dm C Am G G Am Am F Dm C G C C".split())
    tune("play", .38,
         ("G4 B4 D5 B4 G5 - D5 - C5 E5 G5 E5 D5 - B4 - A4 C5 E5 C5 D5 - B4 G4 A4 - B4 A4 D5 - . . "
          "G4 B4 D5 B4 G5 - D5 - C5 E5 G5 E5 D5 - B4 - C5 B4 A4 C5 B4 - D5 - A4 B4 A4 F#4 G4 - . .").split(),
         "G G C G Am G D D G G C G Am G D G".split())
    tune("home", .52,
         ("G4 - C5 - E5 - D5 C5 A4 - C5 - F5 - E5 D5 G4 - C5 - E5 - G5 E5 D5 - - - . . . . "
          "A5 - G5 - E5 - C5 - F5 - E5 - D5 - A4 - B4 - D5 - G5 - F5 D5 C5 - - - . . . .").split(),
         "C C F F C C G G Am C F Dm G G C C".split(), drum=False)
    tune("party", .3,
         ("C5 C5 E5 G5 A5 - G5 - E5 E5 G5 E5 D5 - . . F5 F5 A5 F5 E5 - C5 - D5 E5 D5 B4 C5 - . . "
          "G5 G5 A5 G5 C6 - G5 - A5 A5 G5 E5 F5 - . . E5 F5 G5 E5 A5 - F5 - G5 F5 D5 B4 C5 - . .").split(),
         "C C C G F C G C C C F F C F G C".split())


def voice():
    lines = json.loads((HERE / "voice_lines.json").read_text())
    for n in NAMES:
        lines["name_" + n.lower()] = n + "!"
        lines["hello_" + n.lower()] = f"Hello, {n}!"
    for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        lines["letter_" + c.lower()] = c
    for key, text in lines.items():
        out = HERE / "voice" / (key + ".ogg")
        if out.exists():
            continue
        rat = key in ("end2", "end4")
        with tempfile.NamedTemporaryFile(suffix=".wav") as f:
            said = f'<pitch level="{170 if rat else 118}"><speed level="92">{text}</speed></pitch>'
            subprocess.run(["pico2wave", "-l", "en-US", "-w", f.name, said], check=True)
            ogg(f.name, out, "silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
                "silenceremove=start_periods=1:start_threshold=-50dB,areverse,dynaudnorm=p=0.9:m=8,apad=pad_dur=0.1")


if __name__ == "__main__":
    for part in sys.argv[1:] or ["music", "effects", "voice"]:
        {"music": music, "effects": effects, "voice": voice}[part]()
