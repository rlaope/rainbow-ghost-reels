"""ghost-kaltoe score: bouncy kawaii pop, 150 BPM, C major, 20.8 s, written in code.

Grid matches scene.py: intro 0-3.2 (2 bars, music box + crouch riser), drop 3.2,
sections every 2 bars (6.4, 9.6, 12.8, 16.0), clock-spin riser 12.8-16.0, final chorus 16.0-20.8.
"""
import numpy as np
import soundfile as sf

SR = 48000
BPM = 150
BEAT = 60 / BPM
BAR = 4 * BEAT
END = 20.8
N = int(END * SR)
rng = np.random.default_rng(7)


def t_(d):
    return np.arange(int(d * SR)) / SR


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env_adsr(n, a=0.005, d=0.12, s=0.5, r=0.08):
    e = np.ones(n) * s
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    na = max(1, min(na, n))
    e[:na] = np.linspace(0, 1, na)
    if na + nd < n:
        e[na:na + nd] = np.linspace(1, s, nd)
    if nr < n:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def lowpass(x, fc):
    # one-pole, applied twice
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    for _ in range(2):
        acc = 0.0
        for i in range(len(x)):
            acc = (1 - a) * x[i] + a * acc
            y[i] = acc
        x = y.copy()
    return y


class Bus:
    def __init__(self):
        self.x = np.zeros(N)

    def add(self, sig, at, gain=1.0):
        i = int(round(at * SR))
        if i >= N:
            return
        j = min(N, i + len(sig))
        self.x[i:j] += gain * sig[: j - i]


# ---------------------------------------------------------------- instruments
def kick():
    t = t_(0.32)
    f = 50 + 110 * np.exp(-t * 32)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 9) + 0.25 * np.sin(ph * 2) * np.exp(-t * 40)


def clap():
    t = t_(0.22)
    n = rng.standard_normal(len(t))
    e = np.exp(-t * 26)
    for k in (0.0, 0.011, 0.022):
        e += 0.6 * np.exp(-np.maximum(t - k, 0) * 120) * (t >= k)
    hp = n - np.concatenate([[0], n[:-1]])
    return hp * e * 0.35


def hat(open_=False):
    t = t_(0.18 if open_ else 0.05)
    n = rng.standard_normal(len(t))
    hp = n - 0.95 * np.concatenate([[0], n[:-1]])
    return hp * np.exp(-t * (18 if open_ else 90)) * 0.18


def bass(m, d):
    t = t_(d)
    f = midi(m)
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 8)
    return x * env_adsr(len(t), 0.004, 0.15, 0.7, 0.04)


def pluck(m, d, bright=1.0):
    t = t_(d)
    f = midi(m)
    x = np.zeros_like(t)
    for h in range(1, 9):
        x += ((-1) ** (h + 1)) / h * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (3 + h * 2.2 / bright))
    x += 0.15 * np.sin(2 * np.pi * f * 1.003 * t)
    return x * env_adsr(len(t), 0.003, 0.2, 0.35, 0.05) * 0.45


def square_lead(m, d):
    t = t_(d)
    f = midi(m) * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * t) * np.clip(t * 4, 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.zeros_like(t)
    for h in (1, 3, 5, 7, 9):
        x += np.sin(ph * h) / h
    return x * env_adsr(len(t), 0.006, 0.08, 0.6, 0.04) * 0.28


def bell(m, d=0.9):
    t = t_(d)
    f = midi(m)
    mod = np.sin(2 * np.pi * f * 3.5 * t) * 2.2 * np.exp(-t * 6)
    return np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 4.5) * 0.3


def pad(ms, d):
    t = t_(d)
    x = np.zeros_like(t)
    for m in ms:
        for det in (-0.006, 0.0, 0.006):
            x += np.sin(2 * np.pi * midi(m) * (1 + det) * t + rng.uniform(0, 6))
    return x / (3 * len(ms)) * env_adsr(len(t), 0.25, 0.3, 0.8, 0.3)


def riser(d, f0=300, f1=2400):
    t = t_(d)
    f = f0 * (f1 / f0) ** (t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    n = rng.standard_normal(len(t))
    nb = lowpass(n, 2500) * 0.6
    return (0.25 * np.sin(ph) + nb * (t / d)) * (t / d) ** 1.5 * 0.5


def crash():
    t = t_(1.6)
    n = rng.standard_normal(len(t))
    hp = n - 0.9 * np.concatenate([[0], n[:-1]])
    return hp * np.exp(-t * 2.6) * 0.16


# ---------------------------------------------------------------- song
drums, bassb, chords, lead, fx = Bus(), Bus(), Bus(), Bus(), Bus()
DROP = 3.2
# I - V - vi - IV in C, one chord per bar
PROG = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]

# hook melody (2 bars, 8th-note grid; None = rest), sung-like "칼-퇴-한-다 칼-퇴-한-다"
HOOK = [72, 72, 76, None, 74, 72, 74, None, 76, 76, 79, None, 77, 76, 74, 72]
HOOK2 = [72, 72, 76, None, 74, 72, 67, None, 69, 72, 74, 76, 74, None, 72, None]

