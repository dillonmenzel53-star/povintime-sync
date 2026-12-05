"""THE FIRST CHRISTMAS - PART 1 'The Days Before' - KIT v3 REBUILD (2026-12-03).

Port of the locked Part 1 build (pipeline-build/nativity-part1/snat1.py) onto
Kit v3.0: v3 pombase + chcore (world-patched) + the mandatory world layer
(povworld). Story, beats, dialogue, camera work, leads' blocking, staff/lamb
POV props and all sched timings are carried over VERBATIM from the locked
build; the SETS are rebuilt from world-layer pieces per
world/NATIVITY-FIX-PROMPT.md (P1-A..P1-E) - that is what fixes the four
defects: LIFE lanes/idlers/herds move in the background, house()/street_row()
give every facade a door, windows, frames and texture, landmark set pieces
(checkpoint, inn, market, well, sheepfold) make each place readable on
sight, and horizon() rings + haze bands mean the world never ends at a
ground edge. Locked audio/lines/words are NOT touched (pnat1lines.json,
pnat1words.json, pnat1audio.wav are byte-identical copies).

Deviations from the generic fix prompt, forced by this episode's locked
blocking (flagged, not improvised):
- The street runs along Y here (the locked camera/leads travel in Y), so
  street rows are house() calls with yaw=+/-pi/2 packed by a local row_y()
  helper instead of the X-axis street_row().
- The census queue/checkpoint furniture sits mid-road, so the road traffic
  lane bends through the barrier gap and the northbound lane ends south of
  the checkpoint (see the lane comments) - routes verified by
  validate_routes().
"""
import bpy, math, os, random
from mathutils import Vector
R = random.Random(11)
HERE = os.path.dirname(os.path.abspath(__file__))
LINES_FILE = 'pnat1lines.json'
SLEEVE_C = '#6e5136'; CUFF_C = '#5b422c'; SKIN_C = '#d29a6c'
SHOTS = [('S1', 0, 17), ('S2', 17, 39), ('S3', 39, 51), ('S4', 51, 62)]
END_T = 62.0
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
def roman(name, skin, who=None):
    P = Person(name, skin=skin, top='#a33327', legs='#6e2a20', shoes='#2e2015', hair='#1a1410', hairstyle='bald', tunic=True, belt='#3a2c1c')
    if who: P.who = who
    sphere(name + 'helm', (0.185, 0.20, 0.15), (0, 0, 0.13), '#9aa0a6', P.head, seg=16, ring=8, metal=0.55, rough=0.35)
    box(name + 'crest', (0.03, 0.24, 0.09), (0, 0, 0.26), '#a33327', P.head)
    box(name + 'cuir', (0.43, 0.27, 0.30), (0, 0, 0.40), '#8f959c', P.torso, bevel=0.02, metal=0.5, rough=0.4)
    box(name + 'shield', (0.34, 0.06, 0.85), (0, 0, -0.1), '#8a3324', P.fore[0], rot=(0.2, 0, 0), bevel=0.02)
    g = empty(name + 'spear', (0, -0.02, -0.3), P.hand)
    cyl('spearsh', 0.016, 2.1, (0, 0, 0.3), '#6e5136', g, static=False, verts=8)
    cyl('speartip', 0.03, 0.22, (0, 0, 1.42), '#b9bfc6', g, static=False, verts=8, metal=0.6, rough=0.3)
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
    """Pack world-layer houses along a north-south street (this episode's
    street runs along Y; street_row() packs along X). Houses face the street:
    face_dir=+1 -> west side facing +x. skip = ((centre_y, half_span), ...)."""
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

# ================================================================== SET A: the road to Bethlehem + census post (P1-A/B, day)
RX = 0.0
DOME_ROAD = dome(RX, 'ch_sky_day.png')
box('gnd', (170, 170, 0.2), (RX, 0, -0.1), '#a8906a', img='nat_grass.png', tile=6.0)
ground_strip(RX - 2.3, -78, RX + 2.3, 78, img='nat_road.png', col='#c0a47c', tile=3.0)
horizon(RX, 0, mood='day', flat_r=80, seed=3, towns=[(-15, -300)])
milestone(RX - 3.4, -6.0)
field_wall([(RX - 6.5, -46), (RX - 6.5, -2), (RX - 13, 6)])
field_wall([(RX + 7.5, -52), (RX + 7.5, -6), (RX + 14, 2)])
for ox, oy, osc in ((-9, 20, 1.1), (8, 8, 0.9), (-8, -18, 1.2), (10, -30, 1.0), (-11, -44, 1.1), (9, 34, 1.0), (-9, 52, 0.9), (12, -52, 1.05)):
    olive(RX + ox, oy, osc)
