"""Soft, code-generated music bed -> music.wav (48 kHz stereo).
Everything is synthesised here from oscillators and noise: no samples, no third-party audio, no licence.
A minor, 96 bpm: warm detuned pads (Am F C G), a soft pluck arpeggio, sub bass, a gentle kick and hats.
make(here, total): length = the whole video. The level is set low; the build ducks it under the voice.
"""
import pathlib
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve

SR, BPM = 48000, 96
BEAT = 60 / BPM
BAR = 4 * BEAT
rng = np.random.default_rng(3)


def lp(x, f, o=2):
    return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x, axis=0)


def hp(x, f, o=2):
    return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x, axis=0)


_tab = {}


def saw(f, n):
    nh = int(min(40, 8000 / f))
    if nh not in _tab:
        ph = np.linspace(0, 1, 4096, endpoint=False)
        _tab[nh] = sum(np.sin(2 * np.pi * k * ph) / k for k in range(1, nh + 1)) * (2 / np.pi)
    ph = (rng.random() + f * np.arange(n) / SR) % 1.0
    return np.interp(ph * 4096, np.arange(4096), _tab[nh], period=4096)


def nf(m):
    return 440 * 2 ** ((m - 69) / 12)


def env(n, a, r):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.clip((n / SR - t) / r, 0, 1)


def place(buf, sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    sig = sig[: len(buf) - i]
    buf[i:i + len(sig), 0] += sig * gain * np.sqrt(0.5 * (1 - pan)) * 1.414
    buf[i:i + len(sig), 1] += sig * gain * np.sqrt(0.5 * (1 + pan)) * 1.414




def make(here, total):
    global rng
    rng = np.random.default_rng(3)
    here = pathlib.Path(here)
    TOTAL = total + 0.3
    N = int(TOTAL * SR)
    CHORDS = [(45, [57, 60, 64, 67]), (41, [53, 57, 60, 64]), (48, [55, 60, 64, 67]), (43, [55, 59, 62, 67])]  # Am7 Fmaj7 C G
    pad, pluck, low, drums = (np.zeros((N + SR, 2)) for _ in range(4))
    nbars = int(np.ceil(TOTAL / BAR))

    for b in range(nbars):
        t0 = b * BAR
        root, tones = CHORDS[b % 4]
        # pad: detuned saws, soft lowpass, slow attack
        n = int((BAR + 0.6) * SR)
        s = np.zeros(n)
        for m in tones:
            for det in (-0.08, 0.08):
                s += saw(nf(m + det), n) * 0.10
        place(pad, lp(s, 1100) * env(n, 0.5, 0.6), t0, 1.0)
        # sub bass: sine on the root
        n = int(BAR * SR)
        tt = np.arange(n) / SR
        place(low, np.sin(2 * np.pi * nf(root - 12) * tt) * env(n, 0.05, 0.3) * 0.35, t0)
        # pluck arpeggio in 8ths (from bar 1)
        if b >= 1:
            arp = [tones[0], tones[2], tones[1] + 12, tones[3], tones[2] + 12, tones[3], tones[1] + 12, tones[2]]
            for i, m in enumerate(arp):
                n = int(0.6 * SR)
                tt = np.arange(n) / SR
                f = nf(m)
                tone = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 7) * np.minimum(1, tt / 0.004)
                place(pluck, tone * 0.16, t0 + i * BEAT / 2, pan=0.35 if i % 2 else -0.35)
        # soft kick on 1 and 3, closed hats on the off-beats (from bar 1)
        if b >= 1:
            for k in (0, 2):
                n = int(0.35 * SR)
                tt = np.arange(n) / SR
                f = 50 + 70 * np.exp(-tt * 30)
                kick = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
                place(drums, kick * 0.45, t0 + k * BEAT)
            for k in range(4):
                n = int(0.05 * SR)
                hat = hp(rng.normal(0, 1, n), 7000) * np.exp(-np.arange(n) / SR * 80)
                place(drums, hat * 0.05, t0 + k * BEAT + BEAT / 2, pan=0.2)

    # a little room on the pad and plucks
    ir_n = int(1.2 * SR)
    ir = rng.normal(0, 1, ir_n) * np.exp(-np.arange(ir_n) / SR * 4.0)
    ir /= np.sqrt((ir ** 2).sum())
    wet = np.stack([fftconvolve(pad[:, c] + pluck[:, c], ir)[: len(pad)] for c in range(2)], axis=1)
    mix = pad + pluck + low + drums + 0.35 * wet
    mix = mix[:N]

    # fade in 1.0 s, fade out 1.5 s, then set a quiet level (RMS about -33 dBFS)
    fade = np.ones(N)
    fade[: int(1.0 * SR)] = np.linspace(0, 1, int(1.0 * SR))
    fade[-int(1.5 * SR):] = np.linspace(1, 0, int(1.5 * SR))
    mix *= fade[:, None]
    mix *= 0.022 / np.sqrt((mix ** 2).mean())
    mix = np.clip(mix, -0.95, 0.95)
    wavfile.write(here / "music.wav", SR, (mix * 32767).astype(np.int16))
    return TOTAL
