"""POV Harambe — Part 2 "Ten Minutes". MOM (YOU) for the first code call (0-14 s), then MILO's eyes
for the whole ten minutes in the moat (14-68.6 s). The shot is SOUND ONLY + a black card (comp
BLACKS 64.8-68.6 s) — no impact frame, no body. Back to MOM at 68.6 s for the rescue + reunion.
Raw 0-72 s; comp adds the closing card to 78 s."""
import os
LINES_FILE = 'hv2lines.json'
SHOTS = [('S01', 0.0, 14.0), ('S02', 14.0, 28.0), ('S03', 28.0, 40.0), ('S04', 40.0, 46.0), ('S05', 46.0, 58.0),
         ('S06', 58.0, 68.6), ('S07', 68.6, 78.0)]
END_T = 72.0
SLEEVE_C = '#c8102e'; CUFF_C = '#e8e2d4'
_D = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_D, 'chcore.py')).read())
exec(open(os.path.join(_D, 'povworld.py')).read())
exec(open(os.path.join(_D, 'hprops.py')).read())
FISTCHK = ()
zoo_grounds(); gorilla_world(); ramp_ladder()
dome(0, 'ch_sky_day.png', 0.62)
TRAIN = train_group()
STATUE = bronze_gorilla('statue'); STATUE['root'].location = (14, -6, 1.1)
# two elephants, far west behind their fence (static background)
for nm, ex, ey, ef in (('ele1', -30, -11, 0.7), ('ele2', -33, -3, 0.4)):
    sphere(nm + 'b', (1.5, 2.1, 1.4), (ex, ey, 1.5), '#8a8a90', seg=14, ring=9)
    sphere(nm + 'h', (0.85, 0.85, 0.85), (ex + 1.6 * math.sin(ef), ey - 1.9 * math.cos(ef) * -1, 1.8), '#8a8a90', seg=12, ring=8)
    cyl(nm + 'tr', 0.16, 1.5, (ex + 1.7 * math.sin(ef), ey + 1.8, 1.0), '#83838a', rot=(0.35, 0, 0), verts=10)
    for dx, dy in ((-0.9, -1.2), (0.9, -1.2), (-0.9, 1.2), (0.9, 1.2)):
        cyl(nm + 'leg', 0.26, 1.1, (ex + dx, ey + dy, 0.55), '#83838a', verts=10)
    sphere(nm + 'ear', (0.1, 0.62, 0.55), (ex + 1.15 * math.sin(ef) - 0.55, ey + 1.4, 1.85), '#7d7d84', seg=9, ring=6)

DAD = dad('dad'); DAD.who = 'DAD'
MILO = kid('milo', '#c8102e', h=0.62); MILO.who = 'MILO'; MILO.riding = True; DAD.riding = True
SIB1 = kid('sib1', '#e8c832', h=0.74, skin='#d29a6c'); SIB2 = kid('sib2', '#2a6a5a', h=0.52, skin='#f0c4a0')
KEEPER = keeper('keeper', female=True, skin='#b57a52', hair='#1a1410'); KEEPER.who = 'KEEPER'
STRANGER = visitor('stranger', 77)
KEEPER2 = keeper('keeper2', female=False, skin='#8a5a3a', hair='#101010')
DART = Person('dart', skin='#c89878', top='#23272e', legs='#23272e', shoes='#141414', hair='#14100c', hairstyle='short')
box('dartcap', (0.21, 0.24, 0.09), (0, 0.01, 0.17), '#23272e', DART.head, bevel=0.03)
FF1 = firefighter('ff1'); FF2 = firefighter('ff2')
WALKERS = [visitor('wk%d' % k, 100 + k * 7) for k in range(6)]
RAILERS = [visitor('rl%d' % k, 300 + k * 11) for k in range(5)]
HARAMBE = gorilla('harambe', silver=True, s=1.18)
FEM1 = gorilla('fem1', silver=False, s=0.95); FEM2 = gorilla('fem2', silver=False, s=0.92)
PLUSH = plush_gorilla('plush'); PLUSH.scale = (1, 1, 1)
STROL = stroller('stroller')
SPLASH = [sphere('splash%d' % k, (0.05, 0.05, 0.05), (0, 0, -999), '#cfe8f2', dyn=True, seg=7, ring=5) for k in range(14)]
DYN = [TRAIN] + [PLUSH] + [STROL] + SPLASH + [HARAMBE['root'], FEM1['root'], FEM2['root'], STATUE['root']]
post_build(DYN); finish_build()
CHARS = [DAD, MILO, SIB1, SIB2, KEEPER, KEEPER2, DART, FF1, FF2, STRANGER] + WALKERS + RAILERS
SETCHARS = {n: list(CHARS) for n, a, b in SHOTS}
for _n in ('S02', 'S03', 'S04', 'S05', 'S06'): SETCHARS[_n] = [c for c in CHARS if c is not MILO]
RAILSPOTS = [(-11, -3.3), (-8.5, -3.15), (-5.5, -3.35), (8.6, -4.6), (12.5, -4.4)]
WLANES = [[(0, -13, -25.5), (34, 13, -25.5), (68, -13, -25.5), (102, 13, -25.5)],
          [(0, 5.4, -24), (37, 5.4, -4.5), (74, 5.4, -24), (111, 5.4, -4.5)],
          [(0, -2.8, -5), (41, -2.8, -24), (82, -2.8, -5), (123, -2.8, -24)],
          [(0, 13, -28.5), (31, -13, -28.5), (62, 13, -28.5), (93, -13, -28.5)],
          [(0, 2.8, -23), (43, 2.8, -6), (86, 2.8, -23), (129, 2.8, -6)],
          [(0, -13, -29.8), (36, 13, -29.8), (72, -13, -29.8), (108, 13, -29.8)]]

