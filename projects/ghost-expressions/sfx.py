"""ghost-expressions score + SFX (7.6 s), numpy only.

Harmony carries the joke: shy/sob setup on the royal road IV-V-iii-vi (C major) in a muffled
music box, never resolving; a near-silent stop beat; the laugh lands V->I on the frame the ^^ eyes
appear (5.0 s) with a bouncy 150 BPM groove. SFX follow references/music-and-sfx.md cue map.
"""
import sys

import numpy as np
import soundfile as sf

SR = 48000
END = 7.6
N = int(END * SR)
BPM = 150
BEAT = 60 / BPM
SHY0, PEEK0, SOB0, LAUGH0, JOY0 = 1.0, 2.8, 3.6, 5.0, 6.1
rng = np.random.default_rng(3)


def t_(d):
    return np.arange(int(d * SR)) / SR


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env(n, a=0.004, d=0.2, s=0.0, r=0.03):
    e = np.full(n, s, dtype=float)
    na, nd, nr = max(1, int(a * SR)), int(d * SR), int(r * SR)
    na = min(na, n)
    e[:na] = np.linspace(0, 1, na)
    if na < n:
        k = min(nd, n - na)
        e[na:na + k] = np.linspace(1, s, k) if k else e[na:na + k]
    if 0 < nr < n:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


class Bus:
    def __init__(self):
        self.x = np.zeros(N)

    def add(self, s, at, g=1.0):
        i = int(round(at * SR))
        if i >= N or i < 0:
            return
        j = min(N, i + len(s))
        self.x[i:j] += g * s[:j - i]


def musicbox(m, d=0.9):
    tt = t_(d)
    f = midi(m)
    s = np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 3.01 * tt) * np.exp(-tt * 9)
    return s * env(len(tt), 0.002, d, 0.0, 0.05) * np.exp(-tt * 2.5)


def pad(ms, d):
    tt = t_(d)
    s = sum(np.sin(2 * np.pi * midi(m) * tt + 0.3 * np.sin(2 * np.pi * 5 * tt)) for m in ms) / len(ms)
    return s * env(len(tt), 0.15, d, 1.0, 0.2)


def pluck(m, d=0.25, bright=6.0):
    tt = t_(d)
    f = midi(m)
    s = sum(np.sin(2 * np.pi * f * k * tt) / k * np.exp(-tt * bright * k) for k in (1, 2, 3, 4))
    return s * env(len(tt), 0.002, d, 0.0, 0.02)


def kick():
    tt = t_(0.28)
    f = 48 + 110 * np.exp(-tt * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-tt * 11)


def clap():
    tt = t_(0.16)
    n = rng.standard_normal(len(tt))
    return (n - lp(n, 900)) * np.exp(-tt * 28)


def hat():
    tt = t_(0.05)
    n = rng.standard_normal(len(tt))
    return (n - lp(n, 6000)) * np.exp(-tt * 80)


def sweep(f0, f1, d, a=0.01):
    tt = t_(d)
    f = f0 * (f1 / f0) ** (tt / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(tt), a, d, 1.0, 0.03)


def glint(f=2700):
    tt = t_(0.22)
    return (np.sin(2 * np.pi * f * tt) + 0.6 * np.sin(2 * np.pi * f * 1.52 * tt)) * np.exp(-tt * 18)


def droplet(f):
    tt = t_(0.12)
    ff = f * (1 + 0.6 * np.exp(-tt * 40))
    return np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-tt * 30)


def cloth():
    tt = t_(0.09)
    return lp(rng.standard_normal(len(tt)), 700) * np.exp(-tt * 40) * 3


def slide_down(f0, d):
    tt = t_(d)
    f = f0 * 2 ** (-(7 / 12) * tt / d) * (1 + 0.012 * np.sin(2 * np.pi * 6 * tt))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(tt), 0.03, d, 1.0, 0.08)


