"""Chernobyl Part 1 compositor: raw EEVEE frames 0..1487 (0-49.6 s) + overlays + cards + soundtrack -> 57.5 s 1080x1920.
usage: python3 chcomp.py test RAW t1 t2 ...   -> chcomp_test.jpg
       python3 chcomp.py mp4 RAW OUT.mp4
All text stays inside the safe zone x 70..930, y 230..1450."""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
TOTAL = 57.5; RAW_END = 49.6
SX0, SX1, SY0, SY1 = 70, 930, 230, 1450
FB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'; FM = '/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
_fc = {}
def F(p, s):
    k = (p, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, s)
    return _fc[k]
def ss(a, b, t):
    x = min(1, max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x)
YEL = (255, 225, 77); ORA = (255, 106, 46); RED = (230, 40, 40)
SPK = {'KATYA': ('KATYA · LITTLE SISTER', (79, 209, 255)), 'MAMA': ('MAMA', (255, 165, 58)), 'PETROV': ('MR. PETROV · NEIGHBOUR', (124, 255, 107)),
       'MISHA': ('MISHA · BEST FRIEND', (178, 140, 255))}
LINES = json.load(open('pch1lines.json'))
SHOTS = [(0.0, 7.0, '1:23 AM'), (7.0, 15.8, '1:26 AM'), (15.8, 22.5, '1:32 AM'), (24.0, 35.5, '9:30 AM'), (35.5, 41.3, '6:10 PM'), (41.3, 49.6, '11:48 PM')]
CD0 = {2: 36 * 3600 + 28 * 60, 3: 28 * 3600 + 30 * 60, 4: 19 * 3600 + 50 * 60, 5: 14 * 3600 + 12 * 60}   # countdown at each shot start (to 2:00 PM Apr 27)
FACTS = [(19.6, 22.4, "Reactor No. 4 at the Chernobyl power plant exploded at 1:23 AM on April 26, 1986, during a safety test."),
         (32.6, 35.4, "Pripyat's ~49,000 residents got no warning that day. For most of the town, life carried on as normal."),
         (38.6, 41.2, "The evacuation of Pripyat didn't begin until about 36 hours after the explosion.")]
SRC = "SOURCE: WORLD NUCLEAR ASSOCIATION, CHERNOBYL ACCIDENT 1986"
CUTS = [7.0, 15.8, 24.0, 35.5, 41.3]

# ------------------------------------------------------------------ captions: phrase-by-phrase, current word pops orange
def words_timed(l):
    ws = l['text'].replace('—', ' ').split(); wt = [len(w.strip('.,!?')) + 2 + (4 if w[-1] in '.!?,' else 0) for w in ws]
    tot = sum(wt); t = l['v']; out = []
    span = l['dur'] * 0.96
    for w, k in zip(ws, wt):
        d = span * k / tot; out.append((w, t, t + d)); t += d
    return out
CHUNKS = []   # (start, end, [(word, a, b)], who, label)
for l in LINES:
    wt = words_timed(l); cur = []; chars = 0
    for i, w in enumerate(wt):
        cur.append(w); chars += len(w[0]) + 1
        brk = chars > 15 or w[0][-1] in '.!?' or (w[0][-1] == ',' and chars > 8) or len(cur) >= 3
        if brk or i == len(wt) - 1:
            CHUNKS.append([cur[0][1], cur[-1][2], cur, l['who'], 'MAMA (BEHIND YOU)' if l['key'] == 'l10' else None]); cur = []; chars = 0
for k in range(len(CHUNKS) - 1):   # hold each phrase until the next one starts (no flicker between phrases)
    if CHUNKS[k + 1][0] - CHUNKS[k][1] < 0.6: CHUNKS[k][1] = CHUNKS[k + 1][0]
    else: CHUNKS[k][1] += 0.35
def text_stroke(d, xy, s, font, fill, sw, anchor='la', sf=(0, 0, 0)):
    d.text(xy, s, font=font, fill=fill, stroke_width=sw, stroke_fill=sf, anchor=anchor)