def animate(t):
    sh = shot_of(t) or 'S01'
    set_sun(3.4, 0.35, 0.62)
    if _bg: _bg.inputs[1].default_value = 0.34
    gorilla_pose(STATUE, t, 14, -6, -0.5, z=1.1, stand=1.0)
    TRAIN.location = (-70, -12.5, 0.05)
    # the plaza has emptied: walkers cluster far south, watching; the rail crowd is frozen/panicking
    for k, P in enumerate(WALKERS):
        P.pose(t, -10 + k * 3.6, -25.5 + (k % 2) * 1.5, math.pi, mode='idle', z=0, phone=0.8 if k in (1, 4) else 0.0, panic=0.4)
    for k, P in enumerate(RAILERS):
        x, y = RAILSPOTS[k]
        P.pose(t, x, y, math.pi, mode='idle', z=0, phone=0.85 if k in (0, 3) else 0.0, panic=0.55)
    # ---- gorillas: the females retreat to the shelter end; Harambe owns the moat
    gorilla_pose(FEM1, t, -13 + 0.3 * math.sin(t * 0.1), 29, 0.6, z=YARD_Z, stand=0.1)
    gorilla_pose(FEM2, t, 14, 30 + 0.3 * math.sin(t * 0.13 + 2), -0.7, z=YARD_Z, stand=0.0)
    if t < 14:      # S01: still down at the boy after the fall (continuity with P1 S08)
        hx, hy, hz, hstand, hstride = 3.4, 4.4, MOAT_Z + 0.1, 0.35, 0.0
    elif t < 28:    # S02: he comes to the boy and stands over him
        hx, hy = spath([(14, 3.4, 4.4), (20, 3.2, 4.5), (28, 3.0, 4.6)], t); hz = MOAT_Z + 0.1
        hstand = 0.35 + 0.5 * ss(20, 24, t); hstride = 0.4
    elif t < 40:    # S03: the slow circle
        hx, hy = spath([(28, 5.5, 6.5), (32, 0.5, 7.6), (36, -1.5, 4.8), (40, 2.8, 3.6)], t); hz = MOAT_Z + 0.1
        hstand = 0.25; hstride = 0.8
    elif t < 46:    # S04: the sniff — head low, close
        hx, hy, hz, hstand, hstride = 2.7, 4.7, MOAT_Z + 0.1, 0.15, 0.0
    elif t < 58:    # S05: he sits with the boy between his legs, gentle
        hx, hy, hz, hstand, hstride = 3.1, 5.5, MOAT_Z + 0.05, 0.3, 0.0
    elif t < 64.8:  # S06: the drag to the grotto, then standing over him
        hx, hy = spath([(58, 3.0, 5.4), (61, -1.2, 7.0), (64.8, -1.2, 7.2)], t); hz = MOAT_Z + 0.1
        hstand = 0.2 + 0.55 * ss(61, 63, t); hstride = 0.7 if t < 61 else 0.0
    else:           # the shot has happened (sound only, on the black card): he is gone from frame
        hx, hy, hz, hstand, hstride = -6.0, 12.0, YARD_Z, 0.0, 0.0
    if t < 68.6:
        gorilla_pose(HARAMBE, t, hx, hy, yaw_to(0.2 - hx, 3.2 - hy) if t >= 14 else -2.6, z=hz, stand=hstand, stride=hstride,
                     reach=0.6 if 40 <= t < 46 else 0.0)
    else:
        gorilla_pose(HARAMBE, t, hx, hy, 0.8, z=hz, stand=0.0, stride=0.0)
    # ---- splash rings where he steps (S03) and at the drag (S06)
    for k, o in enumerate(SPLASH):
        if 28 <= t < 40:
            u = (t * 0.9 + k * 0.37) % 1.0
            o.location = (hx + math.cos(k * 2.4) * 0.55, hy + math.sin(k * 2.4) * 0.55, WATER_Z + 0.03 + 0.1 * math.sin(u * 3.14))
            o.scale = (0.6 + u, 0.6 + u, 0.3)
        elif 58 <= t < 61.5:
            u = (t * 1.3 + k * 0.29) % 1.0
            o.location = (-0.4 + math.cos(k * 2.1) * 0.8, 6.8 + math.sin(k * 2.1) * 0.8, WATER_Z + 0.03 + 0.12 * math.sin(u * 3.14))
            o.scale = (0.7 + u, 0.7 + u, 0.3)
        else: o.location = (0, 0, -999)
    # ---- people
    if sh == 'S01':   # MOM: the code call. Dad held back at the rail; the keeper runs in.
        MILO.pose(t, 0.35, 3.2, 0.0, mode='idle', z=MOAT_Z, wave=0.5)
        mover(KEEPER, t, [(0, 14, -3.6), (6, 5.5, -3.3), (14, 5.5, -3.3)], math.pi * 0.9)
        DAD.pose(t, 1.9, -3.5, math.pi, mode='idle', z=0, panic=0.85, reach=0.7)
        SIB1.pose(t, -3.4, -5.2, 2.6, mode='idle', z=0, panic=0.5)
        SIB2.pose(t, -2.9, -4.3, 2.8, mode='idle', z=0, panic=0.4)
        STRANGER.pose(t, -4.3, -4.6, 0.9, mode='idle', z=0, phone=0.9)
        STROL.location = (3.3, -5.6, 0); STROL.rotation_euler = (0, 0, math.pi - 0.3)
        PLUSH.location = (0.35, -2.0, 0.92); PLUSH.rotation_euler = (0, 0, math.pi)
        KEEPER2.pose(t, 14, 12, -1.2, mode='idle', z=YARD_Z)
        DART.pose(t, -10, 30.6, 0.2, mode='idle', z=YARD_Z)
        FF1.pose(t, 16, 14, -1.0, mode='idle', z=YARD_Z); FF2.pose(t, 17.2, 15.5, -1.2, mode='idle', z=YARD_Z)
    elif sh in ('S02', 'S03', 'S04', 'S05', 'S06'):   # MILO's eyes — the rail world is backdrop
        KEEPER.pose(t, 5.5, -3.3, math.pi * 0.9, mode='idle', z=0, phone=0.6)
        DAD.pose(t, 1.9, -3.5, math.pi, mode='idle', z=0, panic=0.8, reach=0.6)
        SIB1.pose(t, -3.4, -5.2, 2.6, mode='idle', z=0, panic=0.4)
        SIB2.pose(t, -2.9, -4.3, 2.8, mode='idle', z=0)
        STRANGER.pose(t, -4.3, -4.6, 0.9, mode='idle', z=0, phone=0.9)
        STROL.location = (3.3, -5.6, 0); STROL.rotation_euler = (0, 0, math.pi - 0.3)
        PLUSH.location = (0.35, -2.0, 0.92); PLUSH.rotation_euler = (0, 0, math.pi)
        KEEPER2.pose(t, 14, 12, -1.2, mode='idle', z=YARD_Z, reach=0.3)
        if t >= 49.5: DART.pose(t, -10, 30.6, 0.2, mode='idle', z=YARD_Z, crouch=0.65, reach=0.8)
        else: DART.pose(t, -10, 30.6, 0.2, mode='idle', z=YARD_Z)
        FF1.pose(t, 16, 14, -1.0, mode='idle', z=YARD_Z); FF2.pose(t, 17.2, 15.5, -1.2, mode='idle', z=YARD_Z)
    else:   # S07: the rescue — FF2 wades in, FF1 carries Milo up the ramp; Mom gets him back
        KEEPER.pose(t, 7.5, -3.2, math.pi, mode='idle', z=0, phone=0.8)
        DAD.pose(t, 2.4, -4.4, math.pi * 0.8, mode='idle', z=0, reach=0.5)
        SIB1.pose(t, -3.4, -5.2, 2.6, mode='idle', z=0)
        SIB2.pose(t, -2.9, -4.3, 2.8, mode='idle', z=0)
        STRANGER.pose(t, -4.3, -4.6, 0.9, mode='idle', z=0, phone=0.9)
        STROL.location = (3.3, -5.6, 0); STROL.rotation_euler = (0, 0, math.pi - 0.3)
        PLUSH.location = (0.35, -2.0, 0.92); PLUSH.rotation_euler = (0, 0, math.pi)
        KEEPER2.pose(t, 10.5, 10.5, -0.8, mode='idle', z=YARD_Z, reach=0.4)
        DART.pose(t, -10, 30.6, 0.2, mode='idle', z=YARD_Z)
        mover(FF2, t, [(68.6, 5.2, 5.0), (70.5, 3.4, 4.8), (78, 3.4, 4.8)], yaw_to(-1, -0.2), z=MOAT_Z + 0.25)   # wading: feet under the surface
        if t < 71:
            MILO.pose(t, 2.2, 4.4, 2.8, mode='idle', z=MOAT_Z)
            FF1.pose(t, 8, 4.2, -1.4, mode='idle', z=MOAT_Z + 0.25)
        else:
            fx, fy, fz = spath([(71, 8.0, 4.6, MOAT_Z + 0.25), (74, 8.0, 6.4, -3.85), (76.5, 8.0, 9.8, YARD_Z), (78, 8.0, 9.8, YARD_Z)], t)
            FF1.pose(t, fx, fy, math.pi, mode='walk' if t < 76.5 else 'idle', z=fz)
            MILO.pose(t, fx, fy - 0.42, math.pi, mode='idle', sit=True, z=fz + 0.52)

