"""THE FIRST CHRISTMAS - PART 2 'The Night' - KIT v3 REBUILD (2026-12-03).

Port of the locked Part 2 build (pipeline-build/nativity-part2/snat2.py) onto
Kit v3.0 (v3 pombase + world-patched chcore + povworld), per
world/NATIVITY-FIX-PROMPT.md P2-A..P2-D. Story, beats, dialogue, camera work,
leads' blocking, the announcement (GLORY + HOST), staff/lamb props and all
sched timings are carried over VERBATIM; the sets are rebuilt from
world-layer pieces (horizon, sheepfold, LIFE herds, house rows, inn).
Locked audio/lines/words are NOT touched (byte-identical copies).

Deviations from the generic fix prompt, forced by the locked build
(flagged, not improvised):
- P2-A says the herd keeps grazing through the announcement: LIFE herds do
  exactly that, so the old flock's startle/gate-exit moves are dropped (the
  prompt forbids new walkers here; the pen gate still swings on cue, now at
  the sheepfold's south gap instead of the old build's NW gap).
- P2-C's wrong stable is a world-layer house with open_door + a field_wall
  pen; the two donkeys stay the episode's scripted make_donkey animals with
  their head-bob animation (povworld's herd sheep shape would break the
  episode's animal look, and the prompt lists the donkeys as scripted
  dressing there).
- The right house's door furniture (panel, glow, spill, step, light) is
  placed relative to the house() builder's returned door point, so it sits
  exactly on the real opening wherever the builder puts it.
- The street runs along Y (locked camera), so rows are house() calls with
  yaw=+/-pi/2 packed by a local row_y() helper, as in Part 1.
"""
import bpy, math, os, random
from mathutils import Vector, Euler
R = random.Random(23)
HERE = os.path.dirname(os.path.abspath(__file__))
LINES_FILE = 'pnat2lines.json'
SLEEVE_C = '#6e5136'; CUFF_C = '#5b422c'; SKIN_C = '#d29a6c'
SHOTS = [('S1', 0, 31), ('S2', 31, 47), ('S3', 47, 66)]
END_T = 66.0
exec(open(os.path.join(HERE, 'chcore.py')).read())
exec(open(os.path.join(HERE, 'povworld.py')).read())

# ================================================================== episode character + animal kits (carried from the locked build)
TCOLS = ['#7a6248', '#5f7052', '#8a6a4a', '#6b4a3a', '#746a58', '#93624a']
def villager(name, skin, top, who=None, h=1.0, female=False, kid=False, beard=None, stola=False):
    P = Person(name, skin=skin, top=top, legs='#5a4632', shoes='#3a2a1a', hair='#2e2015',
               hairstyle='bun' if female else 'short', h=h, female=female, kid=kid,
               tunic=not stola, stola=stola, belt='#4a3520', beard=beard, palla='#a8b0b8' if female else None)
    if who: P.who = who
    return P
def staff_in_hand(P):
    g = empty(P.name + 'staff', (0, -0.02, -0.3), P.hand)
    cyl('spole', 0.02, 1.55, (0, 0, 0.28), '#7a5c38', g, static=False, verts=8)
    cyl('scrook', 0.018, 0.3, (0, -0.13, 1.14), '#7a5c38', g, rot=(1.0, 0, 0), static=False, verts=8)
    return g
def shepherd(name, skin, top, who=None, h=1.0, beard=None):
    P = villager(name, skin, top, who=who, h=h, beard=beard)
    box(name + 'cloak', (0.46, 0.30, 0.30), (0, 0.02, 0.42), '#5d4a33', P.torso, bevel=0.03)
    staff_in_hand(P)
    return P
