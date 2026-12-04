"""THE FIRST CHRISTMAS - PART 3 'The Manger' (FINALE) - KIT v3 REBUILD (2026-12-03).

Port of the locked Part 3 build (pipeline-build/nativity-part3/snat3.py) onto
Kit v3.0 (v3 pombase + world-patched chcore + povworld), per
world/NATIVITY-FIX-PROMPT.md P3-A..P3-D. Story, beats, dialogue, camera work,
leads' blocking, staff/lamb props and all sched timings are carried over
VERBATIM; locked audio/lines/words are NOT touched (byte-identical copies).

What changed and why:
- P3-A (stable interior): the locked build's stable is the inn's stone
  stable room, and the holy-family blocking, the manger, the kneeling
  camera and every look target are locked to that room's exact geometry -
  so the interior is carried over VERBATIM (it was never one of the four
  defects: it is detailed, textured and enclosed). The lamp keeps its
  scripted flicker; the donkey and sheep keep their scripted head-bob
  animation (they move; nothing in the room is frozen). cave_stable() was
  NOT substituted: its manger/door land metres away from the locked
  positions and would break the finale's core shot. Flagged per rule 9.
- P3-B (dawn telling) and P3-C (sunrise fields): rebuilt on the world layer
  (house rows, inn, well, market with working vendors, LIFE lane/pair,
  sheepfold + herds, horizon dawn) - these were the blank/frozen/edge-of-
  world sets Dillon flagged.
- The street runs along Y (locked camera), so rows are house() calls with
  yaw=+/-pi/2 packed by a local row_y() helper, as in Parts 1-2.
"""
import bpy, math, os, random
from mathutils import Vector, Euler
R = random.Random(37)
HERE = os.path.dirname(os.path.abspath(__file__))
LINES_FILE = 'pnat3lines.json'
SLEEVE_C = '#6e5136'; CUFF_C = '#5b422c'; SKIN_C = '#d29a6c'
SHOTS = [('S1', 0, 48), ('S2', 48, 66), ('S3', 66, 82)]
END_T = 82.0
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
    cyl('spole', 0.02, 1.55, (0, -0.1, -0.45), '#7a5c38', g, rot=(0.5, 0, 0), static=False, verts=8)
    cyl('scrook', 0.018, 0.3, (0, -0.02, 0.42), '#7a5c38', g, rot=(1.0, 0, 0), static=False, verts=8)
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
        STAFF.location = cam_local((0, 0, -5)); return
    if mode == 'plant': off, tilt = (0.30, -0.52, -0.72), 0.12
    elif mode == 'carry': off, tilt = (0.26, -0.55, -0.55), 0.62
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

# ================================================================== SET A: the stable (interior) - VERBATIM from the locked build
SX = 0.0
box('stfloor', (13, 15, 0.1), (SX, -2, -0.05), '#a08a64', img='nt_floor.png', tile=0.1)
box('stback', (13, 0.4, 3.6), (SX, -9.5, 1.8), '#bfb098', img='nt_stone.png', tile=0.14)
box('stleft', (0.4, 15, 3.6), (SX - 5.5, -2, 1.8), '#bfb098', img='nt_stone.png', tile=0.14)
box('stright', (0.4, 15, 3.6), (SX + 5.5, -2, 1.8), '#bfb098', img='nt_stone.png', tile=0.14)
box('stfrontL', (5.6, 0.4, 3.6), (SX - 2.8, 4.5, 1.8), '#bfb098', img='nt_stone.png', tile=0.14)
box('stfrontR', (3.6, 0.4, 3.6), (SX + 3.7, 4.5, 1.8), '#bfb098', img='nt_stone.png', tile=0.14)
box('stlintel', (1.5, 0.4, 1.3), (SX + 0.85, 4.5, 2.95), '#bfb098', img='nt_stone.png', tile=0.14)
for bx in (-4, -1.5, 1, 3.5):
    box('stbeam', (0.28, 13.5, 0.3), (SX + bx, -2, 3.35), '#5d4630', img='nt_wood.png', tile=0.2)