for bx, by in ((-6, 30), (6.5, -8), (-5.5, -38), (7, 22)):
    sphere('rock', (0.5, 0.4, 0.35), (RX + bx, by, 0.1), '#9a8a70', seg=10, ring=6)
CP = checkpoint(RX, -4.0, yaw=0.0, seed=5)   # kit position (a 1.2-west shift was tried and reverted: it put the desk on the roadA route probes and the furniture on the guard pair)
for _f in CP['flags']: LIFE.flag(_f, amp=0.22)
LIFE.smoke(CP['fire'][0], CP['fire'][1], CP['fire'][2], rise=3.0, period=5.0)
box('chktent', (3.4, 3.0, 2.2), (RX + 6.5, -7, 1.1), '#7d7264', img='nat_weave.png', tile=0.3)
box('chktenttop', (3.8, 3.4, 0.18), (RX + 6.5, -7, 2.35), '#6b6055')
CART = empty('cart', (RX - 5.5, 6, 0))
box('cartbed', (1.5, 2.6, 0.18), (0, 0, 0.95), '#7a5c38', CART, static=False, bevel=0.03)
for sx in (-1, 1):
    cyl('cartwheel', 0.62, 0.08, (sx * 0.82, 0.2, 0.62), '#5d4630', CART, rot=(0, math.pi / 2, 0), static=False, verts=18)
    cyl('cartshaft', 0.035, 2.2, (sx * 0.4, -2.2, 0.85), '#6e5136', CART, rot=(1.25, 0, 0), static=False, verts=8)
for i, (gx, gy) in enumerate(((-0.4, -0.6), (0.5, 0.5), (0.1, 1.1))):
    sphere('cartload', (0.42, 0.42, 0.36), (gx, gy, 1.25), '#a08c5e', CART, seg=10, ring=8)
CARTDONK = make_donkey('cartdonk'); CARTDONK.location = (RX - 5.5, 2.2, 0); CARTDONK.rotation_euler = (0, 0, math.pi)
CD_HEAD = _child(CARTDONK, 'dkhead')
# the census queue: files down the east side, through beside the desk, back out
LIFE.lane('queue', [(RX + 1.5, 30), (RX + 1.5, -0.8), (RX + 2.6, 0.8), (RX + 2.6, 30)], n=6, mode='loop',
          speed=0.95, dwell=[(24.0, 2.0, 'idle'), (27.5, 3.0, 'talk')], shot='S1', seed=23)
# road traffic: the leads walk x -1.5/+1.9 and the camera x +0.7, so the
# southbound lane runs at x -0.45 and bends through the barrier gap; the
# northbound lane stays south of the post (the scribe's desk blocks the
# east side at y -3, the gap is shared with the southbound file)
LIFE.lane('roadA', [(RX - 0.45, 78), (RX - 0.45, 2.0), (RX - 0.55, -2.0), (RX - 0.55, -78)], n=5,
          speed=1.0, lateral=0.15, carry_p=0.5, shot='S1', seed=21)
