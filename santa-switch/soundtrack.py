"""Soundtrack for santa-switch.html: a cozy dinner tune, Santa's tiptoe, then
"Jingle Bells" (Pierpont, 1857, public domain) synthesized from scratch, plus
sound effects timed to the animation.

Usage: python3 soundtrack.py [cues.json] [out.wav]
cues.json comes from `node render.js --sfx` and carries the tempo, section
times and every sound cue, so the music and picture always line up.
"""
import json
import sys
import wave
import numpy as np

IN = sys.argv[1] if len(sys.argv) > 1 else 'cues.json'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'santa-switch-soundtrack.wav'
cues = json.load(open(IN))
T = cues['timing']
SR = 44100
DUR = T['DURATION']
N = int(SR * DUR)
L = np.zeros(N); Rr = np.zeros(N)       # stereo
rng = np.random.default_rng(11)
BEAT = T['BEAT']


def add(t0, sig, gain=1.0, pan=0.0):
    i = int(round(t0 * SR))
    if i >= N or len(sig) == 0:
        return
    if i < 0:
        sig = sig[-i:]; i = 0
    sig = sig[: N - i] * gain
    L[i:i + len(sig)] += sig * np.sqrt(0.5 * (1 - pan))
    Rr[i:i + len(sig)] += sig * np.sqrt(0.5 * (1 + pan))


def tt(d):
    return np.arange(int(SR * d)) / SR