box('stroof', (13.5, 15.5, 0.18), (SX, -2, 3.62), '#6e5a40')
for hx, hy, hs in ((-3.5, -7.5, 1.2), (4.2, -1.5, 0.9), (-4.4, 0.5, 0.8), (3.4, -8.2, 1.0)):
    sphere('straw', (0.8 * hs, 0.8 * hs, 0.35 * hs), (SX + hx, hy, 0.15), '#c9a95e', seg=10, ring=8, img='nt_hay.png', tile=0.3)
box('stledge', (1.1, 0.5, 0.75), (SX + 0.9, -6.9, 0.37), '#b3a184', img='nt_stone.png', tile=0.16)
sphere('lampdish', (0.16, 0.16, 0.06), (SX + 0.9, -6.85, 0.80), '#9a6a48', seg=10, ring=6)
FLAME = sphere('flame', (0.05, 0.05, 0.09), (SX + 0.9, -6.85, 0.92), '#ffca7a', dyn=True, seg=8, ring=6, emit=2.6)
MANG = empty('manger', (SX + 1.9, -4.4, 0))
for lx, ly in ((-0.55, -0.3), (0.55, -0.3), (-0.55, 0.3), (0.55, 0.3)):
    cyl('mgleg', 0.045, 0.62, (lx, ly, 0.31), '#6e5136', MANG, static=False, verts=8)
box('mgbottom', (1.35, 0.85, 0.1), (0, 0, 0.62), '#7a5c38', MANG, static=False, bevel=0.02)
box('mgside', (1.35, 0.08, 0.42), (0, -0.42, 0.85), '#7a5c38', MANG, static=False, rot=(0.25, 0, 0), bevel=0.02)
box('mgside', (1.35, 0.08, 0.42), (0, 0.42, 0.85), '#7a5c38', MANG, static=False, rot=(-0.25, 0, 0), bevel=0.02)
box('mgend', (0.08, 0.85, 0.42), (-0.66, 0, 0.85), '#7a5c38', MANG, static=False, bevel=0.02)
box('mgend', (0.08, 0.85, 0.42), (0.66, 0, 0.85), '#7a5c38', MANG, static=False, bevel=0.02)
sphere('mghay', (0.55, 0.32, 0.16), (0, 0, 0.92), '#c9a95e', MANG, seg=10, ring=8, img='nt_hay.png', tile=0.3)
BABY = empty('baby', (0.02, 0, 1.06), MANG)
sphere('bbwrap', (0.15, 0.30, 0.13), (0, 0.02, 0), '#efe8da', BABY, seg=12, ring=8, img='nt_cloth.png', tile=0.35)
sphere('bbhead', (0.095, 0.095, 0.10), (0, -0.30, 0.05), '#f2c9a6', BABY, seg=12, ring=8)
cyl('bbband', 0.145, 0.05, (0, -0.10, 0.0), '#c9b995', BABY, rot=(math.pi / 2, 0, 0), static=False, verts=14)
cyl('bbband', 0.14, 0.05, (0, 0.10, 0.0), '#b8a888', BABY, rot=(math.pi / 2, 0, 0), static=False, verts=14)
LAMBFLOOR = make_lamb_group('lambfloor'); LAMBFLOOR.location = (SX + 0.95, -3.1, 0.17); LAMBFLOOR.rotation_euler = (0, 0, -0.5)
box('mblanket', (1.7, 1.3, 0.08), (SX + 0.3, -5.9, 0.06), '#8a7a96', img='nt_cloth.png', tile=0.3)
MARY_S = Person('marys', skin='#eec39e', top='#4a5a78', legs='#4a5a78', shoes='#3a2a1a', hair='#2a1a10', hairstyle='bun',
                h=0.96, female=True, stola=True, palla='#7a8898')