def main(out):
    mus, sfx = Bus(), Bus()
    C = 60
    # ---- 0-1.0 idle: music box on I (C), soft
    for i, m in enumerate((72, 76, 79, 76)):
        mus.add(musicbox(m), 0.0 + i * BEAT, 0.22)
    # ---- 1.0-4.6 half-time setup on IV-V-iii-vi, muffled music box + pad (never resolves)
    prog = [(1.0, [65, 69, 72, 76], [77, 76, 72]),   # IVmaj7
            (1.8, [67, 71, 74, 77], [79, 77, 74]),   # V7
            (2.6, [64, 67, 71, 74], [76, 74, 71]),   # iii7
            (3.6, [57, 60, 64, 67], [72, 71, 69])]   # vi7 (sob)
    for k, (t0, ch, mel) in enumerate(prog):
        d = (prog[k + 1][0] if k + 1 < len(prog) else 4.6) - t0
        mus.add(lp(pad(ch, d), 1400), t0, 0.16)
        for j, m in enumerate(mel):
            mus.add(musicbox(m, 0.8), t0 + j * (d / 3), 0.2)
    # sob: bass on A, slow
    mus.add(lp(pad([45], 1.0), 300), 3.6, 0.25)
    # ---- 4.6-5.0 stop beat: near silence (just a breath riser)
    n = rng.standard_normal(int(0.4 * SR))
    mus.add((n - lp(n, 3000)) * np.linspace(0, 1, len(n)) ** 2, 4.6, 0.05)
    # ---- 5.0 drop: V->I resolution, bouncy 150 BPM groove to the end
    mus.add(pad([55, 59, 62, 65], 0.2), 4.8, 0.12)          # G7 pickup
    groove_ch = [([60, 64, 67, 72], 48), ([65, 69, 72, 77], 53), ([67, 71, 74, 79], 55), ([60, 64, 67, 72], 48)]
    b = 0
    tt = LAUGH0
    while tt < END - 0.05:
        ch, bass = groove_ch[(b // 4) % 4]
        mus.add(kick(), tt, 0.55)
        if b % 2 == 1:
            mus.add(clap(), tt, 0.22)
        mus.add(hat(), tt + BEAT / 2, 0.08)
        mus.add(pluck(bass, 0.3, 4.0), tt, 0.35)
        mus.add(pluck(bass + 12, 0.18, 5.0), tt + BEAT / 2, 0.18)
        for m in ch:  # offbeat bright stab
            mus.add(pluck(m, 0.16, 9.0), tt + BEAT / 2, 0.06)
        b += 1
        tt += BEAT
    # hook melody (steps + one leap of a 6th on the key note, repeated)
    hook = [(0, 72), (1, 74), (2, 76), (3, 74), (4, 72), (4.5, 81), (5, 79), (6, 81), (6.5, 79), (7, 76)]
    for bb, m in hook:
        mus.add(pluck(m, 0.3, 3.0) + 0.4 * pluck(m + 12, 0.3, 6.0), LAUGH0 + bb * BEAT, 0.16)
    # crash on the drop
    cn = rng.standard_normal(int(1.2 * SR))
    mus.add((cn - lp(cn, 5000)) * np.exp(-t_(1.2) * 3.5), LAUGH0, 0.14)

    # ---- SFX (placed on the visual frames)
    sfx.add(sweep(600, 1400, 0.14), SHY0, 0.10)                 # blush rises 뿅
    sfx.add(glint(2700), SHY0 + 0.15, 0.10)                      # /// hatch pops
    sfx.add(glint(4100), SHY0 + 0.25, 0.08)
    sfx.add(cloth(), SHY0 + 0.4, 0.25)                           # hands cover eyes 폭
    sfx.add(pluck(79, 0.2, 7.0), PEEK0, 0.25)                    # peek 삐꼼
    sfx.add(pluck(84, 0.2, 7.0), PEEK0 + 0.55, 0.18)             # hands close again
    sfx.add(droplet(1800), PEEK0 + 0.15, 0.18)                   # sweat 또르륵
    sfx.add(droplet(1300), PEEK0 + 0.3, 0.14)
    sfx.add(slide_down(880, 0.8), SOB0, 0.09)                    # sob slide whistle
    tt = SOB0 + 0.2
    while tt < LAUGH0 - 0.4:                                     # tears 똑 똑 on 8ths
        sfx.add(droplet(900 + 400 * rng.random()), tt, 0.16)
        tt += BEAT / 2
    for i in range(6):                                           # giggle chirps 까르르
        sfx.add(sweep(900 + 140 * i, 1500 + 160 * i, 0.06), LAUGH0 + 0.02 + i * BEAT / 4, 0.07)
    for i, m in enumerate((84, 88, 91, 96, 100, 103)):           # sparkle shimmer
        sfx.add(glint(midi(m)), LAUGH0 + 0.1 + i * BEAT / 8, 0.05)
    tt = JOY0 + 0.2
    while tt < END - 0.2:                                        # joy tears
        sfx.add(droplet(1100 + 500 * rng.random()), tt, 0.10)
        tt += BEAT
    for i, m in enumerate((91, 96, 100, 103)):
        sfx.add(glint(midi(m)), JOY0 + i * BEAT / 8, 0.05)

    mix = mus.x + sfx.x
    # gentle bus glue + loudness to about -14 LUFS (RMS proxy), peak cap
    mix = np.tanh(mix * 1.4) / 1.4
    rms = np.sqrt(np.mean(mix ** 2))
    mix *= 10 ** (-16.2 / 20) / (rms + 1e-9)   # measured: -15.0 RMS gave -12.8 LUFS
    pk = np.max(np.abs(mix))
    if pk > 0.89:
        mix *= 0.89 / pk
    st = np.stack([mix, mix], axis=1)
    sf.write(out, st, SR)
    print('wrote', out, 'peak', round(float(np.max(np.abs(mix))), 3))


if __name__ == '__main__':
    main(sys.argv[1])
