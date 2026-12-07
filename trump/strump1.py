"""POV Trump Rally — Part 1. Butler Farm Show grounds, Sat 13 Jul 2024, ~6:03-6:12 PM.
POV: YOU are in the backdrop bleachers directly behind the stage (row 4). Hook = the shots
and the drop (comp splices it first); story runs settle-in -> entrance -> chart moment ->
shots/drop -> the minute on the ground -> the rise + fist -> walk-off. Raw 0-60 s.
RESTRAINT: no injury, no blood, no body in any frame — Trump drops behind the podium and
the agent pile; the shooting reads through reaction only."""
import os
LINES_FILE = 'tv1lines.json'
SHOTS = [('S01', 0.0, 9.0), ('S02', 9.0, 20.0), ('S03', 20.0, 27.0), ('S04', 27.0, 34.0),
         ('S05', 34.0, 44.0), ('S06', 44.0, 52.0), ('S07', 52.0, 60.0)]
END_T = 60.0
SLEEVE_C = '#c8102e'; CUFF_C = '#7d0a1e'; SKIN_C = '#e5b896'
_D = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_D, 'chcore.py')).read())
exec(open(os.path.join(_D, 'povworld.py')).read())
exec(open(os.path.join(_D, 'tprops.py')).read())
STAGE_Z = DECK + 0.06
FISTCHK = ('S01',)
rally_grounds()
horizon(0, 0, mood='day', flat_r=120, seed=7)
dome(0, 'ch_sky_day.png', 0.95)

TRUMP = trump()
AG1 = agent('ag1', skin='#c8907d'); AG1.who = 'AGENT'
AG2 = agent('ag2', skin='#8d5524')
AG3 = agent('ag3', female=True, skin='#e5b896', hair='#8a6a42')
AG4 = agent('ag4', skin='#e8b48a')
AGENTS = [AG1, AG2, AG3, AG4]
AG_POST = {AG1: (-3.2, 0.6), AG2: (4.2, 0.6), AG3: (-1.8, -2.6), AG4: (3.4, -2.6)}
AG_RING = {AG1: (0.05, 0.55), AG2: (1.55, 0.55), AG3: (0.1, -0.05), AG4: (1.5, -0.05)}
AG_ESC = {AG1: (5.8, 0.35), AG2: (7.4, 0.35), AG3: (5.9, -0.5), AG4: (7.3, -0.5)}
MEDIC = medic('medic')
BLEACH = []
for k, xs in ((2, (-7, -4.5, -1.2, 3.2, 6.8, 9.6)), (3, (-8, -2.2, 1.9, 4.6, 8.5)), (4, (-9.5, -6.8, 7.6, 10.5)),
              (5, (-5.5, -1.0, 2.8, 6.2, 9.2)), (6, (-7.5, -3.0, 0.6, 5.0))):
    for x in xs:
        P = rallygoer('bl%d_%d' % (k, int(x * 10)), 500 + k * 37 + int(x * 13)); BLEACH.append((P, x, ROWY(k), ROWTOP(k)))
FIELDN = []
for i, (x, y) in enumerate(((-11, -8.8), (-6.5, -9.6), (-4.5, -9.4), (-2, -8.8), (3, -9.8), (7.5, -8.8), (10.5, -9.0), (12, -9.6), (-14.5, -10.2), (15, -10.4))):
    P = rallygoer('fn%d' % i, 900 + i * 41); FIELDN.append((P, x, y))
FIELDN[0][0].who = 'CROWD'
DOLLS = []
_di = 0
def _add_doll(g, x, y, z, kind, sc):
    global _di
    DOLLS.append((g, x, y, z, _di * 1.37, kind, sc)); _di += 1
# deep field crowd — seven jittered rows, kept clear of the press riser and light towers
for ri, gy in enumerate((-12.5, -15.0, -17.5, -20.0, -23.0, -26.0, -30.0)):
    r = random.Random(4000 + ri)
    gx = -30.0 + ri * 0.9
    while gx < 30.5:
        jx = gx + r.uniform(-0.5, 0.5); jy = gy + r.uniform(-0.45, 0.45)
        gx += r.uniform(3.0, 3.8)
        if 20 < jx < 28 and -26.5 < jy < -21.5: continue
        if any(abs(jx - tx) < 0.9 and abs(jy - ty) < 0.9 for tx, ty in TOWER_POS): continue
        g = crowd_doll('fd%d' % _di, 2000 + _di * 29)
        _add_doll(g, jx, jy, 0.0, 0, 0.62 if _di % 23 == 5 else r.uniform(0.9, 1.06))
# seated dolls filling every bleacher row around the gated Persons (row 3 keeps YOUR seat clear)
_rowxs = {}
for P, x, y, z in BLEACH: _rowxs.setdefault(round(y, 2), []).append(x)
for k in range(8):
    xs = _rowxs.get(round(ROWY(k), 2), [])
    step = 1.5 if k < 6 else 2.6
    gx = -11.6
    while gx < 11.8:
        if all(abs(gx - px) > 0.62 for px in xs) and not (k == 3 and abs(gx - SEAT[0]) < 1.0):
            g = crowd_doll('bd%d' % _di, 3000 + _di * 31, seated=True, face=-1)
            _add_doll(g, gx, ROWY(k), ROWTOP(k), 1, random.uniform(0.9, 1.05))
        gx += step