# intro: music box on bells + a soft pad, crouch riser into the drop
intro_notes = [79, 76, 72, 76, 79, 81, 79, None, 77, 74, 71, 74, 77, 79, 77, None]
for i, m in enumerate(intro_notes):
    if m:
        fx.add(bell(m, 0.8), i * BEAT / 2, 0.55)
chords.add(pad([60, 64, 67], BAR), 0.0, 0.35)
chords.add(pad([59, 62, 67], BAR), BAR, 0.35)
fx.add(riser(1.0, 400, 3200), DROP - 1.0, 0.5)
fx.add(clap(), DROP - BEAT / 2, 0.5)
fx.add(clap(), DROP - BEAT / 4, 0.7)

nbars = int(round((END - DROP) / BAR))  # 11 bars of groove
for b in range(nbars):
    t0 = DROP + b * BAR
    root, tri = PROG[b % 4]
    sec = int((t0 - DROP) // (2 * BAR))  # 0:A 1:B 2:C 3:D 4..:E
    last = b == nbars - 1
    # drums
    for k in range(4):
        tb = t0 + k * BEAT
        drums.add(kick(), tb, 0.95)
        if k in (1, 3):
            drums.add(clap(), tb, 0.85)
        for h in range(2):
            drums.add(hat(open_=(h == 1 and sec >= 2)), tb + h * BEAT / 2, 0.8)
        if sec in (1, 4):
            drums.add(hat(), tb + BEAT * 0.75, 0.5)
    # bass: root on 8ths with octave pop
    for e in range(8):
        m = root - 12 + (12 if e % 2 == 1 and sec != 1 else 0)
        bassb.add(bass(m, BEAT / 2 * 0.9), t0 + e * BEAT / 2, 0.55)
    # chords: offbeat plucks
    for k in range(4):
        for m in tri:
            chords.add(pluck(m, BEAT * 0.45, 0.8), t0 + k * BEAT + BEAT / 2, 0.32)
    # lead
    if sec == 3:
        pass  # clock-spin: lead drops out, riser + bells
    else:
        mel = HOOK if (b // 2) % 2 == 0 else HOOK2
        half = (b % 2) * 8
        for e in range(8):
            m = mel[half + e]
            if m is None:
                continue
            d = BEAT / 2 * (1.8 if e == 7 or mel[half + e + 1 if half + e + 1 < 16 else 0] is None else 0.9)
            if sec == 1:
                lead.add(pluck(m + 12, d, 1.4), t0 + e * BEAT / 2, 0.55)
            else:
                lead.add(square_lead(m, d), t0 + e * BEAT / 2, 0.9 if sec >= 4 else 0.75)
                if sec >= 4:
                    lead.add(square_lead(m + 12, d), t0 + e * BEAT / 2, 0.25)
    if last:
        # final hit on bar downbeat 4 and a clean tail so the loop restarts
        pass

# section accents
for t in (DROP, DROP + 2 * BAR, DROP + 4 * BAR, DROP + 8 * BAR):
    fx.add(crash(), t, 1.0)
# clock spin (12.8-16.0): ticking bells climbing + long riser
spin0 = DROP + 6 * BAR
for i in range(16):
    fx.add(bell(84 + (i % 4) * 2 + (i // 4) * 2, 0.35), spin0 + i * BEAT / 2, 0.35 + 0.02 * i)
fx.add(riser(3.0, 250, 4000), spin0 + 0.2, 0.7)
# end caption sting at 16.0 (punch) + little "띠링" at 17.2
fx.add(bell(96, 1.2), DROP + 8 * BAR, 0.5)
fx.add(bell(91, 1.0), DROP + 8 * BAR + 0.12, 0.4)

# ---------------------------------------------------------------- mix
def sidechain(x, beats_from, depth=0.45, rel=0.18):
    g = np.ones(N)
    t = np.arange(N) / SR
    for k in range(int((END - beats_from) / BEAT) + 1):
        tb = beats_from + k * BEAT
        m = (t >= tb) & (t < tb + 0.4)
        g[m] = np.minimum(g[m], 1 - depth * np.exp(-(t[m] - tb) / rel * 3))
    return x * g


mix = (drums.x * 0.9
       + sidechain(bassb.x, DROP) * 0.9
       + sidechain(chords.x, DROP, 0.35) * 0.8
       + lead.x * 0.85
       + fx.x * 0.9)
# fade last 60 ms so the loop point is clean
fl = int(0.06 * SR)
mix[-fl:] *= np.linspace(1, 0, fl)
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix /= np.max(np.abs(mix)) * 1.12
st = np.stack([mix, mix], axis=1)
# tiny stereo width from the chord bus
w = sidechain(chords.x, DROP, 0.35) * 0.06
st[:, 0] += w
st[:, 1] -= w
sf.write('audio/score.wav', st, SR, subtype='PCM_16')
print('wrote audio/score.wav', len(mix) / SR, 's')