def band(x, lo, hi):
    """Brick-wall band-pass via FFT (fine for short sounds)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def midi(n):
    p = NOTE[n[0]]; rest = n[1:]
    if rest[0] == '#': p += 1; rest = rest[1:]
    elif rest[0] == 'b': p -= 1; rest = rest[1:]
    return p + 12 * (int(rest) + 1)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


# ---------------- instruments ----------------
def glock(f, d=1.2):
    t = tt(d)
    s = (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)
         + .15 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 12))
    return s * np.exp(-t * 3.2) * np.minimum(1, t * 800)


def celesta(f, d=.9):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) * np.exp(-t * 5) + .2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 9)
    return s * np.exp(-t * 4) * np.minimum(1, t * 600)


def pluck_bass(f, d=.5):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + .45 * np.sin(4 * np.pi * f * t) * np.exp(-t * 8) + .2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 14)
    return s * np.exp(-t * 4.5) * np.minimum(1, t * 300)


def piano(f, d=.6):
    t = tt(d)
    s = sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (2.5 + h * 1.6)) / h for h in range(1, 6))
    return s * np.minimum(1, t * 500)


def pad(f, d):
    t = tt(d)
    s = sum(np.sin(2 * np.pi * f * h * t + rng.uniform(0, 6)) / h ** 1.3 for h in range(1, 7))
    s += .5 * sum(np.sin(2 * np.pi * f * 1.004 * h * t) / h ** 1.3 for h in range(1, 5))
    env = np.minimum(1, t / .25) * np.minimum(1, (d - t) / .3)
    return s * env


def sleigh(d=.12):
    t = tt(d)
    n = rng.standard_normal(len(t))
    n = band(n, 6000, 14000)
    jing = sum(np.sin(2 * np.pi * rng.uniform(5000, 9000) * t + rng.uniform(0, 6)) for _ in range(5)) * .08
    return (n * .6 + jing) * np.exp(-t * 30)


def kick():
    t = tt(.3)
    f = 120 * np.exp(-t * 18) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def brush():
    t = tt(.18)
    return band(rng.standard_normal(len(t)), 1500, 9000) * np.exp(-t * 18) * .5



# ---------------- music ----------------
PULL, WRAP = T['PULL'], T['WRAP']
B = BEAT
CH = {'F': [5, 9, 12], 'Dm': [2, 5, 9], 'Bb': [10, 14, 17], 'C': [0, 4, 7], 'C7': [0, 4, 7, 10], 'Gm': [7, 10, 14],
      'G7': [7, 11, 14, 17], 'D7': [2, 6, 9, 12]}

def snare_roll(d):
    t = tt(d)
    n = band(rng.standard_normal(len(t)), 1200, 8000)
    am = .55 + .45 * np.abs(np.sin(2 * np.pi * 16 * t))
    return n * am * (t / d) ** 1.6

def crash():
    t = tt(2.2)
    return band(rng.standard_normal(len(t)), 3000, 14000) * np.exp(-t * 2.2) * .8

# intro: a warm dinner waltz-y tune in F (bars of 4 beats from t=1.0)
t0 = 1.0
dinner = [('C5', 1), ('A4', .5), ('F4', .5), ('A4', 1), ('C5', 1), ('D5', 1.5), ('C5', .5), ('A4', 2),
          ('Bb4', 1), ('D5', 1), ('F5', 1), ('D5', 1), ('C5', 3), ('A4', 1)]
tb = 0
for n, d in dinner:
    add(t0 + tb * B, piano(hz(midi(n)), .9), .22, -.1); add(t0 + tb * B, celesta(hz(midi(n) + 12), .7), .05, .2); tb += d
for i, ch in enumerate(['F', 'Dm', 'Bb', 'C7']):
    tc = t0 + i * 4 * B
    add(tc, pluck_bass(hz(36 + 5 + CH[ch][0] - 5 if ch != 'F' else 41)), .45)
    add(tc + 2 * B, pluck_bass(hz(41 + CH[ch][0] - 5 + 7) if ch != 'F' else hz(48)), .3)
    for k in (1, 2, 3):
        for iv in CH[ch]: add(tc + k * B, piano(hz(60 + iv - 12 * (iv > 12)), .4), .045, .15)
# Santa tiptoes in: staccato pizzicato walk + celesta pings (bars 5-8)
walk = [41, 45, 48, 45, 38, 41, 45, 41, 34, 38, 41, 38, 36, 40, 43, 46]
for i, m in enumerate(walk):
    tc = t0 + 16 * B + i * B
    add(tc, pluck_bass(hz(m), .25), .5)
    if i % 2: add(tc + B / 2, celesta(hz(m + 36), .4), .1, .4)
for i in range(4):
    for iv in CH[['F', 'Dm', 'Bb', 'C7'][i]]: add(t0 + 16 * B + i * 4 * B + 2 * B, piano(hz(60 + iv - 12 * (iv > 12)), .3), .05)
# bar 9: drum roll + held dominant swelling into the yank
add(PULL - 2.0, snare_roll(2.0), .5)
for iv in [0, 4, 7, 10]: add(PULL - 2.0, pad(hz(48 + iv), 2.0) * np.linspace(.2, 1, int(SR * 2.0)), .05)
for i in range(12): add(PULL - 1.2 + i * .1, glock(hz(72 + [0, 4, 7, 10][i % 4] + 12 * (i // 8)), .5), .06)
add(PULL, crash(), .5); add(PULL, kick(), .9)

# chorus: Jingle Bells in F, 64 beats from PULL to WRAP
A1 = [('E4', 1), ('E4', 1), ('E4', 2), ('E4', 1), ('E4', 1), ('E4', 2), ('E4', 1), ('G4', 1), ('C4', 1.5), ('D4', .5), ('E4', 4)]
A2 = [('F4', 1), ('F4', 1), ('F4', 1.5), ('F4', .5), ('F4', 1), ('E4', 1), ('E4', 1), ('E4', .5), ('E4', .5)]
MEL = A1 + A2 + [('E4', 1), ('D4', 1), ('D4', 1), ('E4', 1), ('D4', 2), ('G4', 2)] + A1 + A2 + [('G4', 1), ('G4', 1), ('F4', 1), ('D4', 1), ('C4', 4)]
BARS = ['C', 'C', 'C', 'C', 'F', 'C', 'D7', 'G7', 'C', 'C', 'C', 'C', 'F', 'C', 'G7', 'C']
SH = 5
tb = 0
for n, d in MEL:
    m = midi(n) + SH
    add(PULL + tb * B, glock(hz(m + 12), 1.4), .30, -.15)
    add(PULL + tb * B, celesta(hz(m), 1.0), .15, .2)
    tb += d
for i, ch in enumerate(BARS):
    tc = PULL + i * 4 * B
    ivs = CH[ch]; root = ivs[0] % 12
    for k in range(4):
        add(tc + k * B, pluck_bass(hz(36 + SH + root + (0 if k % 2 == 0 else 7))), .5 if k % 2 == 0 else .35)
        for iv in ivs: add(tc + k * B + B / 2, piano(hz(60 + SH + iv - 12 * (iv > 12)), .4), .06, .1)
        add(tc + k * B, kick() if k % 2 == 0 else brush(), .45 if k % 2 == 0 else .3)
    for iv in ivs[:3]: add(tc, pad(hz(48 + SH + iv), 4 * B + .05), .03, -.3)
for b in range(128):
    add(PULL + b * B / 2, sleigh(), .22 if b % 2 == 0 else .12, .45)
# final chord on the wrap, then a soft twinkle bed to the end
for iv in [0, 4, 7, 12, 16, 19]:
    add(WRAP, pad(hz(53 + iv), 5.0), .045); add(WRAP, piano(hz(65 + iv), 3.0), .09)
add(WRAP, pluck_bass(hz(41), 3.0), .6); add(WRAP, crash(), .45)
for i in range(16):
    add(WRAP + i * .045, glock(hz(77 + [0, 4, 7, 12][i % 4] + 12 * (i // 4) - 12), 1.8), .12, (i % 5 - 2) / 3)
arp = [0, 4, 7, 12, 7, 4]
for i in range(int((DUR - WRAP - 2.5) / .25)):
    tc = WRAP + 2.5 + i * .25
    chord = [0, 5, 7, 0][(i // 16) % 4]
    add(tc, celesta(hz(77 + chord + arp[i % 6]), .8), .06, ((i % 6) - 2.5) / 4)
    if i % 16 == 0:
        for iv in [0, 4, 7]: add(tc, pad(hz(53 + chord + iv), 4.1), .025)
for b in range(int((DUR - WRAP) / .5)): add(WRAP + b * .5, sleigh(.2), .1 * np.exp(-b * .05), .45)

# ---------------- sound effects ----------------
def whistle(d):
    t = tt(d)
    f = 1900 * (1 - t / d) + 500 + 25 * np.sin(2 * np.pi * 6 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t * 20) * np.minimum(1, (d - t) * 20)


def thud(big=1.0):
    t = tt(.4)
    f = 90 * np.exp(-t * 10) + 40
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8) + band(rng.standard_normal(len(t)), 60, 800) * np.exp(-t * 25) * .5) * big


def snap():
    t = tt(.08)
    return band(rng.standard_normal(len(t)), 1800, 6500) * np.exp(-t * 90) * 1.8


def whoosh(d=.9):
    t = tt(d)
    n = rng.standard_normal(len(t))
    lo = band(n, 200, 1200); hi = band(n, 1200, 6000)
    p = t / d
    env = np.sin(np.pi * p) ** 2
    return (lo * (1 - p) + hi * p) * env


def sparkle(d=1.0, base=1200, n=24):
    out = np.zeros(int(SR * (d + .6)))
    for i in range(n):
        f = base * 2 ** (i / n * 2.5) * rng.uniform(.97, 1.03)
        s = glock(f, .5) * .25
        j = int(i / n * d * SR)
        out[j:j + len(s)] += s[: len(out) - j]
    return out


def pop():
    t = tt(.12)
    f = 300 + 900 * t / .12
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 25)


def boing(size):
    t = tt(.16)
    f0 = 900 - size * 3
    f = f0 * (1 + .25 * np.sin(2 * np.pi * 18 * t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 18)


def clack():
    t = tt(.08)
    return (np.sin(2 * np.pi * 820 * t) + .7 * np.sin(2 * np.pi * 1330 * t)) * np.exp(-t * 60) + band(rng.standard_normal(len(t)), 800, 4000) * np.exp(-t * 80) * .5


def zip_(d):
    t = tt(d)
    f = 500 + 900 * t / d
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * .3
    return (whoosh(d) * .8 + tone) * np.minimum(1, (d - t) * 10)


def roll(d):
    t = tt(d)
    return band(rng.standard_normal(len(t)), 40, 300) * (.6 + .4 * np.sin(2 * np.pi * 7 * t)) * np.minimum(1, t * 5) * np.minimum(1, (d - t) * 5)


def chime(a=1):
    return glock(2093, 1.0) * .5 + glock(3136, 1.0) * .3


def thump():
    t = tt(.15)
    return np.sin(2 * np.pi * 140 * t) * np.exp(-t * 30) + band(rng.standard_normal(len(t)), 100, 1500) * np.exp(-t * 40) * .3


def power():
    t = tt(.35)
    buzz = np.sign(np.sin(2 * np.pi * 60 * t)) * .3 * np.exp(-t * 8)
    zap = band(rng.standard_normal(len(t)), 2000, 9000) * np.exp(-t * 12)
    return buzz + zap


def zing(d):
    t = tt(d)
    f = 1500 + 1500 * (t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * .15 * np.minimum(1, t * 10) * np.minimum(1, (d - t) * 4)



def step():
    t = tt(.2)
    return np.sin(2 * np.pi * 70 * t) * np.exp(-t * 22) + band(rng.standard_normal(len(t)), 80, 600) * np.exp(-t * 30) * .4

def ho(n=3):
    out = np.zeros(int(SR * 1.3))
    for i in range(n):
        t = tt(.32)
        f = 130 * (1 - .15 * t / .32)
        ph = 2 * np.pi * np.cumsum(f) / SR
        s = sum(np.sin(ph * h) * (1 / h) * (1.6 if h in (3, 4) else 1) for h in range(1, 9))
        s *= np.minimum(1, t * 40) * np.exp(-t * 5)
        j = int(i * .36 * SR); out[j:j + len(s)] += s[: len(out) - j]
    return band(out, 90, 2400)

def smack():
    t = tt(.25)
    return band(rng.standard_normal(len(t)), 300, 5000) * np.exp(-t * 40) * 1.5 + np.sin(2 * np.pi * 90 * t) * np.exp(-t * 14)

def spin(d):
    out = whoosh(d) * .6
    for i in range(14):
        j = int(d * (i / 14) ** .6 * SR)
        s = clack() * .4; out[j:j + len(s)] += s[: len(out) - j]
    return out


for t0, kind, a, b in cues['sfx']:
    if kind == 'poof': add(t0, pop(), .3, a * 2 - 1); add(t0, sparkle(.25, 1800, 6), .25, a * 2 - 1)
    elif kind == 'flip': add(t0, whoosh(.4), .3); add(t0 + .25, chime(), .15)
    elif kind == 'boing': add(t0, boing(a), .07, rng.uniform(-.8, .8))
    elif kind == 'step': add(t0, step(), .45); add(t0, sleigh(.12), .1, .3)
    elif kind == 'ho': add(t0, ho(), .35)
    elif kind == 'drumroll': pass
    elif kind == 'yank': add(t0, whoosh(.8), .9); add(t0, snap(), .7)
    elif kind == 'whoosh': add(t0, whoosh(.7), .3)
    elif kind == 'sparkleBig': add(t0, sparkle(1.4, 900, 40), .6)
    elif kind == 'sparkle': add(t0, sparkle(.6, 1500, 16), .45)
    elif kind == 'chime': add(t0, chime(), .08 * (a or 1), rng.uniform(-.6, .6))
    elif kind == 'smack': add(t0, smack(), .9); add(t0, thud(), .6)
    elif kind == 'spin': add(t0, spin(a), .5)
    elif kind == 'whistle': add(t0, whistle(a), .14)
    elif kind == 'zing': add(t0, zing(a), .22)
    elif kind == 'power': add(t0, power(), .45); add(t0, sparkle(1.2, 700, 36), .45)
    elif kind == 'zip': add(t0, zip_(a), .12, rng.uniform(-.6, .6))
    elif kind == 'thump': add(t0, thump(), .15, rng.uniform(-.6, .6))
    elif kind == 'roll': add(t0, roll(a), .35)
    elif kind == 'wrap': add(t0, whoosh(1.0), .45); add(t0, sparkle(1.0, 900, 30), .55)
    elif kind == 'pop': add(t0, pop(), .45, rng.uniform(-.5, .5))
    elif kind == 'crane': add(t0, whoosh(a), .4); add(t0 + .2, sparkle(a, 600, 30), .3)

# ---------------- mix: reverb + limiter ----------------
def reverb(x, secs=1.8, mix=.22):
    n = int(SR * secs)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 3.2)
    ir[0] = 0
    m = 1 << int(np.ceil(np.log2(len(x) + n)))
    y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[: len(x)]
    y *= np.sqrt(np.mean(x ** 2) / max(np.mean(y ** 2), 1e-12))
    return x * (1 - mix) + y * mix


L = reverb(L); Rr = reverb(Rr)
st = np.stack([L, Rr], 1)
st /= np.max(np.abs(st)) + 1e-9
st = np.tanh(st * 1.5) / np.tanh(1.5) * .9
fade = np.ones(N); fn = int(SR * 1.5); fade[-fn:] = np.linspace(1, 0, fn)
st *= fade[:, None]
pcm = (st * 32767).astype(np.int16)
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print('wrote', OUT, DUR, 's')
