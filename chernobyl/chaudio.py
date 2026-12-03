"""Chernobyl Part 1 soundtrack (57.5 s): score + SFX per the handoff, Kokoro dialogue at the handoff start times."""
import numpy as np, soundfile as sf, json, math
from scipy.signal import butter, lfilter
SR = 48000; TOTAL = 57.5; N = int(SR * TOTAL)
rng = np.random.default_rng(1986)
def tt(n): return np.arange(n) / SR
def lp(x, fc): b, a = butter(2, min(fc, SR / 2 - 100) / (SR / 2)); return lfilter(b, a, x, axis=0)
def hp(x, fc): b, a = butter(2, fc / (SR / 2), 'high'); return lfilter(b, a, x, axis=0)
def bp(x, lo, hi): return hp(lp(x, hi), lo)
BED = np.zeros((N, 2)); FX = np.zeros((N, 2)); MUS = np.zeros((N, 2)); DIA = np.zeros((N, 2))
def add(sig, t0, g=1.0, pan=0.0, dest=None):
    dest = FX if dest is None else dest
    i = int(t0 * SR); j = min(N, i + len(sig))
    if j <= i or i < 0: return
    l = math.cos((pan + 1) * math.pi / 4) * 1.414; r = math.sin((pan + 1) * math.pi / 4) * 1.414
    dest[i:j, 0] += g * l * sig[:j - i]; dest[i:j, 1] += g * r * sig[:j - i]
def env(pts): return np.interp(tt(N), [p[0] for p in pts], [p[1] for p in pts])
def stereo(m, sh=900): return np.stack([m, np.roll(m, sh)], 1)
def decay(n, tau): return np.exp(-tt(n) / tau)
def load(f):
    a, sr = sf.read(f)
    if a.ndim > 1: a = a.mean(1)
    return np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a)
x = tt(N)
CUTS = [7.0, 15.8, 22.5, 24.0, 35.5, 41.3, 49.6, 50.0]
# ------------------------------------------------------------------ score
D = 73.42
drone = (np.sin(2 * np.pi * D * x) + 0.6 * np.sin(2 * np.pi * D * 1.5 * x + 1) + 0.35 * np.sin(2 * np.pi * D / 2 * x) + 0.25 * np.sin(2 * np.pi * D * 2.01 * x))
drone *= 0.85 + 0.15 * np.sin(2 * np.pi * 0.18 * x)
MUS += stereo(drone * env([(0, 0), (0.7, 0), (1.6, 0.55), (7, 0.6), (15.8, 0.7), (22.5, 0.75), (24, 0.35), (35.5, 0.6), (41.3, 0.8), (49.6, 1.0), (50.0, 0.45), (57.5, 0.4)]))
# strings: dissonant tremolo cluster (D, Eb, A, C#) from S3, swelling in S6
cl = sum(np.sin(2 * np.pi * f * x + k) for k, f in enumerate([293.7, 311.1, 440.0, 554.4, 587.3]))
trem = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 11 * x))
strings = lp(cl * trem, 2600) * env([(0, 0), (15.8, 0), (17.5, 0.25), (22.5, 0.3), (24, 0.0), (33, 0.0), (35.5, 0.15), (41.3, 0.3), (46.3, 0.7), (49.6, 0.85), (50, 0.15), (57.5, 0.1)])
MUS += stereo(strings * 0.35, 1400)
# heartbeat: 72 bpm in S3 rising to 128 bpm by the end of S6
def thump(f=52, n=0.16):
    k = int(n * SR); t_ = tt(k); return np.sin(2 * np.pi * f * t_ * (1 - 0.35 * t_ / n)) * decay(k, 0.045)