def caption(img, t):
    for a, b, ws, who, lab in CHUNKS:
        if not (a <= t < b): continue
        d = ImageDraw.Draw(img); f = F(FB, 66); cy = 1190
        label, col = SPK[who]; label = lab or label
        pop_in = ss(a, a + 0.08, t)
        text_stroke(d, (W // 2, cy - 78), '• ' + label + ' •', F(FB, 30), col, 5, anchor='mm')
        words = [w.upper() for w, _, _ in ws]
        base = 66 if sum(d.textlength(w + ' ', font=F(FB, 66)) for w in words) < (SX1 - SX0) * 0.92 else 56
        sizes = []
        for (w, wa, wb) in ws:
            active = wa <= t < wb + 0.05
            sizes.append((int(base * (1.15 if active else 1.0) * (0.85 + 0.15 * pop_in)), active))
        gap = d.textlength(' ', font=F(FB, base)) * 0.9
        widths = [d.textlength(wd, font=F(FB, sz)) for wd, (sz, _) in zip(words, sizes)]
        tw = sum(widths) + gap * (len(words) - 1); x = W / 2 - tw / 2
        for wd, (sz, active), ww in zip(words, sizes, widths):
            text_stroke(d, (x + ww / 2, cy), wd, F(FB, sz), ORA if active else YEL, 7, anchor='mm')
            x += ww + gap
        return

# ------------------------------------------------------------------ top-left tag, pill, countdown, hook, facts
def shot_idx(t):
    for i, (a, b, _) in enumerate(SHOTS):
        if a <= t < b: return i
    return None
def hud(img, t):
    i = shot_idx(t)
    if i is None: return
    d = ImageDraw.Draw(img)
    pill = "NEW SERIES · CHERNOBYL"; f = F(FB, 26); pw = d.textlength(pill, font=f)
    d.rounded_rectangle((W / 2 - pw / 2 - 22, 238, W / 2 + pw / 2 + 22, 282), radius=22, fill=(210, 30, 36))
    d.text((W / 2, 260), pill, font=f, fill=(255, 255, 255), anchor='mm')
    text_stroke(d, (SX0 + 6, 312), "PRIPYAT, USSR · " + SHOTS[i][2], F(FB, 32), (255, 255, 255), 5)
    text_stroke(d, (SX0 + 6, 356), "Part 1 · APR 26, 1986", F(FM, 22), (215, 215, 215), 4)
    if i >= 2:
        rem = CD0[i] - (t - SHOTS[i][0]); rem = max(0, rem)
        hh, mm, sc = int(rem // 3600), int(rem % 3600 // 60), int(rem % 60)
        text_stroke(d, (SX0 + 6, 396), "EVACUATION IN", F(FB, 20), (255, 90, 80), 4)
        text_stroke(d, (SX0 + 6, 420), "%02d:%02d:%02d" % (hh, mm, sc), F(FB, 50), (255, 60, 50), 6)
def hook(img, t):
    if not (0.15 <= t < 5.8): return
    d = ImageDraw.Draw(img); a = ss(0.15, 0.45, t) * (1 - ss(5.5, 5.8, t)); A = int(255 * a)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    f = F(FB, 44); y = 540
    text_stroke(dl, (W / 2, y), "pov: you live next to Chernobyl...", f, (255, 255, 255, A), 6, anchor='mm', sf=(0, 0, 0, A))
    p1, p2 = "and the reactor just ", "exploded"; w1 = dl.textlength(p1, font=f); w2 = dl.textlength(p2, font=f); x0 = W / 2 - (w1 + w2) / 2
    text_stroke(dl, (x0, y + 62), p1, f, (255, 255, 255, A), 6, anchor='lm', sf=(0, 0, 0, A))
    sc = 1 + 0.25 * math.exp(-max(0, t - 0.7) * 6) if t > 0.7 else 1.0
    text_stroke(dl, (x0 + w1 + w2 / 2, y + 62), p2, F(FB, int(44 * sc)), (*ORA, A), 6, anchor='mm', sf=(0, 0, 0, A))
    img.paste(lay, (0, 0), lay)
def fact(img, t):
    for a, b, body in FACTS:
        if not (a <= t < b): continue
        e = ss(a, a + 0.3, t); fade = 1 - ss(b - 0.3, b, t); A = lambda v: int(v * fade)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        x0 = SX0 + (1 - e) ** 3 * -500; y0 = 500; wdt = 650
        import textwrap; bl = textwrap.wrap(body, 40)
        hgt = 64 + 34 * len(bl) + 40
        dl.rounded_rectangle((x0, y0, x0 + wdt, y0 + hgt), radius=18, fill=(12, 14, 20, A(228)))
        f_t = F(FB, 20); tw = dl.textlength("• FACT", font=f_t)
        dl.rounded_rectangle((x0 + 22, y0 + 16, x0 + 22 + tw + 26, y0 + 48), radius=16, fill=(255, 196, 40, A(255)))
        dl.text((x0 + 35, y0 + 32), "• FACT", font=f_t, fill=(20, 20, 20, A(255)), anchor='lm')
        y = y0 + 60
        for ln in bl: dl.text((x0 + 22, y), ln, font=F(FB, 26), fill=(255, 255, 255, A(255))); y += 34
        dl.text((x0 + 22, y0 + hgt - 22), SRC, font=F(FM, 14), fill=(150, 155, 168, A(255)), anchor='lm')
        prog = 1 - (t - a) / (b - a); dl.rounded_rectangle((x0 + 22, y0 + hgt - 8, x0 + 22 + (wdt - 44) * prog, y0 + hgt - 4), radius=2, fill=(255, 196, 40, A(230)))
        img.paste(lay, (0, 0), lay)

# ------------------------------------------------------------------ cards
def typed(s, a, t, cps): return s[:max(0, int((t - a) * cps))]
def black_card(t):
    img = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(img)
    s = typed("8 HOURS LATER", 22.6, t, 26)
    d.text((W / 2, 900), s, font=F(FB, 62), fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, 975), typed("APR 26, 1986 · 9:30 AM", 23.0, t, 40), font=F(FM, 28), fill=(170, 170, 170), anchor='mm')
    return img
def end_screen(t):
    img = Image.new('RGB', (W, H), (10, 10, 14)); px = np.array(img).astype(np.float32)
    yy = np.linspace(0, 1, H)[:, None]; px[..., 0] += 30 * yy; px[..., 1] += 8 * yy; px[..., 2] += 10 * yy
    img = Image.fromarray(np.clip(px, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img); a = 50.0
    if t > a + 0.15: d.text((W / 2, 700), typed("WHAT WOULD YOU DO?", a + 0.15, t, 30), font=F(FB, 64), fill=(255, 255, 255), anchor='mm')
    if t > a + 0.9: d.text((W / 2, 780), typed("Misha is waiting at the door.", a + 0.9, t, 45), font=F(FM, 30), fill=(190, 190, 195), anchor='mm')
    def btn(y, letter, txt, col, t0):
        if t < t0: return
        e = ss(t0, t0 + 0.25, t); x0 = SX0 + 20 + (1 - e) * 60; x1 = SX1 - 20
        d.rounded_rectangle((x0, y, x1, y + 96), radius=18, fill=col)
        d.rounded_rectangle((x0 + 18, y + 16, x0 + 82, y + 80), radius=12, fill=(255, 255, 255))
        d.text((x0 + 50, y + 48), letter, font=F(FB, 42), fill=col, anchor='mm')
        d.text((x0 + 106, y + 48), txt, font=F(FB, 32), fill=(255, 255, 255), anchor='lm')
    btn(880, "A", "Go to the bridge with Misha", (40, 110, 230), a + 1.8)
    btn(1010, "B", "Stay inside, windows shut", (215, 45, 45), a + 2.4)
    if t > a + 3.2:
        d.text((W / 2, 1170), "Comment A or B below", font=F(FB, 36), fill=(255, 225, 77), anchor='mm')
        by = 1230 + 14 * abs(math.sin((t - a) * 4.0))
        d.polygon([(W / 2 - 24, by), (W / 2 + 24, by), (W / 2, by + 30)], fill=(255, 225, 77))
    if t > a + 4.0:
        e = ss(a + 4.0, a + 4.4, t); f34 = F(FB, 34); p1, p2 = "PART 2", "THE EVACUATION"
        w1 = d.textlength(p1, font=f34); w2 = d.textlength(p2, font=f34); tot = w1 + 70 + w2; x0 = W / 2 - tot / 2; c = (255, 255, 255, int(255 * e))
        d.text((x0, 1360), p1, font=f34, fill=c, anchor='lm'); d.text((x0 + w1 + 70, 1360), p2, font=f34, fill=c, anchor='lm')
        ax = x0 + w1 + 14; d.rectangle((ax, 1356, ax + 30, 1364), fill=c); d.polygon([(ax + 28, 1348), (ax + 44, 1360), (ax + 28, 1372)], fill=c)
    return img

# ------------------------------------------------------------------ frame source
class Src:
    def __init__(s, path): s.path = path; s.proc = None; s.next = 0; s.last = None
    def get(s, f):
        f = max(0, min(int(RAW_END * FPS) - 1, f))
        if s.proc is None or f < s.next:
            if s.proc: s.proc.kill()
            s.proc = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", "%.4f" % (f / FPS), "-i", s.path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
            s.next = f; s.last = None
        while s.next <= f:
            buf = s.proc.stdout.read(W * H * 3)
            if len(buf) < W * H * 3: break
            s.last = np.frombuffer(buf, np.uint8).reshape(H, W, 3); s.next += 1
        return Image.fromarray(s.last.copy())
SNAPS = [1.55, 4.18, 8.42, 9.02, 10.38, 11.42, 14.18, 14.87, 17.47, 19.47, 26.38, 26.93, 27.87, 30.06, 31.03, 31.32, 31.93, 33.62, 34.22, 36.48, 37.03, 38.35, 39.6, 46.58, 48.18]
def whip(img, t):
    """quick head-turn whip blur across each cut and each fast glance"""
    for c, rng_, amp in [(c, 0.1, 60) for c in CUTS] + [(c, 0.07, 34) for c in SNAPS]:
        e = abs(t - c)
        if e < rng_:
            a = np.asarray(img).astype(np.float32); k = int(amp * (1 - e / rng_)) + 3; acc = np.zeros_like(a)
            for j in range(6): acc += np.roll(a, int(k * (j - 2.5) / 2.5), axis=1)
            return Image.fromarray((acc / 6).astype(np.uint8))
    return img
def _whip_old(img, t):
    for c in CUTS:
        e = abs(t - c)
        if e < 0.1:
            a = np.asarray(img).astype(np.float32); k = int(60 * (1 - e / 0.1)) + 4; acc = np.zeros_like(a)
            for j in range(6): acc += np.roll(a, int(k * (j - 2.5) / 2.5), axis=1)
            return Image.fromarray((acc / 6).astype(np.uint8))
    return img
def grade(img, t):
    a = np.asarray(img).astype(np.float32)
    if 0.7 <= t < 1.4:   # the explosion flash
        fl = math.exp(-(t - 0.7) * 6.0); a = a * (1 - 0.7 * fl) + 255 * 0.7 * fl
    if 0.95 <= t < 7.0 or 15.8 <= t < 22.5:   # orange glow flooding the room
        g = 0.16 * ss(0.95, 1.8, t) if t < 7 else 0.12; a = a * (1 - g) + np.array([255, 120, 40]) * g
    if 46.2 <= t < 49.6:   # red vignette + jolt
        yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        v = np.clip((r - 0.55) / 0.6, 0, 1)[..., None] * (0.55 + 0.2 * math.sin((t - 46.2) * 9)) * ss(46.2, 46.4, t)
        a = a * (1 - v) + np.array([200, 10, 10]) * v
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
_VIG = None
def frame(src, f):
    t = f / FPS
    if 22.5 <= t < 24.0: return black_card(t)
    if 49.6 <= t < 50.0: return Image.new('RGB', (W, H), (0, 0, 0))
    if t >= 50.0: return end_screen(t)
    img = src.get(f)
    if 46.2 <= t < 46.6:   # jolt
        j = int(18 * math.sin((t - 46.2) * 60) * (1 - (t - 46.2) / 0.4)); img = Image.fromarray(np.roll(np.asarray(img), j, axis=0))
    img = grade(img, t); img = whip(img, t)
    hud(img, t); hook(img, t); fact(img, t); caption(img, t)
    return img
def qa(img):
    a = np.asarray(img).astype(int); pink = (a[..., 0] > 200) & (a[..., 1] < 80) & (a[..., 2] > 200)
    return pink.mean() > 0.001
if __name__ == '__main__':
    mode, raw = sys.argv[1], sys.argv[2]; src = Src(raw)
    if mode == 'test':
        ts = [float(x) for x in sys.argv[3:]]; ims = []
        for t in ts:
            src2 = Src(raw); ims.append(frame(src2, int(round(t * FPS))).resize((360, 640)))
        sh = Image.new('RGB', (360 * len(ims), 640))
        for i, im in enumerate(ims): sh.paste(im, (360 * i, 0))
        sh.save('chcomp_test.jpg'); print('test ok', len(ims))
    else:
        out = sys.argv[3]
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
                                "-i", "chaudio.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                                "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        bad = 0
        for f in range(int(TOTAL * FPS)):
            img = frame(src, f)
            if f % 15 == 0 and qa(img): bad += 1
            enc.stdin.write(np.asarray(img.convert('RGB')).tobytes())
        enc.stdin.close(); enc.wait(); print('QA pink problems:', bad); print('wrote', out)