JOSEPH_S = villager('josephs', '#d9a878', '#5d5148', who='JOSEPH', h=1.0, beard='#241a10')
staff_in_hand(JOSEPH_S)
MARY_S.sitting = True   # she is seated for 100% of her screen time: chcore's probe convention is chest-only for seated people ('seated: probe the chest, not the seat')
DONK_S = make_donkey('donks', '#7d766a'); DONK_S.location = (SX - 3.6, -6.2, 0); DONK_S.rotation_euler = (0, 0, 2.2)
SHEEP_S = make_sheep('sheeps', 0.95); SHEEP_S.location = (SX - 4.0, -0.5, 0); SHEEP_S.rotation_euler = (0, 0, -1.2)
SHEEP_S_HEAD = _child(SHEEP_S, 'shhead'); DONK_S_HEAD = _child(DONK_S, 'dkhead')
LAMPL = point('lampl', (SX + 0.9, -6.3, 1.5), '#ffb85e', 300, 0.4)
DOORL2 = point('doorl2', (SX + 0.85, 5.5, 1.8), '#b9c8e8', 150, 0.5)
AMBL = area('ambl', (SX, -2, 3.1), '#ffe2b0', 260, 3.0, rot=(0, 0, 0))

# ================================================================== SET B: Bethlehem at dawn (P3-B: the telling)
TX = 12000.0
DOME_TOWN = dome(TX, 'np_sky_dawn.png')
box('gndt', (170, 170, 0.2), (TX, 0, -0.1), '#b3a184', img='nat_mud.png', tile=6.0)
ground_strip(TX - 4.2, -45, TX + 4.2, 45, img='nat_cobble.png', col='#c2ab84', tile=1.4)
ground_strip(TX + 4.2, 10, TX + 13, 22, img='nat_cobble.png', col='#c2ab84', tile=1.4)
horizon(TX, 0, mood='dawn', flat_r=80, seed=4)
row_y(TX - 7.8, -44, 44, +1, 4, skip=[(-0.6, 10.0)])
row_y(TX + 7.8, -44, 44, -1, 9, skip=[(16.0, 6.5)])
INN = inn(TX - 6.6, -0.6, yaw=math.pi / 2, seed=6)   # centre 3.3 west: at TX-3.3 the front wall plane lands at x=TX-1.9, in the street (measured vs the west lane + courtyard pair)
WEL = well(TX - 3.6, -3)
LIFE.idler(LIFE.npc('wellw3', 320), WEL[0], WEL[1], math.pi, beh='work', shot='S2')
box('wellcrate', (0.62, 0.62, 0.5), (TX - 3.9, -5.6, 0.25), '#7a5c38', img='nat_wood.png', tile=0.2)   # south of the well: the first spot stood in MICAH_T's locked street path (measured 0.075)
box('wellcrate', (0.55, 0.55, 0.44), (TX - 3.85, -5.55, 0.72), '#7a5c38', img='nat_wood.png', tile=0.2)
cyl('welljar', 0.19, 0.48, (TX - 4.9, -1.6, 0.24), '#9a6a48', verts=10)
cyl('welljar', 0.15, 0.38, (TX - 4.55, -1.15, 0.19), '#8a5f40', verts=10)
for wx in (1.5, 5.5):
    cyl('washpost', 0.05, 2.4, (TX - 6.5, wx, 1.2), '#6e5136', verts=8)
cyl('washline', 0.015, 4.0, (TX - 6.5, 3.5, 2.35), '#4c3822', rot=(math.pi / 2, 0, 0), verts=6)
box('washcloth', (0.05, 0.7, 0.85), (TX - 6.5, 2.6, 1.9), '#a8b0b8', img='nat_weave.png', tile=0.3)
box('washcloth', (0.05, 0.6, 0.7), (TX - 6.5, 4.1, 1.97), '#b8a888', img='nat_weave.png', tile=0.3)
MK = market(TX + 8.6, 16, yaw=math.pi / 2, n=2, seed=3)
for i, (vx, vy, vf) in enumerate(MK):
    LIFE.idler(LIFE.npc('vend3%d' % i, 330 + i), vx, vy, vf, beh='work', shot='S2')