def make_sheep(name, s=1.0, wool='#e3dcc9'):
    g = empty(name)
    sphere('shbody', (0.34 * s, 0.46 * s, 0.34 * s), (0, 0, 0.55 * s), wool, g, seg=14, ring=10)
    box('shhead', (0.15 * s, 0.20 * s, 0.16 * s), (0, -0.50 * s, 0.52 * s), '#b7a68c', g, static=False, bevel=0.03)
    for sx in (-1, 1):
        box('shear', (0.10 * s, 0.035 * s, 0.02 * s), (sx * 0.11 * s, -0.44 * s, 0.62 * s), '#b7a68c', g, static=False, bevel=0.008)
        for sy in (-0.24, 0.24): cyl('shleg', 0.032 * s, 0.42 * s, (sx * 0.18 * s, sy * s, 0.21 * s), '#a08e72', g, static=False, verts=8)
    sphere('shtail', (0.09 * s, 0.09 * s, 0.12 * s), (0, 0.47 * s, 0.62 * s), wool, g, seg=10, ring=6)
    return g
def make_donkey(name, col='#8a8378'):
    g = empty(name)
    box('dkbody', (0.52, 1.15, 0.55), (0, 0, 1.02), col, g, static=False, bevel=0.10)
    box('dkneck', (0.24, 0.5, 0.42), (0, -0.66, 1.28), col, g, static=False, rot=(0.5, 0, 0), bevel=0.06)
    box('dkhead', (0.20, 0.52, 0.22), (0, -0.92, 1.52), col, g, static=False, rot=(0.9, 0, 0), bevel=0.05)
    box('dkmuzzle', (0.15, 0.2, 0.15), (0, -1.12, 1.38), '#6e675c', g, static=False, bevel=0.04)
    for sx in (-1, 1):
        box('dkear', (0.05, 0.03, 0.34), (sx * 0.09, -0.80, 1.82), col, g, static=False, rot=(0.15, sx * 0.2, 0), bevel=0.01)
        for sy in (-0.38, 0.38): cyl('dkleg', 0.045, 0.78, (sx * 0.17, sy, 0.39), '#7a7368', g, static=False, verts=8)
    cyl('dktail', 0.02, 0.6, (0, 0.62, 1.0), '#5d574e', g, rot=(0.5, 0, 0), static=False, verts=8)
    return g
def _child(g, pre):
    for o in g.children:
        if o.name.startswith(pre): return o
    return None

# ================================================================== POV staff + carried lamb (carried from the locked build)
STAFF = empty('staff')
cyl('staffpole', 0.021, 1.7, (0, 0, 0), '#7a5c38', STAFF, static=False, verts=10)
cyl('staffcrook', 0.019, 0.34, (0, -0.13, 0.95), '#7a5c38', STAFF, rot=(1.1, 0, 0), static=False, verts=10)
sphere('staffknob', (0.035, 0.035, 0.035), (0, 0, 0.86), '#8a6a42', STAFF, seg=10, ring=6)
def staff_pose(mode):
    if mode == 'none':
        STAFF.location = cam_local((0, 0, 5)); return
    if mode == 'plant': off, tilt = (0.30, -0.52, -0.72), 0.12
    elif mode == 'carry': off, tilt = (0.17, -0.52, -0.72), 0.10
    else: off, tilt = (0.28, -0.54, -0.62), 0.35
    STAFF.location = cam_local(off)
    e = Euler((math.radians(-90) + tilt, 0, 0.06))
    STAFF.rotation_euler = (CAM.rotation_euler.to_matrix() @ e.to_matrix()).to_euler()
def make_lamb_group(name):
    g = empty(name)
    sphere('lambbody', (0.16, 0.21, 0.15), (0, 0, 0), '#ece5d5', g, seg=14, ring=10)
    box('lambhead', (0.09, 0.13, 0.10), (0, -0.24, 0.02), '#cbb9a0', g, static=False, bevel=0.03)
    for sx in (-1, 1):
        box('lambear', (0.07, 0.03, 0.02), (sx * 0.08, -0.20, 0.07), '#cbb9a0', g, static=False, bevel=0.008)
        for sy in (-0.09, 0.09): cyl('lambleg', 0.018, 0.16, (sx * 0.09, sy, -0.16), '#cbb9a0', g, static=False, verts=8)
    return g