LIFE.lane('roadB', [(RX + 1.25, -60), (RX + 1.25, -8), (RX + 2.15, -8), (RX + 2.15, -60)], n=3, speed=1.0, lateral=0.15, shot='S1', seed=22, mode='loop')   # loop, not pingpong: pingpong walkers converged to 0.31 at the turnarounds (measured)
SCRIBE = legionary('scribe', 7)
LIFE.idler(SCRIBE, CP['table'][0], CP['table'][1], math.pi, beh='sit', seat=False, shot='S1')
LOOKOUT = legionary('lookout', 8)
LIFE.idler(LOOKOUT, RX + 4.2, -5.5, -2.2, beh='lookout', shot='S1')
GRD1 = legionary('guard1', 9); GRD2 = legionary('guard2', 10)
_g1 = LIFE.idler(GRD1, RX - 3.4, -0.6, 1.2, beh='chat', shot='S1')
_g2 = LIFE.idler(GRD2, RX - 4.1, 0.3, 1.2 + math.pi, beh='chat', partner=_g1, shot='S1')
_g1.partner = _g2
SOLD1 = roman('sold1', SKINS[1], who='ROMAN')
SOLD2 = legionary('sold2', 3)
LIFE.walker(SOLD2, [(RX - 2.4, -5.2), (RX - 3.6, -10.5)], shot='S1', speed=0.9, mode='pingpong')
MICAH_R = shepherd('micahr', '#c99872', '#6b543a', who='MICAH', h=0.99, beard='#8a8378')
TOBI_R = villager('tobir', '#eec39e', '#7d6a4a', who='TOBI', h=0.66, kid=True)
LIFE.birds(RX, -80, z=45)
point('roadsun', (RX - 8, -20, 14), '#fff2d8', 4000, 4)
area('roadfill', (RX + 4, 10, 10), '#ffe9c4', 1500, 8, rot=(0.6, 0, 0))

# ================================================================== SET B: Bethlehem street + the inn (P1-C, day)
TX = 12000.0
DOME_TOWN = dome(TX, 'ch_sky_day.png')
box('gndt', (170, 170, 0.2), (TX, 0, -0.1), '#b3a184', img='nat_mud.png', tile=6.0)
ground_strip(TX - 4.2, -45, TX + 4.2, 45, img='nat_cobble.png', col='#c2ab84', tile=1.4)
ground_strip(TX + 4.2, 10, TX + 13, 22, img='nat_cobble.png', col='#c2ab84', tile=1.4)
horizon(TX, 0, mood='day', flat_r=80, seed=4)
row_y(TX - 7.8, -44, 44, +1, 4, skip=[(-0.6, 10.0)])
row_y(TX + 7.8, -44, 44, -1, 9, skip=[(16.0, 6.5)])
INN = inn(TX - 6.6, -0.6, yaw=math.pi / 2, seed=6)   # centre 3.3 west of first placement: at TX-3.3 the inn's front wall plane landed at x=TX-1.9, IN the street (measured vs micaht/stw lanes)
MK = market(TX + 8.6, 16, yaw=math.pi / 2, n=2, seed=3)
for i, (vx, vy, vf) in enumerate(MK):
    LIFE.idler(LIFE.npc('vend%d' % i, 300 + i), vx, vy, vf, beh='vendor', shot='S2')
WEL = well(TX + 11, 21.5)
LIFE.idler(LIFE.npc('wellw', 310), WEL[0], WEL[1], math.pi, beh='work', shot='S2')
LIFE.lane('stw', [(TX - 2.55, 40), (TX - 2.55, -40)], n=4, speed=0.92, lateral=0.25, shot='S2', seed=31)   # speed trimmed from 1.05: LIFE's pingpong turnaround flips lateral in one frame (a 15 m/s probe jump); at 0.92 no walker reaches a route end inside the shot window (measured arrival 21.9s -> 24.9s vs 22s shot)
LIFE.lane('ste', [(TX + 2.8, -40), (TX + 2.8, 40)], n=4, speed=0.92, lateral=0.3, shot='S2', seed=32)   # speed trimmed from 1.05: same pingpong turnaround jump as 'stw' (measured 18 m/s)
LIFE.pair('prct', TX - 9.5, 3.4, 0.8, seed=41, shot='S2')   # deep in the courtyard: the first spot stood in the inn's swung-open gate leaf (measured 0.000)
LIFE.pair('prpl', TX + 6.0, 19.5, -2.0, seed=43, shot='S2')
LIFE.pair('prgate', TX - 9.8, -4.6, 2.6, seed=47, shot='S2')   # deep in the courtyard: the first spots stood in the gate leaves' swing (measured 0.001)
box('blanket', (1.9, 1.2, 0.07), (TX - 8.0, 2.0, 0.08), '#a89a80', img='nat_weave.png', tile=0.3)
box('blanket', (1.9, 1.2, 0.07), (TX - 9.0, -3.5, 0.08), '#a89a80', img='nat_weave.png', tile=0.3)
LIFE.idler(LIFE.npc('sit1', 51), TX - 8.0, 2.0, 1.2, beh='sit', seat=False, shot='S2')
LIFE.idler(LIFE.npc('sit2', 52), TX - 9.0, -3.5, 2.4, beh='sit', seat=False, shot='S2')
LIFE.smoke(TX - 7.8, 20, 5.6); LIFE.smoke(TX + 7.8, -18, 5.8)
palm(TX + 5.6, 11.5, 1.1)
INNK = villager('innk', '#d9a878', '#7d4a2e', who='INNKEEPER', h=1.0, beard='#2e2015')
MICAH_T = shepherd('micaht', '#c99872', '#6b543a', who='MICAH', h=0.99, beard='#8a8378')
TOBI_T = villager('tobit', '#eec39e', '#7d6a4a', who='TOBI', h=0.66, kid=True)
JOSEPH_T = villager('josepht', '#d9a878', '#5d5148', who=None, h=1.0, beard='#241a10')
staff_in_hand(JOSEPH_T)
MARY_T = Person('maryt', skin='#eec39e', top='#4a5a78', legs='#4a5a78', shoes='#3a2a1a', hair='#2a1a10', hairstyle='bun',
                h=0.96, female=True, stola=True, palla='#7a8898')