hb_t = 15.8
while hb_t < 49.6:
    bpm = 72 + (128 - 72) * min(1, max(0, (hb_t - 15.8) / (49.6 - 15.8)))
    if not (22.5 <= hb_t < 24.0):
        g = 0.9 if hb_t < 41.3 else 1.1
        add(thump(), hb_t, g, dest=MUS); add(thump(48, 0.12) * 0.7, hb_t + 0.16, g, dest=MUS)
    hb_t += 60.0 / bpm
# stingers
def stinger(big=1.0):
    n = int(2.4 * SR); t_ = tt(n)
    low = np.sin(2 * np.pi * (60 - 25 * t_ / 2.4) * t_) * decay(n, 0.6)
    hit = lp(rng.standard_normal(n), 1800) * decay(n, 0.12)
    bright = sum(np.sin(2 * np.pi * f * t_) for f in (587.3, 622.3, 880.0)) * decay(n, 0.5) * 0.25
    return (low * 1.3 + hit * 0.8 + bright) * big
for t0, g in ((0.7, 1.2), (29.15, 0.9), (46.35, 1.1), (50.0, 0.8)): add(stinger(), t0, g, dest=MUS)
# ------------------------------------------------------------------ SFX
def whoosh(dur=0.38):
    n = int(dur * SR); t_ = tt(n); w = rng.standard_normal(n)
    sweep = np.zeros(n); fc = 400 + 3500 * (t_ / dur)
    for a, b in zip(range(0, n, 2400), range(2400, n + 2400, 2400)):
        sweep[a:b] = bp(w[a:b], max(200, fc[a] * 0.5), fc[a])
    return sweep * np.sin(np.pi * t_ / dur) ** 2
for c in CUTS: add(whoosh(), c - 0.18, 0.5, pan=rng.uniform(-0.4, 0.4))
# S1: night wind, the explosion boom + glass rattle
wind = bp(rng.standard_normal(N), 150, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * x)) * env([(0, 0.5), (7.0, 0.5), (7.01, 0), (15.8, 0), (15.81, 0.35), (22.5, 0.35), (22.51, 0)])
BED += stereo(wind * 0.25)
n = int(4.5 * SR); boom = lp(rng.standard_normal(n), 140) * decay(n, 1.1) * 5 + lp(rng.standard_normal(n), 700) * decay(n, 0.25) * 1.5
add(boom, 0.75, 1.0); add(boom * 0.4, 0.95, 1.0, pan=0.5)
n = int(1.6 * SR); rat = hp(rng.standard_normal(n), 3000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 23 * tt(n)))) * decay(n, 0.45)
add(rat, 0.8, 0.7, pan=-0.2)
# S2-S3: sirens (distant in S2, close in S3), dead-line busy tone in S2
def siren(a, b, g, cut):
    n = int((b - a) * SR); t_ = tt(n); f = np.where((t_ % 1.0) < 0.5, 650.0, 950.0)
    ph = 2 * np.pi * np.cumsum(f) / SR; s = lp(np.sin(ph) + 0.3 * np.sin(2 * ph), cut)
    add(s * np.minimum(1, t_ / 0.6) * np.minimum(1, (b - a - t_) / 0.4), a, g, pan=0.35)
siren(7.0, 15.8, 0.12, 1200); siren(15.8, 22.5, 0.32, 3500)
n = int(2.4 * SR); t_ = tt(n); busy = (np.sin(2 * np.pi * 480 * t_) + np.sin(2 * np.pi * 620 * t_)) * ((t_ % 0.5) < 0.25)
add(bp(busy, 300, 3000) * 0.25, 10.2, 1.0, pan=-0.3)
# S4: birds, water spray, Geiger clicks sparse -> frantic (27.5-33)
for k in range(26):
    t0 = 24.2 + rng.uniform(0, 11); n = int(0.18 * SR); t_ = tt(n)
    add(np.sin(2 * np.pi * (2600 + 1800 * np.sin(2 * np.pi * 9 * t_)) * t_) * np.sin(np.pi * t_ / 0.18) * 0.08, t0, 1.0, pan=rng.uniform(-0.8, 0.8))