LAMBPOV = make_lamb_group('lambpov')
def lamb_pose(on, t):
    if not on:
        LAMBPOV.location = (0, 0, -50); return
    LAMBPOV.location = cam_local((0.02, -0.60, -0.60 + 0.012 * math.sin(t * 2.2)))
    e = Euler((math.radians(-90) + 0.15, 0, 0.05 * math.sin(t * 1.3)))
    LAMBPOV.rotation_euler = (CAM.rotation_euler.to_matrix() @ e.to_matrix()).to_euler()

def row_y(x_side, y_from, y_to, face_dir, seed0, night=False, glow=0.35, skip=()):
    y = y_from; i = 0
    while y < y_to:
        wdt = 6.5 + ((seed0 + i * 7) % 3)
        cy = y + wdt / 2
        if any(abs(cy - sc) < wdt / 2 + sg for sc, sg in skip):
            y += wdt + 0.4; i += 1; continue
        house(x_side, cy, wdt, 6.5, 4.6 + ((seed0 + i * 3) % 3) * 0.5,
              yaw=math.pi / 2 if face_dir > 0 else -math.pi / 2,
              seed=seed0 + i * 13, night=night, glow=glow)
        y += wdt + 0.4; i += 1

# ================================================================== SET A: the fields at night (P2-A: the announcement)
FX = 0.0
DOME_FIELD = dome(FX, 'ch_sky_night2.png')
box('gndf', (170, 170, 0.2), (FX, 0, -0.1), '#9a8a68', img='nat_grass.png', tile=6.0)
ground_strip(FX + 0.4, -48, FX + 2.6, 16, img='nat_road.png', col='#bfa87e', tile=3.0)
horizon(FX, 0, mood='night', flat_r=80, seed=6, towns=[(-10, -300)])
sheepfold(FX, -14, 6.9)   # r 6.9 (kit default 7.5 in P1/P3): MICAH_F's locked exit endpoint sits 7.38 from the fold centre — at r 7.5 he ends INSIDE the ring and crosses its wall (measured 0.042)
GATE = box('pengate', (2.6, 0.08, 0.9), (FX + 1.3, -21.5, 0.5), '#6e5136', dyn=True, img='nat_wood.png', tile=0.2)
LIFE.herd('fold', FX, -14, shot=None, n=8, radius=3.2, wander=0.25, seed=3)
LIFE.herd('flock', FX - 1, -15, shot=None, n=8, radius=6.0, wander=0.45, seed=4)
for ox, oy, osc in ((-14, 4, 1.2), (13, -6, 1.0), (-16, -24, 1.1), (15, -30, 0.95)):
    olive(FX + ox, oy, osc, night=True)
STAR = sphere('star', (1.6, 1.6, 1.6), (FX - 6, -150, 62), '#ffffff', dyn=True, seg=12, ring=8, emit=2.8)
STARHALO = sphere('starhalo', (4.6, 4.6, 4.6), (FX - 6, -150, 62), '#fff6d8', dyn=True, seg=12, ring=8, emit=0.55)
GLORY = sphere('glory', (26, 15, 9), (FX - 2, -105, 34), '#ffedbe', dyn=True, seg=16, ring=10, emit=0.0)
HOST = []
for i, (hx, hy, hz, hs) in enumerate(((-38, -95, 26, 1.0), (-20, -108, 31, 1.15), (0, -112, 34, 1.3), (20, -108, 31, 1.15), (38, -95, 26, 1.0), (-58, -82, 21, 0.85), (58, -82, 21, 0.85))):
    g = empty('host%d' % i, (FX + hx, hy, hz))
    cyl('hostbody', 0.34 * hs, 2.6 * hs, (0, 0, -0.6 * hs), '#fff8e2', g, static=False, verts=10, emit=2.0)
    sphere('hosthead', (0.30 * hs, 0.30 * hs, 0.34 * hs), (0, 0, 1.05 * hs), '#fff8e2', g, seg=10, ring=8, emit=2.0)
    HOST.append(g)
for i in range(6):
    a0 = i * (2 * math.pi / 6)
    sphere('firestone', (0.16, 0.14, 0.12), (FX + 2.5 + math.cos(a0) * 0.55, 6 + math.sin(a0) * 0.55, 0.08), '#7d7264', seg=8, ring=6)