DONK_T = make_donkey('donkt')
DT_HEAD = _child(DONK_T, 'dkhead')
point('townsun', (TX - 6, -14, 15), '#fff2d8', 4200, 4)
area('townfill', (TX + 5, 6, 10), '#ffe9c4', 1500, 8, rot=(0.6, 0, 0))

# ================================================================== SET C: the fields (P1-D dusk -> P1-E night watch)
FX = 24000.0
DOME_DUSK = dome(FX, 'ch_sky_dusk2.png')
DOME_NIGHT = dome(FX, 'ch_sky_night2.png')
box('gndf', (170, 170, 0.2), (FX, 0, -0.1), '#9a8a68', img='nat_grass.png', tile=6.0)
ground_strip(FX + 0.4, -48, FX + 2.6, 16, img='nat_road.png', col='#bfa87e', tile=3.0)
horizon(FX, 0, mood='dusk', flat_r=80, seed=6, towns=[(-10, -300)])
sheepfold(FX, -14, 7.5)
field_wall([(FX - 34, 26), (FX - 8, 31), (FX + 22, 28)])
for ox, oy, osc in ((-14, 4, 1.2), (13, -6, 1.0), (-16, -24, 1.1), (15, -30, 0.95), (-10, -38, 1.15)):
    olive(FX + ox, oy, osc)
cypress(FX - 16, 20, 1.1)
for bx, by in ((-5, 16), (8, 20), (-12, -2), (11, 8)):
    sphere('frock', (0.7, 0.55, 0.45), (FX + bx, by, 0.12), '#9a8a70', seg=10, ring=6)
LIFE.herd('fold', FX, -14, shot=None, n=9, radius=3.2, wander=0.25, seed=3)
LIFE.herd('flock', FX - 1, -15, shot=None, n=10, radius=6.0, wander=0.45, seed=4)
LAMB_F = make_sheep('lambf', 0.42, '#f2ecdc'); LAMB_F.location = (FX + 1.5, -10.5, 0); LAMB_F.rotation_euler = (0, 0, 2.4)
STAR = sphere('star', (1.5, 1.5, 1.5), (FX - 6, -150, 62), '#ffffff', dyn=True, seg=12, ring=8, emit=2.6)
STARHALO = sphere('starhalo', (4.2, 4.2, 4.2), (FX - 6, -150, 62), '#fff6d8', dyn=True, seg=12, ring=8, emit=0.5)
GLOW = sphere('glow', (16, 10, 7), (FX - 4, -120, 26), '#ffe9b8', dyn=True, seg=14, ring=10, emit=0.0)
for i in range(6):
    a0 = i * (2 * math.pi / 6)
    sphere('firestone', (0.16, 0.14, 0.12), (FX + 2.5 + math.cos(a0) * 0.55, 6 + math.sin(a0) * 0.55, 0.08), '#7d7264', seg=8, ring=6)
