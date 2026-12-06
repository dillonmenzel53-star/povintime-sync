"""POV Harambe — Part 3 "The World Reacts". MOM (YOU) throughout. The living-room TV days
(S01-S04, KIT set), then the returns: Gorilla World's new barrier (S05a, zoo set), the Bowling
Green bronze in New York (S05b, LIV set), and the statue at the zoo (S06). Raw 0-86 s; the comp
adds the memorial card to 94 s. No Harambe — he is gone; only statues, flowers and a plush."""
import os
LINES_FILE = 'hv3lines.json'
SHOTS = [('S01', 0.0, 14.0), ('S02', 14.0, 26.0), ('S03', 26.0, 40.0), ('S04', 40.0, 58.0),
         ('S05', 58.0, 78.0), ('S06', 78.0, 86.0)]
END_T = 86.0
SLEEVE_C = '#b5526a'; CUFF_C = '#f0e6d2'
_D = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_D, 'chcore.py')).read())
exec(open(os.path.join(_D, 'povworld.py')).read())
exec(open(os.path.join(_D, 'hprops.py')).read())
FISTCHK = ()
KIT = 12000.0; LIV = 36000.0
zoo_grounds(); gorilla_world(); ramp_ladder()
new_barrier(-2.45)   # the 2016 barrier stands 45 cm in front of the old rail line
home_set(KIT)
box('nightsky', (9, 0.1, 4.2), (KIT, 4.7, 2.0), '#2a3a55')
sphere('moon', (0.35, 0.1, 0.35), (KIT - 2.0, 4.75, 2.9), '#e8ecf2', emit=1.2, seg=10, ring=7)
BULL = nyc_set(LIV)
horizon(LIV, 0, mood='day', flat_r=55.0, seed=11)
dome(0, 'ch_sky_day.png', 0.72); dome(KIT, 'ch_sky_night2.png', 0.3); dome(LIV, 'ch_sky_day.png', 0.72)
STATUE = bronze_gorilla('statue'); 
NYCST = bronze_gorilla('nycstatue')
FEM1 = gorilla('fem1', silver=False, s=0.95); FEM2 = gorilla('fem2', silver=False, s=0.92)
BABYG = gorilla('babyg', silver=False, s=0.45)
PLUSH = plush_gorilla('plush')
PHONE = empty('phone')
box('phonecase', (0.09, 0.018, 0.18), (0, 0, 0), '#14161c', PHONE)
plane_img('phonescr', 0.08, 0.16, (0, -0.011, 0), (math.pi / 2, 0, math.pi), 'h_phone.png').parent = PHONE
# flowers at the zoo statue's feet (left by strangers, all summer)
import random as _r
_fr = _r.Random(9)
for k in range(16):
    a = k * 2.4; rr = 0.95 + _fr.uniform(-0.1, 0.25)
    sphere('flower', (0.07, 0.07, 0.07), (14 + math.cos(a) * rr, -6 + math.sin(a) * rr * 0.8, 0.15), ['#c8102e', '#e8c832', '#e8e2d4', '#d97ab8'][k % 4], seg=7, ring=5)
    cyl('fstem', 0.012, 0.16, (14 + math.cos(a) * rr, -6 + math.sin(a) * rr * 0.8, 0.06), '#2f5a2a', verts=6)
DAD = dad('dad'); DAD.who = 'DAD'
MILO = kid('milo', '#2a6a8a', h=0.85, skin='#e8b48a'); MILO.who = 'MILO'
SIB1 = kid('sib1', '#e8c832', h=0.88, skin='#d29a6c'); SIB2 = kid('sib2', '#2a6a5a', h=0.68, skin='#f0c4a0')
KEEPER3 = keeper('keeper3', female=True, skin='#b57a52', hair='#1a1410')
CROWD3 = [visitor('cw%d' % k, 500 + k * 13) for k in range(4)]
NYCV = [visitor('nv%d' % k, 700 + k * 17) for k in range(3)]
DYN = [PLUSH, PHONE, STATUE['root'], NYCST['root'], FEM1['root'], FEM2['root'], BABYG['root'], BULL]
post_build(DYN); finish_build()
CHARS = [DAD, MILO, SIB1, SIB2, KEEPER3] + CROWD3 + NYCV
SETCHARS = {'S01': [DAD, MILO, SIB1, SIB2], 'S02': [DAD, MILO, SIB1, SIB2], 'S03': [DAD, MILO, SIB1, SIB2],
            'S04': [DAD, MILO, SIB1, SIB2], 'S05': [KEEPER3] + CROWD3 + NYCV, 'S06': [DAD, MILO, SIB1, SIB2]}