EMBER = box('ember', (0.44, 0.44, 0.10), (FX + 2.5, 6, 0.09), '#ff8a3c', dyn=True, flat=True, emit=1.1)
for a0 in (0.3, 2.4, 4.4):
    cyl('log', 0.045, 0.55, (FX + 2.5, 6, 0.14), '#4a3421', rot=(1.35, 0, a0), verts=8)
FLAMES = []
FLAME_BASE = []
for (rx, ry, rz, lx, ly, lz, col, em) in ((0.20, 0.20, 0.42, 2.50, 6.00, 0.40, '#ff7a1e', 1.6),
                                          (0.13, 0.13, 0.30, 2.47, 6.03, 0.36, '#ffb52e', 2.0),
                                          (0.07, 0.07, 0.18, 2.50, 6.00, 0.28, '#fff3b0', 2.6),
                                          (0.09, 0.09, 0.22, 2.31, 5.87, 0.30, '#ff8a2a', 1.7),
                                          (0.08, 0.08, 0.19, 2.67, 6.15, 0.27, '#ff8a2a', 1.7)):
    _fl = sphere('flame', (rx, ry, rz), (FX + lx, ly, lz), col, dyn=True, seg=7, ring=5, emit=em)
    FLAMES.append(_fl); FLAME_BASE.append((rx, ry, rz))
for i, (rx, ry) in enumerate(((4.6, 7.5), (0.6, 8.2))):
    box('bedroll', (0.8, 2.0, 0.14), (FX + rx, ry, 0.07), '#8a7358', img='nat_weave.png', tile=0.3, rot=(0, 0, 0.4 * i))
MICAH_F = shepherd('micahf', '#c99872', '#6b543a', who='MICAH', h=0.99, beard='#8a8378')
TOBI_F = villager('tobif', '#eec39e', '#7d6a4a', who='TOBI', h=0.66, kid=True)
FIREL = point('firel', (FX + 2.5, 6, 1.2), '#ff9a4c', 26, 0.5)
MOONL = point('moonl', (FX - 20, -30, 26), '#b9c8e8', 2400, 6)
GLORYL = point('gloryl', (FX - 2, -60, 30), '#ffedbe', 0, 8)
LIFE.flicker(FIREL, base=26)
LIFE.smoke(FX + 2.5, 6, 0.7, col='#6a6a78', rise=2.6, size=0.25)
LIFE.idler(LIFE.npc('shp20', 920), FX - 7.5, 3.0, 2.6, beh='lookout', shot='S1')

# ================================================================== SET B: the night road (P2-B: the run)
RX = 12000.0
DOME_ROAD = dome(RX, 'ch_sky_night2.png')
box('gndr', (170, 170, 0.2), (RX, 0, -0.1), '#9a8a68', img='nat_grass.png', tile=6.0)
ground_strip(RX - 2.3, -78, RX + 2.3, 78, img='nat_road.png', col='#bfa87e', tile=3.0)
horizon(RX, 0, mood='night', flat_r=80, seed=7, towns=[(0, -300)])
field_wall([(RX - 5.5, -60), (RX - 5.5, 30)], night=True)
field_wall([(RX + 6, -40), (RX + 6, 45)], night=True)
for i, ty in enumerate(range(-70, 71, 10)):
    olive(RX - 3.1 - (i % 3), ty + 2, 1.0, night=True)
    olive(RX + 3.3 + (i % 2), ty - 3, 1.1, night=True)
for bx, by in ((-2.6, 24), (2.7, 6), (-2.7, -12), (2.6, -30), (-2.6, -48)):
    sphere('rock', (0.45, 0.38, 0.32), (RX + bx, by, 0.08), '#9a8a70', seg=10, ring=6)
MICAH_R = shepherd('micahr', '#c99872', '#6b543a', who='MICAH', h=0.99, beard='#8a8378')
TOBI_R = villager('tobir', '#eec39e', '#7d6a4a', who='TOBI', h=0.66, kid=True)
MOONL2 = point('moonl2', (RX - 16, -24, 24), '#b9c8e8', 2200, 6)
TOWNGLOW = point('townglow', (RX, -95, 10), '#ffca7a', 1500, 6)