EMBER = box('ember', (0.44, 0.44, 0.10), (FX + 2.5, 6, 0.09), '#ff8a3c', dyn=True, flat=True, emit=1.3)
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
cyl('jar', 0.22, 0.55, (FX + 1.2, 4.6, 0.27), '#9a6a48', verts=12)
MICAH_F = shepherd('micahf', '#c99872', '#6b543a', who='MICAH', h=0.99, beard='#8a8378')
TOBI_F = villager('tobif', '#eec39e', '#7d6a4a', who='TOBI', h=0.66, kid=True)
FIREL = point('firel', (FX + 2.5, 6, 1.2), '#ff9a4c', 60, 0.5)
MOONL = point('moonl', (FX - 20, -30, 26), '#b9c8e8', 2600, 6)
area('fieldfill', (FX + 3, -6, 12), '#ffe9c4', 900, 9, rot=(0.6, 0, 0))
LIFE.flicker(FIREL, base=60)
LIFE.smoke(FX + 2.5, 6, 0.7, col='#6a6a78', rise=2.6, size=0.25)
LIFE.walker(LIFE.npc('shp9', 909), [(FX - 13, 6), (FX + 1, -3), (FX + 6, -7)], shot='S3', speed=0.8, mode='pingpong', end_dwell=3.0)
LIFE.idler(LIFE.npc('shp10', 910), FX + 4.5, 1.5, -0.6, beh='lookout', shot='S3')
LIFE.idler(LIFE.npc('shp11', 911), FX + 4.6, 7.5, -0.95, beh='sit', seat=False, shot='S4')
LIFE.idler(LIFE.npc('shp12', 912), FX + 0.4, 9.2, 2.9, beh='lookout', shot='S4')
LIFE.birds(FX, -60, z=35)

CHARS = [MICAH_R, TOBI_R, SOLD1, MICAH_T, TOBI_T, INNK, JOSEPH_T, MARY_T, MICAH_F, TOBI_F]
SETCHARS = {'S1': [MICAH_R, TOBI_R, SOLD1], 'S2': [MICAH_T, TOBI_T, INNK, JOSEPH_T, MARY_T],
            'S3': [MICAH_F, TOBI_F], 'S4': [MICAH_F, TOBI_F]}
for _sh in SETCHARS: SETCHARS[_sh] = list(SETCHARS[_sh]) + LIFE.people(_sh)
FISTCHK = ()
DYN = [STAR, STARHALO, GLOW, EMBER] + FLAMES
post_build(DYN, outline_extra=list(STAFF.children_recursive) + list(LAMBPOV.children_recursive))

