"""Code-generated sound effects (no samples, no licence), placed at the cues the scenes recorded.

Sounds:  pop (a dot appears)   tick (a step / a counter)   whoosh (header swap, big move)
         chime (the payoff)    thud (a failure, a fall)     flip (a label changes)

render(here, scene_names, durs, cover) -> build/sfx.wav (48 kHz stereo), quiet enough to sit under the voice.
"""
import json, pathlib
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
LEVEL = 0.16          # peak of a gain-1 effect, against a voice that peaks around 0.5 before loudnorm
_rng = np.random.default_rng(1)


def _t(d):
    return np.arange(int(d * SR)) / SR


def _norm(x):
    return x / (np.abs(x).max() + 1e-9)


def pop(p=1.0):
    t = _t(0.09)
    f = (620 + 520 * np.exp(-t * 60)) * p
    return _norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 45) * np.minimum(1, t / 0.002))


def tick(p=1.0):
    t = _t(0.035)
    x = np.sin(2 * np.pi * 2300 * p * t) * np.exp(-t * 160)
    return _norm(x) * 0.7


def whoosh(p=1.0):
    t = _t(0.38)
    n = _rng.normal(0, 1, len(t))
    out = np.zeros_like(n)
    for k, c in enumerate(np.linspace(500, 3200, 8) * p):      # a band-pass sweeping upwards
        lo, hi = c / 1.5, min(c * 1.5, SR / 2 - 100)
        seg = sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), n)
        w = np.exp(-((t / t[-1] - k / 7) / 0.22) ** 2)
        out += seg * w
    env = np.sin(np.pi * np.clip(t / t[-1], 0, 1)) ** 1.5
    return _norm(out * env) * 0.55


def chime(p=1.0):
    t = _t(1.1)
    x = sum(a * np.sin(2 * np.pi * f * p * t) * np.exp(-t * d) for f, a, d in
            ((1046.5, 1.0, 3.5), (1568.0, 0.55, 4.5), (2093.0, 0.25, 6.0)))
    return _norm(x * np.minimum(1, t / 0.004)) * 0.8


def thud(p=1.0):
    t = _t(0.3)
    f = (55 + 90 * np.exp(-t * 25)) * p
    return _norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14))


def flip(p=1.0):
    a, b = pop(1.2 * p), pop(1.6 * p)
    out = np.zeros(len(a) + int(0.06 * SR))
    out[:len(a)] += a * 0.8
    out[int(0.06 * SR):int(0.06 * SR) + len(b)] += b
    return _norm(out)


SOUNDS = {"pop": pop, "tick": tick, "whoosh": whoosh, "chime": chime, "thud": thud, "flip": flip}


def render(here, names, durs, cover):
    here = pathlib.Path(here)
    total = cover + sum(durs) + 1.5
    buf = np.zeros((int(total * SR), 2))
    off, count = cover, 0
    for n, d in zip(names, durs):
        f = here / "build" / "cues" / f"{n}.json"
        cues = json.loads(f.read_text())["cues"] if f.exists() else []
        for c in cues:
            if c["s"] not in SOUNDS:
                raise SystemExit(f"{n}: unknown sound '{c['s']}' (have: {', '.join(SOUNDS)})")
            x = SOUNDS[c["s"]](c.get("p", 1.0)) * LEVEL * c.get("g", 1.0)
            i = int((off + c["t"]) * SR)
            x = x[: max(0, len(buf) - i)]
            pan = _rng.uniform(-0.25, 0.25)
            buf[i:i + len(x), 0] += x * np.sqrt(0.5 * (1 - pan)) * 1.414
            buf[i:i + len(x), 1] += x * np.sqrt(0.5 * (1 + pan)) * 1.414
            count += 1
        off += d
    buf = np.clip(buf, -0.95, 0.95)
    wavfile.write(here / "build" / "sfx.wav", SR, (buf * 32767).astype(np.int16))
    return count