LIFE.lane('plz', [(TX + 6.0, 24), (TX + 6.0, 8), (TX + 7.1, 8), (TX + 7.1, 24)], n=2, speed=0.9, shot='S2', seed=71, closed=True, mode='loop')   # closed loop: as a 16 m pingpong lane both walkers hit a route end inside the shot and LIFE's turnaround lateral flip read as a 24 m/s probe jump (measured)
LIFE.pair('prct3', TX - 8.5, -3.0, 0.8, seed=73, shot='S2')
LIFE.smoke(TX - 7.8, 20, 5.6); LIFE.smoke(TX + 7.8, -16, 5.8); LIFE.smoke(TX - 7.8, -26, 5.4)
LIFE.birds(TX, -30, z=35)
NEIGH = villager('neigh', '#e8b894', '#7d5a78', who='NEIGHBOUR', h=0.96, female=True, stola=True)
DWALK1 = villager('dwalk1', SKINS[1], TCOLS[0], h=0.97, beard='#3a2a1c')
DWALK2 = villager('dwalk2', SKINS[3], TCOLS[5], h=0.94, female=True, stola=True)
TOWNF1 = villager('townf1', SKINS[4], TCOLS[1], h=0.98, beard='#3a2a1c')
TOWNF2 = villager('townf2', SKINS[2], TCOLS[3], h=0.95, female=True, stola=True)
MICAH_T = shepherd('micaht', '#c99872', '#6b543a', who='MICAH', h=0.99, beard='#8a8378')
TOBI_T = villager('tobit', '#eec39e', '#7d6a4a', who='TOBI', h=0.66, kid=True)
point('dawnsun', (TX - 10, -30, 12), '#ffd9a8', 3800, 4)
area('dawnfill', (TX + 4, 4, 9), '#ffdfae', 1300, 8, rot=(0.6, 0, 0))

# ================================================================== SET C: the fields at sunrise (P3-C)
FX = 24000.0
DOME_FIELD = dome(FX, 'np_sky_dawn.png')
box('gndf', (170, 170, 0.2), (FX, 0, -0.1), '#9a8a68', img='nat_grass.png', tile=6.0)
ground_strip(FX + 0.4, -48, FX + 2.6, 16, img='nat_road.png', col='#bfa87e', tile=3.0)
horizon(FX, 0, mood='dawn', flat_r=80, seed=6, towns=[(-10, -300)])
sheepfold(FX, -14, 7.5)
LIFE.herd('fold', FX, -14, shot=None, n=9, radius=3.2, wander=0.25, seed=3)
LIFE.herd('flock', FX - 1, -15, shot=None, n=10, radius=6.0, wander=0.45, seed=4)
for ox, oy, osc in ((-14, 4, 1.2), (13, -6, 1.0), (-16, -24, 1.1), (15, -30, 0.95)):
    olive(FX + ox, oy, osc)
SUNBALL = sphere('sunball', (7, 7, 7), (FX - 10, -160, 16), '#ffd9a8', dyn=True, seg=14, ring=10, emit=1.7)
for i in range(6):
    a0 = i * (2 * math.pi / 6)
    sphere('firestone', (0.16, 0.14, 0.12), (FX + 2.5 + math.cos(a0) * 0.55, 6 + math.sin(a0) * 0.55, 0.08), '#7d7264', seg=8, ring=6)
MICAH_F = shepherd('micahf', '#c99872', '#6b543a', who='MICAH', h=0.99, beard='#8a8378')
TOBI_F = villager('tobif', '#eec39e', '#7d6a4a', who='TOBI', h=0.66, kid=True)
point('risesun', (FX - 8, -40, 14), '#ffd9a8', 3600, 5)
area('risefill', (FX + 3, -6, 11), '#ffdfae', 1200, 9, rot=(0.6, 0, 0))
LIFE.walker(LIFE.npc('shpd', 81), [(FX - 10, 10), (FX + 4, -2)], shot='S3', speed=0.85, mode='pingpong', end_dwell=2.0)
LIFE.birds(FX, -60, z=35)