SNIPERS = []
for i, (sx, sy) in enumerate(((18.3, -58.2), (21.6, -57.4))):
    g = crowd_doll('sn%d' % i, 3100 + i, gear=False); g.location = (sx, sy, 6.55); g.rotation_euler = (1.05, 0, 0.2 * i); SNIPERS.append(g)
post_build([]); finish_build()
CHARS = [TRUMP] + AGENTS + [MEDIC] + [P for P, x, y, z in BLEACH] + [P for P, x, y in FIELDN]
SETCHARS = {n: list(CHARS) for n, a, b in SHOTS}

def crowd_energy(t):
    if t < 10.5: return 0.45
    if t < 15: return 1.0
    if t < 27: return 0.55
    if t < 44: return 0.0
    if t < 48: return 0.7
    if t < 56: return 1.0
    return 0.8

def pose_crowd(P, t, x, y, z, face, ph, idx):
    E = crowd_energy(t)
    if 27 <= t < 44:
        duck = ss(28, 30.5, t) * (1 - ss(43, 44.5, t) * 0.0)
        P.pose(t, x, y, face, mode='idle', z=z, crouch=0.6 * duck,
               panic=(0.5 if idx % 2 == 0 else 0.15) * duck)
    else:
        cr = 0.6 * ss(28, 30.5, 27.0) * (1 - ss(44, 46.5, t)) if t >= 44 else 0.0
        wv = min(1.0, E * (0.55 + 0.45 * math.sin(t * 4.6 + ph)))
        P.pose(t, x, y, face + 0.08 * math.sin(t * 0.4 + ph), mode='idle', z=z, crouch=cr,
               wave=wv, talkv=E * 0.5 * max(0.0, math.sin(t * 3.1 + ph)),
               phone=0.8 if idx % 5 == 3 and t > 15 else 0.0)

def animate(t):
    sh = shot_of(t) or 'S01'
    set_sun(3.2, 1.0, 0.42, '#ffe3b8')
    if _bg: _bg.inputs[1].default_value = 0.34
    # ---------------- TRUMP
    if t < 13:
        mover(TRUMP, t, [(10.5, 8.2, 1.8), (13.0, TRUMP_XY[0], TRUMP_XY[1])], 0, z=STAGE_Z)
    elif t < 27:
        pt = 0.55 if 20 <= t < 24.5 else 0.0
        lk = -0.55 * ss(20.5, 22, t) if t < 27 else 0.0
        TRUMP.pose(t, TRUMP_XY[0], TRUMP_XY[1], 0, mode='idle', z=STAGE_Z, point=pt, look=lk)
    elif t < 44:
        if t < 28.6:
            TRUMP.pose(t, TRUMP_XY[0], TRUMP_XY[1], 0, mode='idle', z=STAGE_Z, reach=0.85, look=-0.4)
        else:
            cr = ss(28.6, 30.0, t)
            TRUMP.pose(t, TRUMP_XY[0], TRUMP_XY[1], 0, mode='idle', z=STAGE_Z, crouch=0.8 * cr, bend=0.3 * cr)
    elif t < 52:
        cr = 1 - ss(44, 46, t)
        bend = 0.3 * cr + (0.5 * ss(47.4, 47.9, t) * (1 - ss(48.4, 48.9, t)))
        pt = 0.95 * (0.93 + 0.07 * math.sin(t * 6.5)) * ss(48.6, 49.2, t)
        TRUMP.pose(t, TRUMP_XY[0], TRUMP_XY[1], 0, mode='idle', z=STAGE_Z, crouch=0.8 * cr, bend=bend, point=pt)
    else:
        mover(TRUMP, t, [(52, TRUMP_XY[0], TRUMP_XY[1]), (58.5, 6.6, 0.1)], 0, z=STAGE_Z, point=0.85)
    # ---------------- AGENTS
    for A in AGENTS:
        px, py = AG_POST[A]; rx, ry = AG_RING[A]; ex, ey = AG_ESC[A]
        if t < 27.5:
            A.pose(t, px, py, 0, mode='idle', z=STAGE_Z, look=0.35 * math.sin(t * 0.5 + px))
        elif t < 30:
            mover(A, t, [(27.5, px, py), (30.0, rx, ry)], 0, z=STAGE_Z)
        elif t < 44:
            A.pose(t, rx, ry, yaw_to(TRUMP_XY[0] - rx, TRUMP_XY[1] - ry), mode='idle', z=STAGE_Z, crouch=0.5, bend=0.45)
        elif t < 52:
            cr = 1 - ss(44, 46, t)
            A.pose(t, rx, ry, 0, mode='idle', z=STAGE_Z, crouch=0.5 * cr, bend=0.45 * cr, reach=0.25)
        elif A is AGENTS[2]:  # route in FRONT of the podium, never through it
            mover(A, t, [(52, rx, ry), (54.5, 0.3, -0.85), (58.5, ex, ey)], 0, z=STAGE_Z)
        else:
            mover(A, t, [(52, rx, ry), (58.5, ex, ey)], 0, z=STAGE_Z)
    # ---------------- MEDIC (background, moves up to the barrier after the shots)
    if t < 36: MEDIC.pose(t, 8, -9.5, math.pi, mode='idle', z=0)
    elif t < 42: mover(MEDIC, t, [(36, 8, -9.5), (42, 6.5, -8.7)], math.pi, z=0)
    else: MEDIC.pose(t, 6.5, -8.7, math.pi, mode='idle', z=0, reach=0.3)
    # ---------------- crowds
    for i, (P, x, y, z) in enumerate(BLEACH):
        pose_crowd(P, t, x, y, z, 0.0, i * 1.71, i)
    for i, (P, x, y) in enumerate(FIELDN):
        pose_crowd(P, t, x, y, 0.0, math.pi, i * 2.13 + 0.7, i + 3)
    E = crowd_energy(t)
    for g, x, y, zb, ph, kind, sc in DOLLS:
        if 27 <= t < 44:
            g.location = (x, y, zb); g.scale = (sc, sc, sc * 0.78)
            g.rotation_euler = (0.3 if kind else -0.3, 0, 0.03 * math.sin(ph))
        elif kind:
            g.location = (x, y, zb); g.scale = (sc, sc, sc)
            g.rotation_euler = (0, 0, 0.03 * math.sin(t * 0.8 + ph))
        else:
            g.location = (x, y, zb + 0.045 * E * abs(math.sin(t * 5 + ph))); g.scale = (sc, sc, sc)
            g.rotation_euler = (0, 0, 0.04 * math.sin(t * 0.9 + ph))