# ================================================================== animation (leads/camera verbatim from the locked build)
def animate(t):
    sh = shot_of(t) or 'S1'
    LIFE.update(t, sh)
    for _fi, _fl in enumerate(FLAMES):
        _fb = FLAME_BASE[_fi]; _fp = 1.0 + 0.15 * math.sin(t * 11.0 + _fi * 2.1) + 0.06 * math.sin(t * 23.7 + _fi * 4.3)
        _fl.scale = (_fb[0] * _fp, _fb[1] * _fp, _fb[2] * (1.0 + 0.26 * math.sin(t * 13.3 + _fi * 1.7)))
    for c in CHARS: hide([c.root] + list(c.root.children_recursive), c not in SETCHARS.get(sh, []))
    hide([CART] + list(CART.children_recursive), sh != 'S1')
    hide([CARTDONK] + list(CARTDONK.children_recursive), sh != 'S1')
    hide([DONK_T] + list(DONK_T.children_recursive), sh != 'S2')
    hide([DOME_DUSK], sh != 'S3'); hide([DOME_NIGHT], sh != 'S4')
    hide([DOME_ROAD], sh != 'S1'); hide([DOME_TOWN], sh != 'S2')
    hide([LAMB_F] + list(LAMB_F.children_recursive), sh not in ('S3', 'S4'))
    SUN.data.energy = 2.6 if sh in ('S1', 'S2') else (1.1 if sh == 'S3' else 0.0)
    SUN.data.color = (1.0, 0.85, 0.7) if sh == 'S3' else (1.0, 1.0, 1.0)
    if _bg: _bg.inputs[1].default_value = 0.9 if sh in ('S1', 'S2') else (0.4 if sh == 'S3' else 0.06)
    if sh in ('S1', 'S2'): FIREL.data.energy = 0   # elsewhere LIFE.flicker drives it
    glowm = GLOW.data.materials[0] if GLOW.data.materials else None
    if sh == 'S1':
        mover(MICAH_R, t, [(0, RX - 1.32, 17), (9.5, RX - 1.32, 3.0), (11.8, RX + 2.75, -1.2), (13.4, RX + 2.75, -5.6), (15.0, RX + 2.75, -12.8), (17, RX + 0.2, -11.5)], math.pi, point=sched(t, [(9.8, 0.0), (10.3, 0.9), (12.6, 0.9), (13.1, 0.0)]))   # crosses at the checkpoint's own barrier gap (kit: barrier_gap at local (1.4,0)), east of the scribe table, and leaves south around the end of the queue rope fence (x=2.2, y -5.5..-12, measured): the direct line is sealed at adult torso height by the barrier pole (measured 0.007) and the west detour is sealed by the tent sheet, aquila and shield rack (all measured)
        mover(TOBI_R, t, [(0, RX + 0.28, 19.5), (17, RX + 0.28, -6.5)], math.pi)   # path west of the old build's x=1.9: the boy passed 0.10 from the checkpoint desk's top edge (measured); at 0.28 he slips under the barrier pole between its trestle legs (leg brush measured 0.140 at x=0.45)
        SOLD1.pose(t, RX + 3.4, -3.2, -2.2, mode='idle', speed=0.24)   # east of the old build: he otherwise stands 0.07 from his own checkpoint desk (measured); at 3.4 he guards the barrier gap Micah now uses
        if CD_HEAD: CD_HEAD.rotation_euler = (0.9 + 0.07 * math.sin(t * 0.6), 0, 0)
        CART.rotation_euler = (0, 0, 0)
    if sh == 'S2':
        if DT_HEAD: DT_HEAD.rotation_euler = (0.9 + 0.09 * math.sin(t * 4.4), 0, 0)
        _kx, _ky, _kf = INN['keeper']
        _kx, _ky = TX - 4.45, -0.6   # the keeper steps OUT of his gate onto the street edge to refuse them (old build's staging); the kit keeper point sits 0.15 from the front wall's inner face
        INNK.pose(t, _kx, _ky, 2.2, mode='idle', speed=0.27, point=sched(t, [(24.4, 0.0), (24.8, 0.95), (26.4, 0.95), (26.8, 0.0)]),
                  shrug=sched(t, [(31.8, 0.0), (32.3, 0.85), (35.2, 0.85), (35.7, 0.0)]))
        mover(MICAH_T, t, [(17, TX - 1.6, 11), (26, TX - 1.7, 3.5), (39, TX - 1.7, 3.5)], -2.6)
        mover(TOBI_T, t, [(17, TX + 1.8, 13), (26, TX + 1.05, 5.5), (39, TX + 1.05, 5.5)], -2.8)   # stop 0.55 west of the old build: he steps aside as the donkey passes (measured pair distance to MARY_T was 0.118)
        dx, dy = spath([(17, TX + 1.7, 16), (30, TX + 1.7, -2), (39, TX + 1.7, -16)], t)
        DONK_T.location = (dx, dy, 0); DONK_T.rotation_euler = (0, 0, math.pi)
        mover(JOSEPH_T, t, [(17, TX + 1.75, 18.2), (30, TX + 1.75, 0.2), (39, TX + 1.75, -13.8)], math.pi)
        mx, my = spath([(17, TX + 1.7, 16), (30, TX + 1.7, -2), (39, TX + 1.7, -16)], t)
        MARY_T.pose(t, mx, my, math.pi, sit=True, z=0.74, mode='idle', speed=0.18)
    if sh in ('S3', 'S4'):
        mover(MICAH_F, t, [(39, FX - 2.2, 2), (47, FX - 2.6, -4), (62, FX - 2.6, -4)], -0.6,
              point=sched(t, [(44.4, 0.0), (44.9, 0.9), (47.6, 0.9), (48.1, 0.0)]))
        mover(TOBI_F, t, [(39, FX + 2.0, 4), (47, FX + 1.8, -1), (62, FX + 1.8, -1)], -0.4,
              point=sched(t, [(53.4, 0.0), (53.9, 0.95), (56.4, 0.95), (56.9, 0.0)]))
        LAMB_F.rotation_euler = (0, 0, 2.4 + 0.06 * math.sin(t * 0.8))
        gs = sched(t, [(59.5, 0.0), (62.0, 1.0)])
        GLOW.scale = (0.4 + 1.3 * gs, 0.4 + 1.0 * gs, 0.4 + 0.8 * gs)
        if glowm and glowm.use_nodes:
            for n in glowm.node_tree.nodes:
                if n.type == 'EMISSION': n.inputs['Strength'].default_value = 1.6 * gs