CROWDSPOTS = [(-8, -3.4), (-3.5, -3.15), (3.5, -3.3), (8.5, -3.5)]
NYCSPOTS = [(LIV - 2.5, 1.5), (LIV + 7.5, -4.5), (LIV - 5.5, -4.0)]

def animate(t):
    sh = shot_of(t) or 'S01'
    if sh in ('S01', 'S04'): set_sun(1.1, 0.3, 0.5, '#ffd9a0'); bright = 0.13
    elif sh == 'S02': set_sun(0.5, 0.3, 0.4, '#c8d4e8'); bright = 0.07
    elif sh == 'S03': set_sun(1.6, 0.35, 0.55, '#ffe8c8'); bright = 0.2
    else: set_sun(3.4, 0.35, 0.62); bright = 0.34
    if _bg: _bg.inputs[1].default_value = bright
    gorilla_pose(STATUE, t, 14, -6, -0.5, z=1.1, stand=1.0)
    gorilla_pose(NYCST, t, LIV + 3.5, -1.5, 2.6, z=0.5, stand=1.0)
    # zoo background (S05a/S06): a mother gorilla and her baby in the yard, keepers' world goes on
    gorilla_pose(FEM1, t, -6 + 0.5 * math.sin(t * 0.08), 20, 0.7, z=YARD_Z, stand=0.15)
    gorilla_pose(FEM2, t, 13, 28 + 0.3 * math.sin(t * 0.12 + 2), -0.6, z=YARD_Z, stand=0.0)
    gorilla_pose(BABYG, t, -5.2 + 0.5 * math.sin(t * 0.08), 20.8, 0.9, z=YARD_Z, stand=0.3, stride=0.4)
    if sh in ('S01', 'S04'):   # couch days: the news, then the statements
        DAD.pose(t, KIT - 1.7, 1.2, 0.0, mode='idle', z=0.12, sit=True, look=0.2 * math.sin(t * 0.3))
        SIB1.pose(t, KIT + 0.7, 1.2, 0.0, mode='idle', z=0.12, sit=True, phone=0.5 if sh == 'S04' else 0.0)
        SIB2.pose(t, KIT + 1.9, 1.25, 0.0, mode='idle', z=0.12, sit=True)
        if sh == 'S01': MILO.pose(t, KIT - 0.4, -1.4, 0.0, mode='idle', z=0, look=0.3 * math.sin(t * 0.5))
        else: MILO.pose(t, KIT - 0.4, -1.7, 0.0, mode='idle', z=-0.22, sit=True)
        PHONE.location = (0, 0, -999)
    elif sh == 'S02':          # night: the petition on her phone, Dad at the counter
        DAD.pose(t, KIT + 3.9, 1.9, math.pi, mode='idle', z=0, reach=0.3)
        MILO.pose(t, KIT - 2.6, 0.4, 0.8, mode='idle', z=0)
        SIB1.pose(t, KIT + 0.7, 1.2, 0.0, mode='idle', z=0.12, sit=True)
        SIB2.pose(t, KIT + 1.9, 1.25, 0.0, mode='idle', z=0.12, sit=True)
        PHONE.location = (KIT + 0.05, -0.15, 1.12); PHONE.rotation_euler = (0.5, 0, 3.3)
    elif sh == 'S03':          # morning: Jane Goodall on the TV; Dad at the window with the paper
        DAD.pose(t, KIT - 1.0, 3.1, math.pi, mode='idle', z=0, phone=0.4)
        MILO.pose(t, KIT - 2.3, 3.0, math.pi * 0.9, mode='idle', z=0, look=0.4)
        SIB1.pose(t, KIT + 0.7, 1.2, 0.0, mode='idle', z=0.12, sit=True, phone=0.6)
        SIB2.pose(t, KIT - 0.4, -1.4, 0.0, mode='idle', z=0)
        PHONE.location = (0, 0, -999)
    elif sh == 'S05':
        for k, P in enumerate(CROWD3):
            x, y = CROWDSPOTS[k]
            P.pose(t, x, y, math.pi, mode='idle', z=0, phone=0.6 if k == 2 else 0.0, look=0.3 * math.sin(t * 0.4 + k))
        KEEPER3.pose(t, 5.5, -3.4, math.pi * 0.9, mode='idle', z=0)
        for k, P in enumerate(NYCV):
            x, y = NYCSPOTS[k]
            P.pose(t, x, y, yaw_to(LIV + 3.5 - x, -1.5 - y), mode='idle', z=0, phone=0.8 if k != 1 else 0.0)
        PLUSH.location = (0, 0, -999); PHONE.location = (0, 0, -999)
    else:                      # S06: the statue — Milo leaves Baby Harambe at his feet
        MILO.pose(t, 13.1, -7.3, 2.5, mode='idle', z=0, crouch=0.3, reach=0.5)
        DAD.pose(t, 9.5, -10.5, 0.9, mode='idle', z=0)
        SIB1.pose(t, 8.6, -9.6, 1.0, mode='idle', z=0, phone=0.5)
        SIB2.pose(t, 10.4, -11.2, 0.8, mode='idle', z=0)
        PLUSH.location = (13.6, -6.3, 1.13); PLUSH.rotation_euler = (0, 0, 2.5)
        PHONE.location = (0, 0, -999)

