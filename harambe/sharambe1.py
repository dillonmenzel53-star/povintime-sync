"""POV Harambe — Part 1 "A Day at the Zoo". Cincinnati Zoo, Sat 28 May 2016.
BLENDED POV (Dillon's call): camera is MOM (YOU) until SWITCH 1 at 56 s, drops to MILO for the
climb + moat (56-68 s), back to MOM at 68 s for the empty rail. Hook 0-3 s = the Part 2 moat
moment teased first (Milo's eyes, Harambe standing over him). Raw 0-72 s."""
import os
LINES_FILE = 'hv1lines.json'
SHOTS = [('S01', 0.0, 3.0), ('S02', 3.0, 12.0), ('S03', 12.0, 21.0), ('S04', 21.0, 30.0), ('S05', 30.0, 46.0),
         ('S06', 46.0, 56.0), ('S07', 56.0, 62.0), ('S08', 62.0, 68.0), ('S09', 68.0, 72.0)]
END_T = 72.0
SLEEVE_C = '#b5526a'; CUFF_C = '#f0e6d2'
_D = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_D, 'chcore.py')).read())
exec(open(os.path.join(_D, 'povworld.py')).read())
exec(open(os.path.join(_D, 'hprops.py')).read())
FISTCHK = ()
zoo_grounds(); gorilla_world(); ramp_ladder()
dome(0, 'ch_sky_day.png', 0.72)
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
WALKERS = [visitor('wk%d' % k, 100 + k * 7) for k in range(6)]
RAILERS = [visitor('rl%d' % k, 300 + k * 11) for k in range(9)]
HARAMBE = gorilla('harambe', silver=True, s=1.18)
FEM1 = gorilla('fem1', silver=False, s=0.95); FEM2 = gorilla('fem2', silver=False, s=0.92)
PLUSH = plush_gorilla('plush'); PLUSH.scale = (1, 1, 1)
STROL = stroller('stroller')
STROL2 = stroller('stroller2'); STROL2.location = (-13.8, -4.9, 0); STROL2.rotation_euler = (0, 0, 0.4)
SPLASH = [sphere('splash%d' % k, (0.05, 0.05, 0.05), (0, 0, -999), '#cfe8f2', dyn=True, seg=7, ring=5) for k in range(14)]
DYN = [TRAIN] + [PLUSH] + [STROL] + [STROL2] + SPLASH + [HARAMBE['root'], FEM1['root'], FEM2['root'], STATUE['root']]
post_build(DYN); finish_build()
CHARS = [DAD, MILO, SIB1, SIB2, KEEPER, STRANGER] + WALKERS + RAILERS
SETCHARS = {n: list(CHARS) for n, a, b in SHOTS}
RAILSPOTS = [(-11, -3.3), (-8.5, -3.15), (-5.5, -3.35), (7.5, -3.2), (10.5, -3.4),
             (-14, -3.25), (-2.5, -3.2), (4.5, -3.3), (13.8, -3.3)]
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
    STATUE_P = gorilla_pose(STATUE, t, 14, -6, -0.5, z=1.1, stand=1.0)
    # ---- background life: lane walkers + rail crowd (present all day)
    for k, P in enumerate(WALKERS):
        mover(P, t, WLANES[k], 0.0, phone=0.5 if k == 2 else 0.0)
    for k, P in enumerate(RAILERS):
        x, y = RAILSPOTS[k]
        P.pose(t, x + 0.15 * math.sin(t * 0.3 + k), y, math.pi + 0.2 * math.sin(t * 0.4 + k), mode='idle', z=0.0,
               phone=0.7 if k in (1, 5, 7) else 0.0, look=0.3 * math.sin(t * 0.5 + k))
    # ---- gorillas in the yard
    if t < 30: hx, hy = -12 + t * 0.35, 19.0
    elif t < 46:
        hx, hy = spath([(30, -1.5, 19.0), (38, 3.0, 20.5), (46, 7.0, 21.5)], t)
    elif t < 62: hx, hy = 7.0, 21.5
    else:
        hx, hy = spath([(62, 8.0, 9.5), (65, 8.0, 6.0), (68, 3.4, 4.4)], t)
    hz = YARD_Z if hy > 7.6 else (MOAT_Z + 0.1 if hy < 5.2 else -3.8)
    hface = 1.57 if t < 30 else (1.35 if t < 46 else (-0.35 if t < 62 else yaw_to(-1, -0.25)))
    gorilla_pose(HARAMBE, t, hx, hy, hface, z=hz, stand=0.55 if 30 <= t < 46 else 0.0, stride=1.0 if (t < 46 or t >= 62) else 0.0)
    gorilla_pose(FEM1, t, -8 + 0.4 * math.sin(t * 0.1), 27, 0.8, z=YARD_Z, stand=0.1)
    gorilla_pose(FEM2, t, 13, 29 + 0.3 * math.sin(t * 0.13 + 2), -0.6, z=YARD_Z, stand=0.0)
    # ---- the train crosses behind the plaza during S03
    if 13.5 < t < 21.5: TRAIN.location = (-40 + (t - 13.5) * 8.5, -12.5, 0.05)
    else: TRAIN.location = (-70, -12.5, 0.05)
    # ---- splash (the fall, ~60 s)
    for k, o in enumerate(SPLASH):
        u = t - 59.9 - k * 0.03
        if 0 <= u < 0.75:
            a = k * 2.4; o.location = (0.2 + math.cos(a) * 0.3 * u * 2, 3.0 + math.sin(a) * 0.3 * u * 2, -3.8 + 1.5 * u - 2.2 * u * u)
        else: o.location = (0, 0, -999)
    # ---- family choreography
    if sh == 'S02':
        if t < 8.5:   # walking in under the arch, drifting west toward the gift shop
            mover(DAD, t, [(3, -1.4, -24.5), (8.5, -6.0, -20.8)], yaw_to(-4.6, 3.7))
            dx, dy = spath([(3, -1.4, -24.5), (8.5, -6.0, -20.8)], t)
            MILO.pose(t, dx, dy, yaw_to(-4.6, 3.7), mode='idle', sit=True, z=1.38, wave=0.7 if t > 5 else 0.0)
            mover(SIB1, t, [(3, 1.8, -24), (8.5, -4.4, -18.8)], yaw_to(-6.2, 5.2))
            mover(SIB2, t, [(3, 2.6, -25.5), (8.5, -3.3, -19.4)], yaw_to(-5.9, 6.1))
            sx, sy = spath([(3, 0.9, -25.5), (8.5, -2.6, -21.2)], t)
            STROL.location = (sx, sy, 0); STROL.rotation_euler = (0, 0, math.pi + 0.5)
            PLUSH.location = (dx + 0.3, dy - 0.1, 2.0); PLUSH.rotation_euler = (0, 0, math.pi)
        else:         # gift-shop stop: Milo gets the plush gorilla
            DAD.pose(t, -6.0, -20.8, -1.9, mode='idle', z=0, crouch=0.25)
            MILO.pose(t, -6.9, -19.3, -1.7, mode='idle', z=0, reach=0.5)
            SIB1.pose(t, -4.6, -19.0, -2.2, mode='idle', z=0, point=0.6)
            SIB2.pose(t, -3.5, -19.6, -2.6, mode='idle', z=0)
            STROL.location = (-2.8, -21.5, 0); STROL.rotation_euler = (0, 0, 2.6)
            PLUSH.location = (-6.7, -19.5, 0.62); PLUSH.rotation_euler = (0, 0, -1.7)
        KEEPER.pose(t, 5.5, -3.3, math.pi, mode='idle', z=0)
        STRANGER.pose(t, -6, -12.6, 1.2, mode='idle', z=0, phone=0.7)
    elif sh == 'S03':
        mover(DAD, t, [(12, -4.6, -14.6), (21, -4.0, -14.2)], math.pi * 0.8)
        MILO.pose(t, -5.3, -14.4, -1.2, mode='idle', z=0, point=0.7)
        SIB1.pose(t, -3.9, -15.6, -1.4, mode='idle', z=0, point=0.5)
        SIB2.pose(t, -3.3, -13.9, -1.1, mode='idle', z=0)
        STROL.location = (0.6, -15.5, 0); STROL.rotation_euler = (0, 0, 2.8)
        PLUSH.location = (-5.1, -14.6, 0.62); PLUSH.rotation_euler = (0, 0, -1.2)
        KEEPER.pose(t, 5.5, -3.3, math.pi, mode='idle', z=0)
        STRANGER.pose(t, -6, -12.6, 0.6, mode='idle', z=0, phone=0.6)
    elif sh == 'S04':
        mover(DAD, t, [(21, 1.9, -7.2), (30, 2.1, -6.8)], math.pi, phone=0.85)
        MILO.pose(t, -1.6, -7.6, 0.4, mode='idle', z=0, look=0.4 * math.sin(t))
        SIB1.pose(t, 2.7, -8.6, -0.5, mode='idle', z=0)
        SIB2.pose(t, -2.5, -9.2, 0.9, mode='idle', z=0, wave=0.5 if 26 < t < 27.5 else 0.0)
        STROL.location = (3.6, -8.2, 0); STROL.rotation_euler = (0, 0, math.pi)
        PLUSH.location = (-1.35, -7.8, 0.62); PLUSH.rotation_euler = (0, 0, 0.4)
        KEEPER.pose(t, 5.5, -3.3, math.pi, mode='idle', z=0)
        STRANGER.pose(t, -7, -14, 1.0, mode='idle', z=0)
    elif sh in ('S05', 'S06'):
        DAD.pose(t, 2.3, -5.0 if sh == 'S06' else -3.7, yaw_to(1.9 - 2.3, -5.3 + 5.0) if sh == 'S06' else math.pi,
                 mode='idle', z=0, crouch=0.55 if sh == 'S06' else 0.0, phone=0.0 if sh == 'S06' else 0.4)
        if sh == 'S05':
            MILO.pose(t, 0.9, -3.05, math.pi, mode='idle', z=0, reach=0.4)
            PLUSH.location = (1.15, -3.25, 0.62); PLUSH.rotation_euler = (0, 0, math.pi)
        else:
            mx, my = spath([(54, 0.9, -3.05), (56.5, 0.35, -1.15)], t) if t >= 54 else (0.9, -3.05)
            MILO.pose(t, mx, my, math.pi, mode='walk' if t >= 54 else 'idle', z=0, crouch=0.45 if t >= 54 else 0.0, reach=0.4)
            PLUSH.location = (0.35, -2.0, 0.92) if t >= 55.5 else (1.15, -3.25, 0.62); PLUSH.rotation_euler = (0, 0, math.pi)
        SIB1.pose(t, -2.3, -3.9, math.pi, mode='idle', z=0, reach=0.3)
        SIB2.pose(t, 3.1, -4.1, math.pi * 0.8, mode='idle', z=0)
        STROL.location = (1.9, -5.3, 0) if sh == 'S06' else (3.4, -4.8, 0); STROL.rotation_euler = (0, 0, math.pi - 0.4 if sh == 'S06' else math.pi)
        KEEPER.pose(t, 5.5, -3.3, math.pi * 0.9, mode='idle', z=0, talkv=0.0)
        if sh == 'S05': STRANGER.pose(t, -6, -12.6, 1.0, mode='idle', z=0)
        else: mover(STRANGER, t, [(46, -6, -12.6), (52, -2.7, -4.5), (56, -2.7, -4.5)], yaw_to(0.6 + 2.7, -4.2 + 4.5))
    elif sh in ('S07', 'S08'):
        hide([MILO.root] + list(MILO.root.children_recursive), True)
        DAD.pose(t, 2.3, -5.0, -2.6, mode='idle', z=0, crouch=0.55)
        SIB1.pose(t, -2.3, -3.9, math.pi, mode='idle', z=0)
        SIB2.pose(t, 3.1, -4.1, math.pi * 0.8, mode='idle', z=0)
        STROL.location = (1.9, -5.3, 0); STROL.rotation_euler = (0, 0, math.pi - 0.4)
        PLUSH.location = (0.35, -2.0, 0.92); PLUSH.rotation_euler = (0, 0, math.pi)
        KEEPER.pose(t, 5.5, -3.3, math.pi * 0.9, mode='idle', z=0)
        STRANGER.pose(t, -2.7, -4.5, yaw_to(0.6 + 2.7, -4.2 + 4.5), mode='idle', z=0)
    else:   # S09 + S01: Mom at the rail / the hook's rail crowd; Milo visible down in the moat (S09)
        hide([MILO.root] + list(MILO.root.children_recursive), sh == 'S01')
        if sh == 'S09': MILO.pose(t, 0.35, 3.2, 0.0, mode='idle', z=MOAT_Z, wave=0.4)
        DAD.pose(t, 2.3, -4.6, 0.4, mode='idle', z=0, panic=0.7)
        SIB1.pose(t, -2.3, -3.9, math.pi, mode='idle', z=0, panic=0.5)
        SIB2.pose(t, 3.1, -4.1, math.pi * 0.8, mode='idle', z=0)
        STROL.location = (1.9, -5.3, 0); STROL.rotation_euler = (0, 0, math.pi - 0.4)
        PLUSH.location = (0.35, -2.0, 0.92); PLUSH.rotation_euler = (0, 0, math.pi)
        KEEPER.pose(t, 5.5, -3.3, math.pi * 0.9, mode='idle', z=0, panic=0.4)
        STRANGER.pose(t, -2.7, -4.5, 0.8, mode='idle', z=0, panic=0.6)