# ================================================================== SET C: Bethlehem at night (P2-C wrong stable, P2-D threshold)
TX = 24000.0
DOME_TOWN = dome(TX, 'ch_sky_night2.png')
box('gndt', (170, 170, 0.2), (TX, 0, -0.1), '#b3a184', img='nat_mud.png', tile=6.0)
ground_strip(TX - 4.2, -45, TX + 4.2, 45, img='nat_cobble.png', col='#c2ab84', tile=1.4)
horizon(TX, 0, mood='night', flat_r=80, seed=4)
row_y(TX - 7.8, -44, 44, +1, 4, night=True, glow=0.5, skip=[(-0.6, 10.0)])
row_y(TX + 7.8, -44, 44, -1, 9, night=True, glow=0.5, skip=[(-26.0, 5.5), (-19.0, 6.5)])
INN = inn(TX - 6.6, -0.6, yaw=math.pi / 2, night=True, seed=6)   # centre 3.3 west: at TX-3.3 the front wall plane lands at x=TX-1.9, in the street (measured vs micaht)
cyl('lamppost', 0.05, 2.6, (TX - 3.2, 6, 1.3), '#4c3822', verts=8)
sphere('lamp', (0.14, 0.14, 0.16), (TX - 3.2, 6, 2.7), '#ffca7a', seg=10, ring=8, emit=2.2)
cyl('lamppost', 0.05, 2.6, (TX + 4.15, -14, 1.3), '#4c3822', verts=8)
sphere('lamp', (0.14, 0.14, 0.16), (TX + 4.15, -14, 2.7), '#ffca7a', seg=10, ring=8, emit=2.2)
LAMPL1 = point('lampl1', (TX - 3.2, 6, 2.7), '#ffb85e', 260, 0.4)
LAMPL2 = point('lampl2', (TX + 4.15, -14, 2.7), '#ffb85e', 260, 0.4)
# the wrong stable: a plain town house with a pen in front (NOT the cave)
WS = house(TX + 10.5, -18.5, 7, 6, 3.6, yaw=-math.pi / 2, open_door=True, night=True, style='mud', seed=11)
_wd = WS['door']
field_wall([(TX + 4.2, -14.5), (TX + 4.2, -22.5), (TX + 7.3, -22.8)], night=True)
DONK1 = make_donkey('donk1', '#7d766a'); DONK1.location = (_wd[0] - 1.6, _wd[1] + 0.7, 0); DONK1.rotation_euler = (0, 0, 0.5)
DONK2 = make_donkey('donk2', '#968d7e'); DONK2.location = (_wd[0] - 1.3, _wd[1] - 2.1, 0); DONK2.rotation_euler = (0, 0, -2.6)
D1_HEAD = _child(DONK1, 'dkhead'); D2_HEAD = _child(DONK2, 'dkhead')
for hx, hy in ((-2.6, -1.3), (-0.9, 2.6)):
    sphere('haybale', (0.55, 0.55, 0.45), (_wd[0] + hx, _wd[1] + hy, 0.35), '#c9a95e', seg=10, ring=8, img='nat_reed.png', tile=0.3)