def set_cam(t):
    bpy.context.view_layer.update()
    sh = shot_of(t) or 'S01'; fists = [('hide', None), ('hide', None)]; lens = 17.5
    if sh == 'S01':   # the couch, the TV: BREAKING NEWS
        loc = Vector((KIT + 0.5, -0.4, 1.32)) + handheld(t, 0.35); lk = Vector((KIT - 0.5, -3.45, 1.3))
        fists = [('p', (0.26, -0.3, -0.46)), ('hide', None)]
    elif sh == 'S02':   # night: her phone, the petition counter; Dad's voice from the kitchen
        loc = Vector((KIT + 0.4, 0.6, 1.52)) + handheld(t, 0.5)
        lk = Vector((KIT + 0.05, -0.3, 1.05)).lerp(head_of(DAD), ss(21, 22, t) * (1 - ss(24.5, 25.5, t)))
        fists = [('p', (0.2, -0.26, -0.42)), ('hide', None)]
    elif sh == 'S03':   # morning light; the window, then back to the TV's verdict
        loc = Vector((KIT + 1.6, -1.2, 1.5)) + handheld(t, 0.45)
        lk = head_of(DAD).lerp(Vector((KIT - 0.5, -3.45, 1.3)), ss(33, 34.5, t))
    elif sh == 'S04':   # the zoo goes dark online; the prosecutor; the statement
        loc = Vector((KIT + 0.5, -0.4, 1.32)) + handheld(t, 0.35); lk = Vector((KIT - 0.5, -3.45, 1.3))
        fists = [('p', (0.26, -0.3, -0.46)), ('hide', None)]
    elif sh == 'S05':
        if t < 70:   # S05a: the new barrier — rope netting, taller, and a baby gorilla in the yard
            loc = Vector((0, -4.7, 1.62)) + handheld(t, 0.6); lk = BABYG['head'].matrix_world.translation + Vector((0, 0, 0.4))
            fists = [('c', (-0.3, -0.3, -0.44)), ('hide', None)]
        else:        # S05b: New York — a bronze gorilla opposite the bull, bananas at its feet
            loc = Vector((LIV + 3.5, -7.6, 1.62)) + handheld(t, 0.6)
            lk = (NYCST['head'].matrix_world.translation).lerp(Vector((LIV - 4, 4, 1.2)), ss(74.5, 75.5, t) * (1 - ss(77, 78, t)))
    else:             # S06: the statue, the flowers, the plush — "You were supposed to just be a day at the zoo, big guy."
        loc = Vector((11.3, -8.6, 1.6)) + handheld(t, 0.55); lk = Vector((13.8, -6.4, 1.35))
        fists = [('c', (-0.3, -0.3, -0.44)), ('hide', None)]
    CAM.data.lens = lens
    return finish_cam(t, loc, lk, fists)

run_main()