CHARS = [MARY_S, JOSEPH_S, NEIGH, TOWNF1, TOWNF2, DWALK1, DWALK2, MICAH_T, TOBI_T, MICAH_F, TOBI_F]
SETCHARS = {'S1': [MARY_S, JOSEPH_S], 'S2': [NEIGH, TOWNF1, TOWNF2, DWALK1, DWALK2, MICAH_T, TOBI_T], 'S3': [MICAH_F, TOBI_F]}
for _sh in SETCHARS: SETCHARS[_sh] = list(SETCHARS[_sh]) + LIFE.people(_sh)
FISTCHK = ()
DYN = [FLAME, SUNBALL]
post_build(DYN, outline_extra=list(STAFF.children_recursive) + list(LAMBPOV.children_recursive)
           + list(MANG.children_recursive) + list(LAMBFLOOR.children_recursive))

# ================================================================== animation (leads/camera verbatim from the locked build)
def animate(t):
    sh = shot_of(t) or 'S1'
    LIFE.update(t, sh)
    for c in CHARS: hide([c.root] + list(c.root.children_recursive), c not in SETCHARS.get(sh, []))
    hide([DOME_TOWN], sh != 'S2'); hide([DOME_FIELD], sh != 'S3')
    hide([MANG] + list(MANG.children_recursive), sh != 'S1')
    hide([DONK_S] + list(DONK_S.children_recursive), sh != 'S1')
    hide([SHEEP_S] + list(SHEEP_S.children_recursive), sh != 'S1')
    hide([LAMBFLOOR] + list(LAMBFLOOR.children_recursive), not (sh == 'S1' and t >= 33.0))
    SUN.data.energy = 0.0 if sh == 'S1' else (1.6 if sh == 'S2' else 2.2)
    SUN.data.color = (1.0, 0.9, 0.78)
    if _bg: _bg.inputs[1].default_value = 0.03 if sh == 'S1' else 0.55
    LAMPL.data.energy = 300 + 26 * math.sin(t * 11.0) if sh == 'S1' else 0
    if sh == 'S1':
        MARY_S.pose(t, SX + 0.3, -5.9, 2.75, sit=True, z=0.05, mode='idle', speed=0.16, tilt=0.30)
        JOSEPH_S.pose(t, SX + 3.3, -4.6, -2.5, mode='idle', speed=0.22,
                      point=sched(t, [(6.2, 0.0), (6.7, 0.7), (9.6, 0.7), (10.1, 0.0)]))
        DONK_S.rotation_euler = (0, 0, 2.2 + 0.05 * math.sin(t * 0.5))
        if DONK_S_HEAD: DONK_S_HEAD.rotation_euler = (0.9 + 0.08 * math.sin(t * 0.5 + 1.0), 0, 0)
        if SHEEP_S_HEAD: SHEEP_S_HEAD.rotation_euler = (0.5 + 0.3 * math.sin(t * 0.45), 0, 0)
        SHEEP_S.rotation_euler = (0, 0, -1.2 + 0.05 * math.sin(t * 0.3))
    if sh == 'S2':
        NEIGH.pose(t, TX - 0.9, -4.6, 0.7, mode='idle', speed=0.24,   # east of the well: the first spot stood inside the well's own ring (measured 0.083)
                   point=sched(t, [(53.0, 0.0), (53.5, 0.85), (55.2, 0.85), (55.7, 0.0)]))
        mover(TOWNF1, t, [(48, TX + 2.2, -6.5), (56, TX + 1.1, -4.2), (66, TX + 1.1, -4.2)], -2.6)
        mover(TOWNF2, t, [(48, TX - 2.2, -7.5), (58, TX - 3.1, -4.8), (66, TX - 3.1, -4.8)], 2.8)
        mover(DWALK1, t, [(48, TX - 2.3, -12), (55, TX - 2.3, -12), (66, TX - 2.3, -27)], math.pi)
        mover(DWALK2, t, [(48, TX + 2.6, -18), (58, TX + 2.6, -18), (66, TX - 2.6, -18)], -math.pi / 2, carry=0.8)
        mover(MICAH_T, t, [(48, TX - 1.8, 9), (54, TX - 1.8, -1), (66, TX - 1.8, -9)], -0.4)
        mover(TOBI_T, t, [(48, TX + 1.8, 11), (54, TX + 1.6, 0.5), (66, TX + 1.6, -7)], -0.4,
              point=sched(t, [(56.2, 0.0), (56.7, 0.95), (58.8, 0.95), (59.3, 0.0)]))
    if sh == 'S3':
        mover(MICAH_F, t, [(66, FX - 2.4, 12), (82, FX - 2.4, -2)], -0.5,
              point=sched(t, [(74.4, 0.0), (74.9, 0.9), (78.0, 0.9), (78.5, 0.0)]))
        mover(TOBI_F, t, [(66, FX + 2.0, 14), (82, FX + 2.0, 0)], -0.5)