box('sttrough', (1.5, 0.45, 0.32), (_wd[0] - 1.8, _wd[1] + 3.4, 0.16), '#7a5c38', img='nat_wood.png', tile=0.2)
LIFE.idler(LIFE.npc('holder', 61), _wd[0] - 0.8, _wd[1], -1.7, beh='chat', shot='S3')
# the right house at the end of the street: door ajar, lamplight under it
RH = house(TX + 0.5, -26, 9, 7, 5.4, yaw=math.pi, open_door=True, night=True, style='stone', seed=8)
_rd = RH['door']
box('doorframe', (1.5, 0.3, 2.5), (_rd[0] - 0.3, _rd[1] + 0.08, 1.25), '#5d4630')
DOORPANEL = box('doorpanel', (1.15, 0.08, 2.3), (_rd[0] - 0.82, _rd[1] + 0.14, 1.15), '#4c3822', dyn=True, img='nat_wood.png', tile=0.2)
DOORGLOW = box('doorglow', (1.05, 0.06, 2.2), (_rd[0] - 0.25, _rd[1] + 0.06, 1.12), '#ffca7a', dyn=True, flat=True, emit=1.9)
box('spill', (1.7, 2.6, 0.03), (_rd[0] - 0.25, _rd[1] + 1.5, 0.045), '#ffca7a', flat=True, emit=0.55)
box('doorstep', (2.0, 1.2, 0.16), (_rd[0] - 0.25, _rd[1] + 0.6, 0.08), '#b3a184', img='nat_rock.png', tile=0.16)
DOORL = point('doorl', (_rd[0] - 0.25, _rd[1] + 1.1, 1.4), '#ffbe6e', 420, 0.5)
MICAH_T = shepherd('micaht', '#c99872', '#6b543a', who='MICAH', h=0.99, beard='#8a8378')
TOBI_T = villager('tobit', '#eec39e', '#7d6a4a', who='TOBI', h=0.66, kid=True)
NWALK = villager('nwalk', SKINS[5], TCOLS[4], h=0.97, beard='#3a2a1c')
NCROSS = villager('ncross', SKINS[0], TCOLS[2], h=0.95, female=True, stola=True)
_lampg = empty('ncrosslamp', (0, -0.05, -0.32), NCROSS.hand)
sphere('nclamp', (0.09, 0.09, 0.11), (0, 0, -0.12), '#ffca7a', _lampg, seg=8, ring=6, emit=2.2)
MOONL3 = point('moonl3', (TX - 14, -10, 22), '#b9c8e8', 1800, 6)
LIFE.lane('late', [(TX + 3.2, -20), (TX + 3.2, 32)], n=2, speed=0.8, lateral=0.3, shot='S3', seed=63)
LIFE.pair('prw', TX - 3.55, -11.5, 1.9, seed=65, shot='S3')   # moved north: the first spot stood inside the right house's footprint (measured 0.093/0.125)

CHARS = [MICAH_F, TOBI_F, MICAH_R, TOBI_R, MICAH_T, TOBI_T, NWALK, NCROSS]
SETCHARS = {'S1': [MICAH_F, TOBI_F], 'S2': [MICAH_R, TOBI_R], 'S3': [MICAH_T, TOBI_T, NWALK, NCROSS]}
for _sh in SETCHARS: SETCHARS[_sh] = list(SETCHARS[_sh]) + LIFE.people(_sh)
FISTCHK = ()
DYN = [STAR, STARHALO, GLORY, GATE, DOORPANEL, DOORGLOW, EMBER] + FLAMES
for g in HOST: DYN += list(g.children_recursive)
post_build(DYN, outline_extra=list(STAFF.children_recursive) + list(LAMBPOV.children_recursive))