def set_cam(t):
    bpy.context.view_layer.update()
    sh = shot_of(t) or 'S01'
    seat = Vector((SEAT[0], SEAT[1], EYE_Z))
    th = head_of(TRUMP)
    if sh == 'S01':
        loc = seat + handheld(t, 0.7); lk = Vector((0.8, 0, 2.2)); lens = 20
        fists = [('hide', None), ('hide', None)] if t < 4 else [('c', (-0.33, -0.48, -0.40)), ('c', (0.33, -0.48, -0.40))]
    elif sh == 'S02':
        loc = seat + handheld(t, 0.8); lk = th; lens = 30
        if 10.5 <= t < 14:
            fists = [('c', (-0.26, -0.24 + 0.05 * math.sin(t * 11), -0.38)), ('c', (0.26, -0.24 - 0.05 * math.sin(t * 11), -0.38))]
        elif t >= 14:
            fists = [('hide', None), ('c', (0.31, -0.26, -0.40))]
        else:
            fists = [('hide', None), ('hide', None)]
    elif sh == 'S03':
        loc = seat + handheld(t, 0.7); lens = 52
        lk = Vector(spath([(20, 0.8, 0.35, 2.75), (21.5, -6.2, -0.6, 3.05), (24.0, -6.2, -0.6, 3.05), (25.5, 0.8, 0.35, 2.75)], t)) if t < 25.5 else th
        fists = [('hide', None), ('c', (0.31, -0.26, -0.40))]
    elif sh == 'S04':
        loc = seat + handheld(t, 1.3) + shake(t, 27.2, 0.45, 0.035) + shake(t, 27.6, 0.4, 0.03) + shake(t, 28.1, 0.5, 0.04)
        loc.z -= 0.55 * ss(31.5, 34, t); loc.y += 0.2 * ss(31.5, 34, t)
        lk = th if t < 30 else Vector((0.8, -0.1, 2.45)); lens = 55
        fists = [('hide', None), ('c', (0.31, -0.26, -0.40))] if t < 28 else [('hide', None), ('hide', None)]
    elif sh == 'S05':
        loc = Vector((SEAT[0], SEAT[1] + 0.35, ROWTOP(3) + 0.92)) + handheld(t, 0.9)
        lk = Vector((0.8, -0.2, 2.5)); lens = 28
        fists = [('hide', None), ('hide', None)]
    elif sh == 'S06':
        u = ss(44, 46, t)
        loc = Vector((SEAT[0], L(SEAT[1] + 0.35, SEAT[1], u), L(ROWTOP(3) + 0.92, EYE_Z, u))) + handheld(t, 0.9)
        lk = th; lens = 55
        fists = [('hide', None), ('c', (0.36, 0.10, -0.34))] if t >= 48.6 else [('hide', None), ('hide', None)]
    else:
        loc = seat + handheld(t, 0.8); lk = th; lens = 36
        fists = [('hide', None), ('c', (0.31, -0.26, -0.40))]
    CAM.data.lens = lens
    return finish_cam(t, loc, lk, fists)

run_main()