def set_cam(t):
    bpy.context.view_layer.update()
    sh = shot_of(t) or 'S01'; fists = [('hide', None), ('hide', None)]; lens = 17.5
    hh = HARAMBE['head'].matrix_world.translation
    if sh == 'S01':   # hook: Milo's eyes in the moat, Harambe over him (Part 2 moment)
        loc = Vector((0.2, 3.0, -3.6)) + handheld(t, 1.2); lk = Vector((3.4, 4.6, -3.2))
    elif sh == 'S02':
        if t < 8.5:
            u = ss(3, 8.5, t); loc = Vector((L(0, -2.5, u), L(-26, -21.5, u), 1.62 + 0.03 * abs(math.sin(t * 6)))) + handheld(t, 0.8)
            lk = head_of(DAD); fists = [('c', (0.3, -0.3, -0.42)), ('hide', None)]
        else:
            loc = Vector((-3.4, -19.6, 1.62)) + handheld(t, 0.6); lk = Vector((-6.9, -19.3, 0.8))
    elif sh == 'S03':
        loc = Vector((-4.2, -16.5, 1.62)) + handheld(t, 0.7)
        lk = Vector((-30, -8, 1.6)).lerp(Vector((26, -12.5, 1.2)), ss(16.3, 17.2, t))
        fists = [('c', (-0.3, -0.25, -0.45)), ('hide', None)]
    elif sh == 'S04':
        u = ss(21, 30, t); loc = Vector((0, L(-9.5, -6.5, u), 1.62 + 0.03 * abs(math.sin(t * 6)))) + handheld(t, 0.8)
        lk = head_of(MILO) if t < 24.5 else (head_of(SIB1) if t < 26 else (head_of(SIB2) if t < 27.5 else Vector((0, 4, 0.5))))
    elif sh == 'S05':
        loc = Vector((0, -4.35, 1.62)) + handheld(t, 0.7); lk = hh + Vector((0, 0, 0.3))
        fists = [('c', (-0.33, -0.3, -0.4)), ('c', (0.33, -0.3, -0.4))]
    elif sh == 'S06':
        loc = Vector((0.6, -4.2, 1.62)) + handheld(t, 0.9)
        lk = Vector((1.9, -5.3, 0.7)).lerp(head_of(STRANGER), ss(51, 52, t) * (1 - ss(55.3, 56, t)) + ss(55.3, 56, t) * 0.0)
        if t >= 55.3: lk = Vector((1.9, -5.3, 0.7)).lerp(Vector((0.9, -3.0, 1.0)), ss(55.3, 56, t))
        fists = [('c', (0.28, -0.3, -0.42)), ('hide', None)]
    elif sh == 'S07':   # SWITCH 1: Milo's eyes — the climb
        p = spath([(56, 0.35, -1.2, 0.95), (58, 0.25, -0.2, 0.8), (59.2, 0.22, 0.5, 0.62), (60.2, 0.2, 1.7, -1.6), (60.9, 0.2, 2.7, -3.5), (62, 0.2, 3.0, -3.6)], t)
        loc = Vector(p) + handheld(t, 1.1); lk = Vector((0.2 + 0.3 * math.sin(t), 8.0, -3.2))
        fists = [('c', (-0.2, -0.18, -0.35)), ('c', (0.2, -0.18, -0.35))] if t < 59.5 else [('hide', None), ('hide', None)]
    elif sh == 'S08':   # Milo in the moat: wonder
        loc = Vector((0.2, 3.0, -3.6)) + handheld(t, 1.3); lk = hh + Vector((0, 0, 0.2))
    else:               # S09: Mom — the empty rail
        loc = Vector((0.6, -4.2, 1.68)) + handheld(t, 1.8) + shake(t, 68.2, 0.5, 0.02)
        lk = Vector((0.35, -2.0, 0.95)).lerp(Vector((0.3, 3.2, -3.6)), ss(70.3, 71.0, t))
        fists = [('c', (-0.33, -0.3, -0.4)), ('c', (0.33, -0.3, -0.4))]
    CAM.data.lens = lens
    return finish_cam(t, loc, lk, fists)

run_main()