# ================================================================== animation (leads/camera verbatim from the locked build)
def animate(t):
    sh = shot_of(t) or 'S1'
    LIFE.update(t, sh)
    for _fi, _fl in enumerate(FLAMES):
        _fb = FLAME_BASE[_fi]; _fp = 1.0 + 0.15 * math.sin(t * 11.0 + _fi * 2.1) + 0.06 * math.sin(t * 23.7 + _fi * 4.3)
        _fl.scale = (_fb[0] * _fp, _fb[1] * _fp, _fb[2] * (1.0 + 0.26 * math.sin(t * 13.3 + _fi * 1.7)))
    for c in CHARS: hide([c.root] + list(c.root.children_recursive), c not in SETCHARS.get(sh, []))
    hide([DOME_FIELD], sh != 'S1'); hide([DOME_ROAD], sh != 'S2'); hide([DOME_TOWN], sh != 'S3')
    for g in HOST: hide([g] + list(g.children_recursive), not (sh == 'S1' and 7.0 <= t <= 26.5))
    hide([DONK1] + list(DONK1.children_recursive), sh != 'S3')
    hide([DONK2] + list(DONK2.children_recursive), sh != 'S3')
    SUN.data.energy = 0.0
    if _bg: _bg.inputs[1].default_value = 0.05
    gs = sched(t, [(6.5, 0.0), (9.5, 1.0), (24.0, 1.0), (27.0, 0.0)]) if sh == 'S1' else 0.0
    GLORY.scale = (0.3 + 0.9 * gs, 0.3 + 0.8 * gs, 0.3 + 0.7 * gs)
    gm = GLORY.data.materials[0] if GLORY.data.materials else None
    if gm and gm.use_nodes:
        for n in gm.node_tree.nodes:
            if n.type == 'EMISSION': n.inputs['Strength'].default_value = 1.5 * gs
    GLORYL.data.energy = 5200 * gs
    if sh == 'S1':
        kneel = sched(t, [(6.8, 0.0), (7.6, 0.6), (11.0, 0.6), (11.8, 0.9), (24.5, 0.9), (26.0, 0.0)])
        mover(MICAH_F, t, [(0, FX - 2.4, 1.5), (26, FX - 2.4, 1.5), (31, FX + 3.5, -7.5)], -0.5, crouch=kneel, bend=0.32 * kneel,
              point=sched(t, [(4.2, 0.0), (4.7, 0.9), (6.2, 0.9), (6.7, 0.0)]))
        mover(TOBI_F, t, [(0, FX + 2.2, 3.5), (26, FX + 2.2, 3.5), (31, FX + 5.2, -5.5)], -0.5, crouch=0.8 * kneel, bend=0.3 * kneel,
              point=sched(t, [(20.6, 0.0), (21.1, 0.95), (23.8, 0.95), (24.3, 0.0)]))
        GATE.rotation_euler = (0, 0, sched(t, [(28.6, 0.0), (30.2, -1.15)]))
    if sh == 'S2':
        mover(MICAH_R, t, [(31, RX - 1.7, 15), (47, RX - 1.7, -15)], math.pi, mode='run')
        mover(TOBI_R, t, [(31, RX + 1.9, 17), (47, RX + 1.9, -13)], math.pi, mode='run')
    if sh == 'S3':
        mover(MICAH_T, t, [(47, TX - 1.7, 11), (57, TX - 1.7, -3), (61, TX - 1.6, -12), (66, TX - 1.6, -18.6)], -2.9)
        mover(TOBI_T, t, [(47, TX + 1.7, 13), (57, TX + 1.7, -1), (61, TX + 1.5, -12), (66, TX + 1.5, -19.3)], -2.9,
              point=sched(t, [(61.8, 0.0), (62.3, 0.95), (64.2, 0.95), (64.7, 0.0)]))
        DOORPANEL.rotation_euler = (0, 0, sched(t, [(58.0, 0.25), (64.0, 0.42)]))
        mover(NWALK, t, [(47, TX + 2.2, 4), (66, TX + 2.2, -16)], math.pi)
        mover(NCROSS, t, [(47, TX - 2.6, -16), (57, TX - 2.6, -16), (65, TX + 2.6, -16), (66, TX + 2.6, -16)], math.pi / 2, carry=0.8)
        if D1_HEAD: D1_HEAD.rotation_euler = (0.9 + 0.08 * math.sin(t * 0.55), 0, 0)
        if D2_HEAD: D2_HEAD.rotation_euler = (0.9 + 0.08 * math.sin(t * 0.45 + 2.0), 0, 0)