def set_cam(t):
    bpy.context.view_layer.update()
    sh = shot_of(t) or 'S01'; fists = [('hide', None), ('hide', None)]; lens = 17.5
    hh = HARAMBE['head'].matrix_world.translation
    if sh == 'S01':   # MOM: over the rail — her boy, tiny, below; then up to the keeper's call
        loc = Vector((0.6, -4.2, 1.68)) + handheld(t, 1.6) + shake(t, 3.0, 0.8, 0.012)
        lk = Vector((0.35, 3.2, -3.4)).lerp(head_of(KEEPER), ss(8.8, 9.6, t) * (1 - ss(12.5, 13.5, t)))
        fists = [('c', (-0.33, -0.3, -0.4)), ('c', (0.33, -0.3, -0.4))]
    elif sh == 'S02':   # SWITCH: Milo — Harambe stands over him
        loc = Vector((0.2, 3.0, -3.6)) + handheld(t, 1.2); lk = hh + Vector((0, 0, 0.25))
    elif sh == 'S03':   # the circle, tracked
        loc = Vector((2.2, 4.6, -3.6)) + handheld(t, 1.1); lk = hh + Vector((0, 0, 0.1))
    elif sh == 'S04':   # the sniff — his face fills the frame
        loc = Vector((2.2, 4.3, -3.62)) + handheld(t, 0.9); lk = hh
        fists = [('c', (-0.16, -0.14, -0.3)), ('hide', None)]
    elif sh == 'S05':   # between his legs: the rail far above, Mom a silhouette
        loc = Vector((2.3, 4.3, -3.6)) + handheld(t, 1.0)
        lk = hh.lerp(Vector((0.6, -4.2, 1.6)), 0.45 + 0.3 * math.sin(t * 0.4))
        fists = [('c', (-0.18, -0.16, -0.32)), ('c', (0.18, -0.16, -0.32))] if 50 < t < 54 else [('hide', None), ('hide', None)]
    elif sh == 'S06':   # the drag, then the sky — then the card (comp blacks 64.8-68.6)
        p = spath([(58, 2.3, 4.5, -3.6), (61, -1.8, 6.7, -3.55), (64.8, -1.8, 6.9, -3.5)], t)
        loc = Vector(p) + handheld(t, 1.5) + (shake(t, 58.2, 2.5, 0.02) if t < 61.5 else Vector((0, 0, 0)))
        lk = hh + Vector((0, 0, 0.3)) if t < 61 else Vector((-1.2, 7.4, -1.0))
    else:               # S07 MOM: the ramp carry, then down into her own arms
        loc = Vector((0.6, -4.2, 1.66)) + handheld(t, 1.3)
        lk = Vector((8.0, 7.5, -3.4)).lerp(Vector((0.6, -3.4, 0.7)), ss(76.3, 77.3, t))
        fists = [('c', (-0.3, -0.28, -0.42)), ('c', (0.3, -0.28, -0.42))] if t >= 76.3 else [('c', (-0.33, -0.3, -0.4)), ('c', (0.33, -0.3, -0.4))]
    CAM.data.lens = lens
    return finish_cam(t, loc, lk, fists)


run_main()