spray = hp(rng.standard_normal(N), 2200) * env([(0, 0), (24.0, 0), (24.3, 0.18), (35.4, 0.22), (35.5, 0)])
BED += stereo(spray * 0.6, 300)
def click():
    k = int(0.004 * SR); return hp(rng.standard_normal(k), 1500) * decay(k, 0.0012)
tg = 24.3
while tg < 35.5:
    rate = 2.5 if tg < 27.5 else (2.5 + 70 * min(1, (tg - 27.5) / 2.0) if tg < 33.0 else 18)
    add(click(), tg, 0.55, pan=0.25); tg += rng.exponential(1.0 / rate)
# S5: ticking clock; end screen: ticking clock
def ticks(a, b, g):
    t0 = a
    while t0 < b:
        k = int(0.012 * SR); add(bp(rng.standard_normal(k), 2000, 6000) * decay(k, 0.003), t0, g, pan=-0.4); t0 += 1.0
ticks(35.6, 41.3, 0.35); ticks(50.2, 57.4, 0.3)
# S6: three knocks, door creak, stairwell hum
for t0 in (41.45, 41.7, 41.95):
    k = int(0.25 * SR); add(lp(rng.standard_normal(k), 220) * decay(k, 0.05) * 3 + np.sin(2 * np.pi * 95 * tt(k)) * decay(k, 0.06), t0, 0.9)
n = int(1.0 * SR); t_ = tt(n); f = 180 + 140 * np.sin(np.pi * t_ / 1.0) + 25 * np.sin(2 * np.pi * 13 * t_)
creak = bp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 300, 2500) * np.sin(np.pi * t_ / 1.0)
add(creak * 0.18, 42.2, 1.0, pan=-0.2)
BED += stereo(np.sin(2 * np.pi * 100 * x) * 0.02 * env([(0, 0), (41.3, 0), (41.4, 1), (49.6, 1), (49.61, 0)]))
# ------------------------------------------------------------------ dialogue
LINES = json.load(open('pch1lines.json'))
for l in LINES:
    a = load('vo/%s.wav' % l['key']); a = a / (np.max(np.abs(a)) + 1e-9)
    pan = {'KATYA': -0.25, 'MAMA': 0.1, 'PETROV': 0.15, 'MISHA': 0.0}[l['who']]
    if l['key'] == 'l10':   # Mama shouting from behind you: a touch of room, slightly wider
        a = a + np.concatenate([np.zeros(int(0.03 * SR)), a[:-int(0.03 * SR)]]) * 0.25
    add(a, l['v'], 1.0, pan=pan, dest=DIA)
# ------------------------------------------------------------------ mix: duck beds/music under dialogue, normalise
d_env = np.sqrt(np.maximum(lp((DIA ** 2).mean(1), 8), 0) + 1e-12)
g = np.clip(d_env / (d_env.max() * 0.08), 0, 1); g = lp(g, 4); g = np.clip(g / (g.max() + 1e-9), 0, 1)
ref = np.sqrt(np.mean(DIA[np.abs(DIA).sum(1) > 1e-4] ** 2))
seg = slice(int(0.5 * SR), int(49.6 * SR))
def norm(sig, k): return sig / (np.sqrt(np.mean(sig[seg] ** 2)) + 1e-9) * ref * k
mix = norm(BED, 0.25) * (1 - 0.5 * g)[:, None] + norm(FX, 0.7) * (1 - 0.35 * g)[:, None] + norm(MUS, 0.7) * (1 - 0.35 * g)[:, None] + DIA
fade = env([(0, 0), (0.05, 1), (57.0, 1), (57.5, 0)]); mix *= fade[:, None]
mix /= np.max(np.abs(mix)) + 1e-9
sf.write('chaudio.wav', (mix * 0.92).astype(np.float32), SR)
print('ok', round(len(mix) / SR, 2))