def set_cam(t):
    sh = shot_of(t) or 'S1'
    lamb = True; smode = 'carry'
    if sh == 'S1':
        u = ss(26.5, 31.0, t)
        loc = Vector((FX + 1.0 - u * 1.5, 3.2 - u * 9.5, 1.18 + 0.34 * ss(25.5, 27.5, t) + abs(math.sin(t * 4.5)) * 0.03 * u))
        flock = Vector((FX - 1, -13, 0.6)); sky = Vector((FX - 2, -105, 30)); pen = Vector((FX + 5.5, -12, 0.8))
        lk = flock.lerp(sky, sched(t, [(6.2, 0.0), (7.2, 1.0), (24.5, 1.0), (25.8, 0.0)], 0.4))
        lk = lk.lerp(head_of(TOBI_F), sched(t, [(20.4, 0.0), (21.0, 0.75), (24.0, 0.75), (24.6, 0.0)], 0.3))
        lk = lk.lerp(pen, sched(t, [(27.5, 0.0), (28.5, 1.0)], 0.3))
        fists = [('c', (-0.13, -0.52, -0.52)), ('c', (0.15, -0.42, -0.34))]
        smode = 'plant' if t < 26 else 'carry'
        wob = 0.55 + 0.4 * u
    elif sh == 'S2':
        u = (t - 31) / 16.0
        loc = Vector((RX + 0.6, 14 - u * 29, 1.58 + abs(math.sin(t * 7.6)) * 0.05))
        ahead = Vector((RX, -30, 1.6))
        lk = ahead.lerp(head_of(MICAH_R), sched(t, [(36.2, 0.0), (36.8, 1.0), (38.8, 1.0), (39.4, 0.0)], 0.25))
        lk = lk.lerp(head_of(TOBI_R), sched(t, [(39.2, 0.0), (39.8, 1.0), (41.8, 1.0), (42.4, 0.0)], 0.25))
        pu = math.sin(t * 7.6)
        fists = [('c', (-0.16, -0.46, -0.44 - 0.10 * pu)), ('c', (0.16, -0.46, -0.44 + 0.10 * pu))]
        wob = 1.15
    else:
        u = (t - 47) / 19.0
        loc = Vector((TX + 0.3 - u * 0.1, 10.5 - u * 30.9, 1.60 + abs(math.sin(t * 4.4)) * 0.028 * (1 - u * 0.6)))
        street = Vector((TX + 0.3, -20, 1.3)); stable = Vector((TX + 7.4, -18.3, 1.2)); door = Vector((_rd[0] - 0.25, _rd[1], 1.15))
        lk = street.lerp(stable, sched(t, [(53.6, 0.0), (54.4, 1.0), (57.8, 1.0), (58.6, 0.0)], 0.35))
        lk = lk.lerp(door, sched(t, [(58.4, 0.0), (59.4, 1.0)], 0.4))
        lk = lk.lerp(head_of(TOBI_T), sched(t, [(61.6, 0.0), (62.2, 0.7), (64.4, 0.7), (65.0, 0.0)], 0.3))
        fists = [('c', (-0.13, -0.52, -0.52)), ('c', (0.15, -0.42, -0.34))]
        wob = 0.8
    out = finish_cam(t, loc, lk, fists, wob)
    if sh == 'S3' and 55.2 < t < 57.6:   # the headshake: not this one (locked build)
        e = CAM.rotation_euler
        CAM.rotation_euler = Euler((e.x, e.y, e.z + 0.045 * math.sin((t - 55.2) * 9.0)))
    staff_pose(smode)
    lamb_pose(lamb, t)
    return out

# FLOOR EXCLUSION (documented deviation, scene-level only): the v3 hip probe
# (torso-0.45) false-flags kneeling/seated leads against the floor slab they
# are legitimately on (measured: a kneeling hip probe sits 0.149 above the
# plane; a seated hip 0.10 above the stable floor). Floor slabs are the
# reference plane, not obstacles, so wide flat slabs (span >20 m, thickness
# <0.3 m, top at/below z 0.06) are dropped from the collision BVH. Every
# wall, prop and building stays in. No engine file is touched.
bpy.context.view_layer.update()
for _o in list(STATIC):
    _cs = [_o.matrix_world @ Vector(c) for c in _o.bound_box]
    _sx = max(v.x for v in _cs) - min(v.x for v in _cs)
    _sy = max(v.y for v in _cs) - min(v.y for v in _cs)
    _sz = max(v.z for v in _cs) - min(v.z for v in _cs)
    _top = max(v.z for v in _cs)
    if _sz < 0.3 and _top <= 0.06 and max(_sx, _sy) > 20:
        STATIC.remove(_o)

if os.environ.get('CHECK'):
    validate_routes()
    for _nm, _a, _b in SHOTS:
        if LIFE.people(_nm): LIFE.motion_report(_nm, _a + 1.0, _a + 4.0)
run_main()