def set_cam(t):
    sh = shot_of(t) or 'S1'
    lamb = False; smode = 'none'
    if sh == 'S1':
        u = ss(0.0, 9.0, t)
        kneelz = 1.55 - 0.53 * ss(19.5, 21.5, t) + 0.53 * ss(42.5, 44.5, t)
        px = 0.85 + (0.95 - 0.85) * u - 0.1 * ss(44.5, 48.0, t)
        py = 3.3 - 4.3 * u + 3.4 * ss(44.5, 48.0, t)
        loc = Vector((SX + px, py, kneelz + abs(math.sin(t * 4.4)) * 0.02 * (1 - ss(19.5, 21.5, t)) * u))
        manger = Vector((SX + 1.9, -4.4, 1.0)); mary = Vector((SX + 0.3, -5.9, 0.75))
        lk = manger.lerp(head_of(JOSEPH_S), sched(t, [(5.8, 0.0), (6.4, 1.0), (10.2, 1.0), (10.8, 0.0), (36.4, 0.0), (37.0, 1.0), (40.4, 1.0), (41.0, 0.0)], 0.3))
        lk = lk.lerp(mary, sched(t, [(14.5, 0.0), (15.3, 0.8), (19.0, 0.8), (19.8, 0.0)], 0.35))
        lk = lk.lerp(Vector((SX + 0.95, -3.1, 0.25)), sched(t, [(31.5, 0.0), (32.3, 1.0), (35.8, 1.0), (36.6, 0.0)], 0.3))
        fists = [('c', (-0.13, -0.52, -0.52)), ('c', (0.15, -0.42, -0.34))]
        lamb = t < 33.0; smode = 'none'
        wob = 0.5
    elif sh == 'S2':
        u = (t - 48) / 18.0
        loc = Vector((TX + 0.2, 8.5 - u * 17, 1.61 + abs(math.sin(t * 4.5)) * 0.03))
        well = Vector((TX - 3.4, -3.2, 1.0)); ahead = Vector((TX, -20, 1.3))
        lk = ahead.lerp(well, sched(t, [(51.5, 0.0), (52.3, 1.0), (60.5, 1.0), (61.3, 0.0)], 0.35))
        lk = lk.lerp(head_of(TOBI_T), sched(t, [(56.0, 0.0), (56.6, 0.85), (59.0, 0.85), (59.6, 0.0)], 0.3))
        up = ss(52.5, 53.5, t) * (1 - ss(59.5, 60.5, t))
        fists = [('c', (-0.13 - 0.05 * up, -0.50, -0.50 + 0.16 * up)), ('c', (0.15 + 0.05 * up, -0.40, -0.32 + 0.16 * up))]
        smode = 'carry'
        wob = 0.85
    else:
        u = (t - 66) / 16.0
        loc = Vector((FX + 0.5, 13 - u * 14, 1.60 + abs(math.sin(t * 4.5)) * 0.03))
        flock = Vector((FX - 1, -13, 0.7)); town = Vector((FX - 3, -80, 6))
        lk = flock.lerp(head_of(MICAH_F), sched(t, [(74.2, 0.0), (74.8, 1.0), (78.2, 1.0), (78.8, 0.0)], 0.3))
        lk = lk.lerp(town, sched(t, [(78.6, 0.0), (79.6, 0.75)], 0.4))
        fists = [('c', (-0.13, -0.52, -0.52)), ('c', (0.15, -0.42, -0.34))]
        smode = 'walk'
        wob = 0.8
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