def set_cam(t):
    sh = shot_of(t) or 'S1'
    lamb = False; smode = 'walk'
    if sh == 'S1':
        u = t / 17.0
        loc = Vector((RX + 0.7, 16 - u * 25, 1.62 + abs(math.sin(t * 4.6)) * 0.035))
        ahead = Vector((RX + 0.2, -14, 1.4))
        lk = ahead.lerp(head_of(MICAH_R), sched(t, [(1.2, 0.0), (1.8, 1.0), (5.6, 1.0), (6.2, 0.0), (9.4, 0.0), (10.0, 1.0), (12.8, 1.0), (13.4, 0.0)], 0.25))
        lk = lk.lerp(Vector((RX + 3.4, -3.2, 1.5)), sched(t, [(13.0, 0.0), (13.6, 0.75), (15.2, 0.75), (15.8, 0.0)], 0.25))
        fists = [('c', (-0.13, -0.52, -0.52)), ('c', (0.15, -0.42, -0.34))]
        wob = 0.8
    elif sh == 'S2':
        u = (t - 17) / 22.0
        loc = Vector((TX + 0.2 - u * 1.2, 11.5 - u * 13.5, 1.62 + abs(math.sin(t * 4.4)) * 0.03 * (1 - u)))
        street = Vector((TX + 0.4, -16, 1.3))
        lk = street.lerp(head_of(TOBI_T), sched(t, [(18.0, 0.0), (18.6, 0.8), (20.2, 0.8), (20.8, 0.0)], 0.25))
        lk = lk.lerp(head_of(INNK), sched(t, [(23.6, 0.0), (24.2, 1.0), (35.6, 1.0), (36.2, 0.0)], 0.3))
        lk = lk.lerp(Vector((TX + 1.7, -4, 1.45)), sched(t, [(26.6, 0.0), (27.4, 0.55), (30.6, 0.55), (31.4, 0.0)], 0.3))
        fists = [('c', (-0.13, -0.52, -0.52)), ('c', (0.15, -0.42, -0.34))]
        wob = 0.8
    elif sh == 'S3':
        u = (t - 39) / 12.0
        loc = Vector((FX + 0.4, 9 - u * 13, 1.60 + abs(math.sin(t * 4.5)) * 0.033))
        town = Vector((FX - 2, -60, 4))
        lk = town.lerp(head_of(MICAH_F), sched(t, [(43.8, 0.0), (44.4, 1.0), (48.0, 1.0), (48.6, 0.0)], 0.3))
        lk = lk.lerp(Vector((FX + 1.5, -10.5, 0.35)), sched(t, [(48.8, 0.0), (49.4, 1.0), (50.6, 1.0), (51.0, 0.0)], 0.25))
        fists = [('c', (-0.13, -0.52, -0.52)), ('c', (0.15, -0.42, -0.34))]
        lamb = t >= 49.6; smode = 'carry' if lamb else 'walk'
        wob = 0.85
    else:  # S4: the night watch by the fire
        loc = Vector((FX + 1.1, 3.4, 1.18 + 0.01 * math.sin(t * 1.6)))
        fire = Vector((FX + 2.5, 6, 0.3)); star = Vector((FX - 6, -150, 62)); town = Vector((FX - 2, -80, 5))
        lk = fire.lerp(head_of(TOBI_F), sched(t, [(52.6, 0.0), (53.2, 1.0), (56.6, 1.0), (57.2, 0.0)], 0.3))
        lk = lk.lerp(star, sched(t, [(53.8, 0.0), (54.6, 0.85), (56.2, 0.85), (57.0, 0.0), (58.6, 0.0), (59.4, 1.0)], 0.35))
        lk = lk.lerp(town, sched(t, [(59.8, 0.0), (60.6, 0.8)], 0.3))
        fists = [('c', (-0.30, -0.42, -0.62)), ('c', (0.30, -0.42, -0.62))]
        lamb = True; smode = 'none'
        wob = 0.5
    out = finish_cam(t, loc, lk, fists, wob)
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
