"""POV Titanic — Part 3 (FINALE). Thomas Ward (POV, 23) gets Emma into the boat, watches it
lower away, stays for the end of the ship, survives the night on the overturned Collapsible B,
and finds Emma again on the Carpathia at dawn. Epilogue: New York, 1912.
Usage: blender -b --factory-startup -P stitanic3.py -- OUTDIR START END [STEP]
  env ENGINE=EEVEE (GPU) | WORKBENCH, RES=1080x1920, CHECK=1 (collision check), MP4=name (video render)
PACING WARP (updated pipeline): frames are OUTPUT time, tn = frame / 30; the animation and
camera keyframes below are STORY time, v = W(tn) via ptit3warp.json (loaded over pombase's
PART-based warp below — never inherit Pompeii's pp1 files).
Story 0..84 s plays out in 70.7536 output seconds, so the render is frames 0..2122;
the memorial card + end title are compositor work, and the compositor's raw-frame offset F0 = 0.
Scenes: the Part 2 boat deck (boarding + the lowering), the end of the ship (deck tilting,
lights out, the plunge), the sea at night (the swim to Collapsible B), the Carpathia at dawn
(the ladder, the search, the reunion, Howard's fate left open), and a New York room (the locket).
Dialogue timings / speakers come from ptit3lines.json (same folder, OUTPUT time); if a line
has no mouth envelope yet, a synthetic one is generated below so talk() works before the
audio pass. NOWV[0] is set to the output time before every animate()/set_cam() call.
FIX PASS rules carried from Part 2 (Dillon's notes): POV hands always in frame (rest pose
under the beats in _hands()); character paths run constant-speed (lpath) with a
distance-locked gait (pose_move/_gait); standing characters get idle life (_idle).
Deaths are implied, never shown: the plunge is sound and darkness, the sea is wreckage and
distance, and nobody dies on camera. Howard's fate is deliberately left open.
"""
import os, json
_here = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_here, 'pombase.py')).read())
HERE = _here

# ---- Titanic Part 3 dialogue (overrides the Pompeii lines pombase loaded); synth mouth envelopes if absent
_tit = os.path.join(_here, 'ptit3lines.json')
if os.path.exists(_tit):
    LINES = json.load(open(_tit))
    import random as _rnd
    for _l in LINES:
        if not _l.get('env'):
            _r = _rnd.Random(_l['key']); _n = int(_l['dur'] * 30) + 2
            _l['env'] = [round(max(0.02, min(1.0, (0.35 + 0.65 * abs(math.sin(i * 0.85 + _r.uniform(0, 3)))) * min(1.0, i / 3.0, (_n - i) / 3.0))), 3)
                         for i in range(_n)]

# ---- Titanic Part 3 pacing warp (same override pattern as LINES): pombase loaded its warp
# from 'pp%dwarp.json' % PART, and the shared PC folder holds POMPEII's pp1warp.json —
# inheriting it would silently warp Titanic to Pompeii's pacing. W()/Winv() read the global
# WARP at call time, so rebinding it here (identity if the file is absent) is the whole fix.
_twf = os.path.join(_here, 'ptit3warp.json')
WARP = json.load(open(_twf)) if os.path.exists(_twf) else [[0.0, 0.0], [1000.0, 1000.0]]

# ---- night: pombase builds a day sky + sun for the GPU engines; Part 3 starts deep night.
if ENGINE != 'WORKBENCH':
    for _n in W0.node_tree.nodes:
        if _n.type == 'TEX_SKY':
            try: _n.sun_elevation = math.radians(-2.0)   # sun below the horizon -> night sky
            except Exception: pass
    W0.node_tree.nodes['Background'].inputs[1].default_value = 0.30
    _sunl = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN'][0]
    _sunl.data.energy = 0.22; _sunl.data.color = (0.62, 0.72, 0.95)

# ================================================================== shots
DECK3, LOWER, SINK, SEA, DAWN, NY = (0.0, 17.0), (17.0, 29.0), (29.0, 49.0), (49.0, 59.0), (59.0, 76.0), (76.0, 84.0)
SHOTS = [(DECK3[0], DECK3[1], 'deck3'), (LOWER[0], LOWER[1], 'lower'), (SINK[0], SINK[1], 'sink'),
         (SEA[0], SEA[1], 'sea'), (DAWN[0], DAWN[1], 'dawn'), (NY[0], NY[1], 'ny')]
def shot_of(v):
    for a, b, n in SHOTS:
        if a <= v < b: return n
    return None

# ================================================================== helpers (spom idiom, as Parts 1-2)
def tb(name, size, loc, color, img=None, tile=2.0, rough=0.85, **k):
    """textured static box (world-space tiled)"""
    return box(name, size, loc, color, rough=rough, img=img, tile=tile if img else 0.0, **k)
def look_at(loc, tgt, roll=0.0):
    q = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y')
    return (q.to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, 'Z')).to_euler()
def blendv(a, b, u): return tuple(L(p, q, u) for p, q in zip(a, b))
def looks(v, lst):
    cur = lst[0][1]
    for k in range(1, len(lst)):
        t, tg = lst[k]
        cur = blendv(cur, tg, ss(t, t + 0.6, v))
    return cur
def shake(v, t0, dur, amp, f=17.0):
    if not (t0 <= v < t0 + dur): return (0, 0, 0)
    e = amp * (1 - (v - t0) / dur) ** 1.5
    return (e * math.sin(v * f * 6.28), e * math.sin(v * f * 1.3 * 6.28 + 1), e * 0.6 * math.sin(v * f * 0.7 * 6.28 + 2))
def sched(v, pts, r=0.45, ang=False):
    cur = pts[0][1]
    for t, val in pts[1:]:
        if ang:
            d = (val - cur + math.pi) % (2 * math.pi) - math.pi; val = cur + d
        cur = cur + (val - cur) * ss(t, t + r, v)
    return cur
def hide_tree(o, h):
    o.hide_render = h
    for c in o.children_recursive: c.hide_render = h
def eyes(p): return tuple(p.head.matrix_world.translation + Vector((0, 0, 0.02)))
EYE = 1.60

WOOD = ('#8a6a48', 'pom_floor.png', 1.6)        # tinted floor texture: cabin floors, deck planks
CREAM = ('#ffffff', 'pom_plaster_cream.png', 2.2)
WHITE = ('#ffffff', 'pom_plaster_white.png', 2.2)
OCHRE = ('#ffffff', 'pom_plaster_ochre.png', 2.2)

# ================================================================== SET D: boat deck at night (Part 2 set, verbatim) — the boarding boat is dynamic now
tb('dfloor', (15, 30, 0.3), (0, 44, -0.15), '#6e5136', 'pom_floor.png', 2.2)
box('sea', (1600, 1600, 0.2), (0, 44, -0.72), '#101c28', rough=0.08)
box('sea2', (500, 500, 0.2), (-320, 44, -0.60), '#16222e', rough=0.06)
tb('dhouse', (0.4, 26, 3.6), (4.7, 44, 1.8), *WHITE)
tb('dhouserf', (1.6, 26.5, 0.25), (4.3, 44, 3.72), '#3c4148', rough=0.8)
for k in range(6):
    wy = 34.5 + k * 3.8
    box('dwin', (0.05, 0.8, 0.9), (4.49, wy, 1.75), '#ffca7a', emit=1.6, rough=0.3)
    box('dwinf', (0.04, 0.95, 0.08), (4.485, wy, 2.24), '#4a4238')
box('ddoor', (0.06, 1.0, 2.15), (4.48, 47.0, 1.07), '#4e3a26', rough=0.7)
sphere('dknob', (0.03, 0.03, 0.03), (4.44, 46.6, 1.05), '#c8a050', metal=0.7, rough=0.3)
tb('dmass', (7, 30, 7), (9.5, 44, 3.5), *WHITE)
for fy in (37.5, 50.5):
    cyl('funnel', 1.55, 8.5, (13.5, fy, 9.5), '#8a6a42', verts=18, rough=0.6)
    cyl('funnelt', 1.58, 1.6, (13.5, fy, 14.6), '#14161a', verts=18, rough=0.6)
cyl('mast', 0.09, 24, (-1.0, 27.5, 12), '#3a3f46', verts=10, rough=0.5)
for k in range(21):
    ry = 30.5 + k * 1.35
    cyl('rpost', 0.035, 1.05, (-4.2, ry, 0.53), '#565d66', verts=8, metal=0.6, rough=0.4)
cyl('rtop', 0.055, 28, (-4.2, 44, 1.10), '#6b4a2c', rot=(math.pi / 2, 0, 0), verts=10, rough=0.6)
cyl('rmid', 0.025, 28, (-4.2, 44, 0.62), '#565d66', rot=(math.pi / 2, 0, 0), verts=8, metal=0.6, rough=0.4)
def lifeboat(by):
    box('boat', (0.95, 3.1, 0.5), (3.55, by, 0.62), '#e8e4da', rough=0.5)
    box('boatin', (0.75, 2.9, 0.1), (3.55, by, 0.90), '#5a4632', rough=0.8)
    box('boatsk', (1.1, 0.3, 0.38), (3.55, by - 1.2, 0.19), '#4a4038')
    box('boatsk', (1.1, 0.3, 0.38), (3.55, by + 1.2, 0.19), '#4a4038')
    for sy in (-1, 1):
        cyl('davit', 0.05, 1.7, (3.55, by + sy * 1.75, 0.85), '#3f454e', verts=8, metal=0.5, rough=0.4)
        cyl('davitarm', 0.04, 0.8, (3.35, by + sy * 1.75, 1.72), '#3f454e', rot=(0, math.pi / 2.4, 0), verts=8, metal=0.5, rough=0.4)
lifeboat(38.0); lifeboat(51.5)
for vx, vy in ((-2.5, 34.0), (1.5, 55.0)):
    cyl('vent', 0.16, 1.5, (vx, vy, 0.75), '#7a4a3a', verts=12, rough=0.5)
    sphere('ventc', (0.30, 0.30, 0.24), (vx, vy, 1.55), '#8a5540', seg=12, ring=8, rough=0.5)
box('winch', (0.9, 0.7, 0.6), (2.2, 41.0, 0.3), '#3f454e', metal=0.4, rough=0.5)
for k in range(3): cyl('rope', 0.26 - k * 0.04, 0.07, (-3.4, 49.5, 0.035 + k * 0.07), '#9a8a6a', verts=14, rough=1.0)
LAMPPOSTS = []
for ly in (35.0, 53.0):
    cyl('lamp', 0.045, 2.5, (-3.9, ly, 1.25), '#2e3238', verts=8, metal=0.5, rough=0.4)
    LAMPPOSTS.append(sphere('lampg', (0.11, 0.11, 0.13), (-3.9, ly, 2.6), '#ffc478', seg=10, ring=6, emit=3.0, dyn=True))
STARS = []
_sr = random.Random(1912)
for k in range(220):
    az = _sr.uniform(-2.6, 0.9); el = _sr.uniform(0.10, 1.45); rr = _sr.uniform(520, 780)
    sx = math.cos(el) * math.sin(az) * rr; sy = 44 + math.cos(el) * math.cos(az) * rr * 0.7; sz = math.sin(el) * rr
    STARS.append(sphere('star', (1.5, 1.5, 1.5), (sx, sy, sz), '#dfe8f4', seg=6, ring=4, emit=1.8, dyn=True))
# the boat station davits (Part 2 statics) — the boat itself is the dynamic BOAT3 group below
for sy in (-1, 1):
    cyl('odavit', 0.05, 2.9, (-4.32, 38.0 + sy * 1.65, 1.45), '#3f454e', verts=8, metal=0.5, rough=0.4)
    cyl('odavitarm', 0.04, 1.15, (-4.62, 38.0 + sy * 1.65, 2.95), '#3f454e', rot=(0, -0.7, 0), verts=8, metal=0.5, rough=0.4)
box('crate', (0.7, 0.7, 0.7), (2.8, 36.5, 0.35), '#5a4632', rough=0.85)
# Part 3: the boarding boat — a real group that lowers with Emma in it, then rows away
BOAT3 = empty('boat3', (-4.95, 38.0, 1.02))
box('boat3hull', (0.95, 3.1, 0.5), (0, 0, 0), '#e8e4da', BOAT3, rough=0.5, static=False)
box('boat3in', (0.75, 2.9, 0.1), (0, 0, 0.28), '#5a4632', BOAT3, rough=0.8, static=False)
box('boat3sk', (1.1, 0.3, 0.38), (0, -1.2, -0.31), '#4a4038', BOAT3, rough=0.6, static=False)
box('boat3sk', (1.1, 0.3, 0.38), (0, 1.2, -0.31), '#4a4038', BOAT3, rough=0.6, static=False)
for _ty in (-0.95, 0.0, 0.95):
    box('boat3th', (0.8, 0.26, 0.05), (0, _ty, 0.16), '#7a6248', BOAT3, rough=0.8, static=False)
# the falls: rope cylinders from the davit arms to the gunwale, lengthened per frame
FALL1 = cyl('fall1', 0.012, 1.65, (-4.95, 36.5, 2.10), '#9a8a6a', verts=6, rough=0.9, dyn=True, static=False)
FALL2 = cyl('fall2', 0.012, 1.65, (-4.95, 39.5, 2.10), '#9a8a6a', verts=6, rough=0.9, dyn=True, static=False)
# Part 3: the sea coming up the ship's side as the bow dips (SINK) — dynamic sheet outboard of the rail
WTR_DECK = box('wtrDeck', (3.0, 26.0, 0.02), (-5.8, 44, -0.62), '#2b5a80', rough=0.18, dyn=True, static=False)

# ================================================================== SET E: the sea at night + the overturned Collapsible B (centre x=200)
box('seasea', (300, 300, 0.2), (200, 0, -0.20), '#0d1826', rough=0.08)
# the collapsible, upside down: pale hull bottom up, keel strip along the top
box('colhull', (2.3, 7.6, 0.85), (200, 0, 0.10), '#c9c2b2', rough=0.7, bevel=0.08)
box('colkeel', (0.5, 7.0, 0.12), (200, 0, 0.58), '#8f887a', rough=0.8)
for _ry in (-2.8, -1.4, 0.0, 1.4, 2.8):
    box('colrib', (2.0, 0.14, 0.06), (200, _ry, 0.545), '#a39a89', rough=0.8)
# wreckage adrift — kept clear of the swim lane (x 199.3..200.7)
box('wkcrate', (0.8, 0.8, 0.55), (197.5, -8.5, 0.02), '#5a4632', rot=(0.15, 0.1, 0.35), rough=0.85)
box('wkcrate2', (0.6, 0.6, 0.4), (203.1, -11.5, 0.0), '#4e3a26', rot=(-0.1, 0.2, -0.3), rough=0.85)
box('wkpanel', (0.95, 2.1, 0.07), (202.9, -5.2, 0.03), '#5a3a22', rot=(0.08, -0.05, 0.4), rough=0.8)
cyl('wkbarrel', 0.30, 0.85, (197.1, -12.5, 0.02), '#4a4238', rot=(math.pi / 2, 0, 0.3), verts=12, rough=0.7)
box('wkchair', (0.5, 0.5, 0.06), (203.5, -8.8, 0.04), '#6a5136', rot=(0.3, 0.1, 0.9), rough=0.85)
box('wkchairb', (0.5, 0.06, 0.55), (203.6, -9.05, 0.22), '#6a5136', rot=(0.3, 0.1, 0.9), rough=0.85)
cyl('wkrope', 0.24, 0.07, (198.1, -3.2, 0.02), '#9a8a6a', verts=12, rough=1.0)

# ================================================================== SET F: RMS Carpathia at dawn (centre x=300) — hull side, ladder, deck
box('carsea', (300, 300, 0.2), (300, 0, -0.25), '#101c28', rough=0.08)
box('carhull', (1.0, 64, 6.0), (292.4, 4, 0.0), '#22262d', metal=0.3, rough=0.5)
box('carband', (1.04, 64, 0.5), (292.4, 4, -0.55), '#3a4149', rough=0.6)
for _pz in (3.6, 5.2):
    for _py in range(-20, 34, 6):
        cyl('carport', 0.16, 0.06, (291.88, _py, _pz), '#ffca7a', rot=(0, math.pi / 2, 0), verts=12, emit=1.4, rough=0.3)
tb('cardeck', (16.5, 64, 0.3), (301.2, 4, 2.85), '#6e5136', 'pom_floor.png', 2.2)
box('carbulw', (0.25, 64, 0.8), (293.05, 4, 3.4), '#394048', rough=0.6)
tb('carhouse', (0.4, 30, 3.4), (308.6, 2, 4.7), *WHITE)
tb('carhouserf', (1.6, 30.5, 0.25), (308.2, 2, 6.5), '#3c4148', rough=0.8)
for k in range(5):
    box('carwin', (0.05, 0.8, 0.9), (308.39, -6 + k * 4.2, 5.0), '#ffca7a', emit=1.6, rough=0.3)
cyl('carfunnel', 1.4, 7.5, (311.5, 20, 6.6), '#5a4632', verts=16, rough=0.6)
cyl('carfunnelt', 1.43, 1.4, (311.5, 20, 11.0), '#14161a', verts=16, rough=0.6)
cyl('carmast', 0.08, 16, (297.0, -14, 11.0), '#3a3f46', verts=8, rough=0.5)
for vx, vy in ((298.0, -6.0), (303.0, 18.0)):
    cyl('carvent', 0.15, 1.4, (vx, vy, 3.7), '#7a4a3a', verts=10, rough=0.5)
    sphere('carventc', (0.28, 0.28, 0.22), (vx, vy, 4.5), '#8a5540', seg=10, ring=6, rough=0.5)
CARLAMPS = []
for ly in (-4.0, 16.0):
    cyl('carlamp', 0.04, 2.4, (294.2, ly, 4.2), '#2e3238', verts=8, metal=0.5, rough=0.4)
    CARLAMPS.append(sphere('carlampg', (0.10, 0.10, 0.12), (294.2, ly, 5.5), '#ffc478', seg=10, ring=6, emit=2.6, dyn=True))
# the rope-and-wood ladder up the hull side at y=6 (rails + rungs the POV hands climb)
for _ly in (5.78, 6.22):
    box('ladrail', (0.05, 0.05, 3.4), (291.82, _ly, 1.5), '#565c62', rough=0.5)
for _k in range(9):
    cyl('ladrung', 0.02, 0.44, (291.82, 6.0, 0.32 + _k * 0.35), '#7a6248', rot=(math.pi / 2, 0, 0), verts=8, rough=0.7)

# ================================================================== SET G: a New York room, 1912 (centre x=400) — warm interior
tb('nfloor', (7.5, 6.5, 0.3), (400, 0.2, -0.15), *WOOD)
tb('nwallW', (0.2, 6.5, 2.7), (396.6, 0.2, 1.35), *OCHRE)
tb('nwallE', (0.2, 6.5, 2.7), (403.4, 0.2, 1.35), *OCHRE)
tb('nwallS', (7.0, 0.2, 2.7), (400, -3.0, 1.35), *OCHRE)
tb('nwallN', (7.0, 0.2, 2.7), (400, 3.4, 1.35), *OCHRE)
tb('nceil', (7.5, 6.5, 0.25), (400, 0.2, 2.82), '#cbb9a0', rough=0.95)
box('nrug', (3.4, 2.6, 0.02), (400, 0.2, 0.011), '#6a4a3a', rough=1.0)
# the window on the north wall: bright morning plane + frame + curtains
box('nwin', (1.7, 0.05, 1.35), (400.7, 3.28, 1.62), '#ffedbe', emit=1.3, rough=0.4)
box('nwinf', (1.86, 0.07, 0.09), (400.7, 3.29, 2.33), '#4a3a2a', rough=0.6)
box('nwinf', (1.86, 0.07, 0.09), (400.7, 3.29, 0.91), '#4a3a2a', rough=0.6)
box('nwinf', (0.09, 0.07, 1.5), (399.79, 3.29, 1.62), '#4a3a2a', rough=0.6)
box('nwinf', (0.09, 0.07, 1.5), (401.61, 3.29, 1.62), '#4a3a2a', rough=0.6)
box('nwinbar', (0.05, 0.05, 1.35), (400.7, 3.285, 1.62), '#4a3a2a', rough=0.6)
box('ncurt', (0.36, 0.06, 1.55), (399.62, 3.26, 1.6), '#7a4a56', rough=1.0)
box('ncurt', (0.36, 0.06, 1.55), (401.78, 3.26, 1.6), '#7a4a56', rough=1.0)
# the table between them, her chair, the sideboard with its lamp
box('ntable', (1.6, 0.95, 0.06), (400, 0.1, 0.74), '#5a3a22', rough=0.6)
for _lx, _ly in ((399.35, -0.28), (400.65, -0.28), (399.35, 0.48), (400.65, 0.48)):
    box('ntableleg', (0.07, 0.07, 0.72), (_lx, _ly, 0.37), '#4a3220', rough=0.6)
box('nchairseat', (0.5, 0.45, 0.05), (400.1, 0.95, 0.46), '#5a3a22', rough=0.6)
box('nchairback', (0.5, 0.05, 0.62), (400.1, 1.16, 0.78), '#5a3a22', rough=0.6)
for _lx, _ly in ((399.9, 0.78), (400.3, 0.78), (399.9, 1.12), (400.3, 1.12)):
    box('nchairleg', (0.05, 0.05, 0.45), (_lx, _ly, 0.225), '#4a3220', rough=0.6)
box('nside', (1.6, 0.5, 0.9), (397.3, 2.8, 0.45), '#4e3a26', rough=0.7)
cyl('nlampstem', 0.025, 0.42, (397.1, 2.8, 1.11), '#8a6a34', verts=8, metal=0.6, rough=0.35)
sphere('nlampsh', (0.16, 0.16, 0.13), (397.1, 2.8, 1.38), '#ffd9a0', seg=10, ring=6, emit=2.0, dyn=True)
box('npic', (0.05, 0.8, 1.0), (403.28, 0.4, 1.7), '#4a3a2a', rough=0.6)
box('npicg', (0.04, 0.66, 0.86), (403.27, 0.4, 1.7), '#8a7a5a', rough=0.4)
box('nteapot', (0.16, 0.16, 0.14), (399.6, 0.28, 0.84), '#aeb6ba', metal=0.6, rough=0.35)
for _cx in (399.85, 400.3):
    cyl('ncup', 0.045, 0.06, (_cx, -0.12, 0.80), '#e8e2d4', verts=12, rough=0.4)

# ================================================================== people (Part 1-2 cast + the Carpathia crewman + crowds)
DRESS = '#7a3b4a'
EMMA = Person('emma', skin='#f1c7a3', top=DRESS, legs='#3a3230', shoes='#2a1e16', hair='#c9a86a', h=0.90, w=0.85,
              hairstyle='long', female=True)
box('emmaskirt', (0.42, 0.27, 0.80), (0, 0, -0.30), DRESS, EMMA.torso, bevel=0.06, rough=0.95)
EMMA.who = 'EMMA'
HOWARD = Person('howard', skin='#e8b48a', legs='#26262a', shoes='#241a12', hair='#6b6b6b', h=1.0, w=1.08,
                hairstyle='short', jacket='#2e3440', tie='#6e2434', beard='#6b6b6b')
HOWARD.who = 'HOWARD'
STEWARD = Person('steward', skin='#d29a6c', legs='#1e2026', shoes='#1a1512', hair='#2a1b12', h=0.99,
                 hairstyle='short', jacket='#23252c', tie='#101014')
STEWARD.who = 'STEWARD'
OFFICER = Person('officer', skin='#e8b48a', legs='#23252c', shoes='#1a1512', hair='#2a1b12', h=1.02,
                 hairstyle='short', jacket='#20242e', tie='#101014')
OFFICER.who = 'OFFICER'
CREWMAN = Person('crewman', skin='#d9a27a', legs='#23252c', shoes='#1a1512', hair='#3d2617', h=1.0,
                 hairstyle='short', jacket='#2a2e38', tie='#101014')
CREWMAN.who = 'CREWMAN'
CREW = Person('crew', skin='#c48a5c', top='#4a4238', legs='#22262b', shoes='#1c1712', hair='#2a1b12', h=1.01,
              hairstyle='short')
BGD1 = Person('bgd1', skin='#d9a27a', legs='#2b2f3a', shoes='#2a1e16', hair='#3d2617', h=0.98, hairstyle='short', jacket='#3a4149')
BGD2 = Person('bgd2', skin='#b57a52', top='#44543e', legs='#3a3230', shoes='#2a1e16', hair='#1a1410', h=0.93, w=0.85,
              hairstyle='bun', female=True)
box('bgd2skirt', (0.42, 0.27, 0.80), (0, 0, -0.30), '#44543e', BGD2.torso, bevel=0.06, rough=0.95)
BGC = Person('bgc', skin='#e2ad86', legs='#26262a', shoes='#241a12', hair='#5b3a22', h=0.97, hairstyle='short', jacket='#37302a')
BGS1 = Person('bgs1', skin='#c48a5c', legs='#2b2f3a', shoes='#2a1e16', hair='#3a2416', h=1.0, hairstyle='short', jacket='#2c3138', bag=True)
BGS2 = Person('bgs2', skin='#f3d2b8', top='#5e4a68', legs='#3a3230', shoes='#2a1e16', hair='#8a6a42', h=0.92, w=0.85,
              hairstyle='long', female=True)
box('bgs2skirt', (0.42, 0.27, 0.80), (0, 0, -0.30), '#5e4a68', BGS2.torso, bevel=0.06, rough=0.95)
# the men of Collapsible B: some thirty souls stood the night on the overturned boat; we dress 24
_SEASKIN = ['#f1c7a3', '#e8b48a', '#d29a6c', '#b57a52', '#8d5a3b', '#f3d2b8']
_SEAHAIR = ['#2a1b12', '#3d2617', '#5b3a22', '#1a1410', '#6b6b6b', '#8a6a42']
_SEATOP = ['#2e3440', '#37302a', '#3a4149', '#2c3138', '#44543e', '#4a4238', '#23252c', '#5e4a68']
SEAMEN = []
_sear = random.Random(15)
for _i in range(24):
    _p = Person('sea%02d' % (_i + 1), skin=_sear.choice(_SEASKIN), top=_sear.choice(_SEATOP),
                legs=_sear.choice(['#26262a', '#2b2f3a', '#3a3230']), shoes='#241a12',
                hair=_sear.choice(_SEAHAIR), h=_sear.uniform(0.95, 1.03), hairstyle='short',
                jacket=_sear.choice(_SEATOP) if _i % 2 == 0 else None)
    SEAMEN.append(_p)
SEAPOS = []
for _yy in (-3.1, -2.2, -1.3, -0.4, 0.5, 1.4, 2.3, 3.1):
    SEAPOS.append((199.55, _yy, False)); SEAPOS.append((200.45, _yy, False))
for _yy in (-2.6, -0.9, 0.9, 2.6):
    SEAPOS.append((198.92, _yy, True)); SEAPOS.append((201.08, _yy, True))
SEAFACE = [-2.6, 2.4, -1.2, 1.1, 3.0, -3.0, 0.4, -0.5, 2.9, -2.8, 1.3, -1.4, 0.2, -0.2, 2.2, -2.1,
           -1.5708, -1.5708, -1.5708, -1.5708, 1.5708, 1.5708, 1.5708, 1.5708]
# Carpathia survivors on deck, blankets over their shoulders
SVS = []
_svspots = [(300.0, -2.0), (303.0, 0.5), (298.5, 8.0), (305.0, 6.0), (301.0, 14.0), (306.0, 16.0)]
for _i, (_sx, _sy) in enumerate(_svspots):
    _p = Person('sv%d' % (_i + 1), skin=_SEASKIN[_i % 6], top=_SEATOP[_i % 8], legs='#3a3230', shoes='#2a1e16',
                hair=_SEAHAIR[_i % 6], h=(0.93 + 0.02 * _i), hairstyle='short' if _i % 2 == 0 else 'bun',
                female=(_i % 2 == 1))
    box('svblanket', (0.46, 0.32, 0.52), (0, 0, 0.28), '#6e5a48' if _i % 2 == 0 else '#5e5648', _p.torso, bevel=0.05, rough=1.0)
    SVS.append(_p)
box('emmablanket', (0.44, 0.30, 0.52), (0, 0, 0.28), '#5e5648', EMMA.torso, bevel=0.05, rough=1.0).hide_render = True
EMMABLANKET = [o for o in EMMA.torso.children if o.name.startswith('emmablanket')][0]
CHARS = [EMMA, HOWARD, STEWARD, OFFICER, CREWMAN, CREW, BGD1, BGD2, BGC, BGS1, BGS2] + SEAMEN + SVS
# Emma's coat: in her hand since Part 2 (then on her lap in the boat, then over her arm, then on her chair)
COAT = box('coat', (0.34, 0.09, 0.62), (31.30, 10.15, 1.28), '#5a2e35', rough=1.0, dyn=True, static=False, bevel=0.03)
# her mother's brass locket: worn at her chest, held in her fist on the Carpathia, given back in New York
LOCKET2 = empty('locket2', (29.62, 11.30, 0.72))
cyl('locket2d', 0.021, 0.007, (0, 0, 0), '#c8a050', LOCKET2, rot=(math.pi / 2, 0, 0), verts=14, metal=0.8, rough=0.25, static=False)
sphere('locket2g', (0.008, 0.004, 0.008), (0, -0.005, 0.012), '#7a2a3a', LOCKET2, seg=8, ring=5, static=False)
cyl('locket2ch', 0.0016, 0.16, (0, 0, 0.09), '#a8883e', LOCKET2, verts=6, metal=0.8, rough=0.3, static=False)

# ================================================================== POV arms: jacket sleeves, skin hands (spom pov_arm pattern, as Parts 1-2)
HANDS = empty('hands', (0, 0, 0), None)
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); link(CAM); S.camera = CAM; CAM.data.clip_start = 0.08; CAM.data.clip_end = 30000
HANDS.parent = CAM
def pov_arm(name, side):
    g = empty(name, (0, 0, 0), HANDS)
    cyl(name + 'arm', 0.052, 0.42, (0, 0, 0.21), '#2e3440', g, verts=14, static=False)
    cyl(name + 'cuff', 0.056, 0.05, (0, 0, 0.03), '#e8e2d4', g, verts=14, static=False)
    box(name + 'palm', (0.085, 0.03, 0.10), (0, 0, -0.04), '#e8b48a', g, bevel=0.012, static=False)
    fingers = []
    for k in range(4):
        f = empty(name + 'f', (side * (-0.03 + k * 0.02), 0, -0.09), g)
        capsule(name + 'fc', 0.0105, 0.055, (0, 0, 0), '#e8b48a', f); fingers.append(f)
    th = empty(name + 'th', (side * -0.045, 0.0, -0.03), g); capsule(name + 'thc', 0.012, 0.05, (0, 0, 0), '#e8b48a', th); th.rotation_euler = (0, side * 0.7, 0)
    return g, fingers
ARM_R, FING_R = pov_arm('armR', 1)
ARM_L, FING_L = pov_arm('armL', -1)
def place_arm(g, fingers, on, loc, rot, curl=0.0):
    hide_tree(g, not on)
    if not on: return
    g.location = loc; g.rotation_euler = rot
    for f in fingers: f.rotation_euler = (curl * 1.6, 0, 0)

# ---- lights for the GPU engines (Part 2's LIFTED deck values; per-shot energies set in animate)
DECKL = []
SEAL = [None]; DAWNL = [None]; NYLS = []
BGN = [None]; SUNL = [None]
if ENGINE != 'WORKBENCH':
    def area(loc, size, power, col=(1.0, 0.94, 0.84), rot=(0, 0, 0)):
        bpy.ops.object.light_add(type='AREA', location=loc, rotation=rot); o = bpy.context.object
        o.data.size = size; o.data.energy = power; o.data.color = col; return o
    def point(loc, power, col=(1.0, 0.85, 0.6)):
        bpy.ops.object.light_add(type='POINT', location=loc); o = bpy.context.object
        o.data.energy = power; o.data.color = col; o.data.shadow_soft_size = 0.25; return o
    for ly in (35.0, 53.0): DECKL.append((point((-3.85, ly, 2.55), 120, (1.0, 0.72, 0.42)), 120))   # deck lamps (lifted)
    DECKL.append((point((-3.30, 44.30, 2.00), 30, (1.0, 0.73, 0.44)), 30))                  # warm spill at the rail mark
    DECKL.append((point((3.40, 46.40, 2.00), 16, (1.0, 0.74, 0.46)), 16))                   # deckhouse door glow
    DECKL.append((point((-3.70, 38.20, 2.50), 42, (1.0, 0.73, 0.44)), 42))                  # boat station: officer + Emma read at the rail
    DECKL.append((area((-1.5, 44, 3.2), 6.0, 36, (0.55, 0.68, 0.95)), 36))                  # cold night wash on deck
    SEAL[0] = area((200, 0, 9), 26.0, 0, (0.50, 0.65, 0.95))                                # the sea at night: near-dark, starlight only
    DAWNL[0] = area((300, 4, 14), 34.0, 0, (0.75, 0.82, 0.95))                              # grey dawn over the Carpathia
    DAWNL.append(None)
    NYLS.append(point((397.1, 2.8, 1.7), 0, (1.0, 0.78, 0.52)))                             # the sideboard lamp
    NYLS.append(point((400.0, 0.4, 2.3), 0, (1.0, 0.82, 0.58)))                             # warm room fill
    NYLS.append(area((400.7, 1.0, 2.4), 3.0, 0, (1.0, 0.90, 0.72)))                         # morning through the window
    BGN[0] = W0.node_tree.nodes['Background']
    SUNL[0] = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN'][0]
finalize_batches()

# ================================================================== shared paths (lpath idiom, as Part 2)
def lpath(keys, v):
    """piecewise-linear path: constant ground speed between keys"""
    if v <= keys[0][0]: return tuple(keys[0][1:])
    for a, b in zip(keys, keys[1:]):
        if v <= b[0]:
            u = (v - a[0]) / (b[0] - a[0]); return tuple(L(p, q, u) for p, q in zip(a[1:], b[1:]))
    return tuple(keys[-1][1:])
def emma_deck3(v): return lpath([(0, -3.55, 38.4), (3.2, -3.55, 38.4), (4.6, -4.35, 38.1), (5.5, -4.95, 37.45)], v)
def howard_sink(v): return lpath([(29, -3.35, 44.3), (36, -2.65, 48.8), (42, -1.45, 52.8), (46, -0.65, 54.8), (49, -0.45, 55.3)], v)
def bgd1_sink(v): return lpath([(29, -1.2, 44.5), (46, -2.3, 54.0)], v)
def bgd2_sink(v): return lpath([(29, -3.1, 43.5), (46, -3.3, 51.0)], v)
def bgc_sink(v): return lpath([(29, 0.8, 38.9), (46, 2.2, 52.0)], v)
def bgs1_sink(v): return lpath([(29, 2.6, 41.5), (46, 3.0, 55.0)], v)
def bgs2_sink(v): return lpath([(29, -0.4, 36.6), (46, -2.4, 47.0)], v)
def emma_dawn(v): return lpath([(59, 303.5, 12.5), (70.6, 303.5, 12.5), (72.4, 302.6, 12.2), (76, 302.6, 12.2)], v)

# ================================================================== locomotion + idle life (fix pass, verbatim pattern from Part 2)
_GAIT = {}
def _gait(p, v, shot, x, y, arms_free):
    """distance-locked walk cycle layered over pose(mode='idle'): the leg phase
    advances with the distance actually travelled (accumulated per character,
    re-anchored at every shot change), so feet plant instead of skating and the
    cadence follows the ground speed on every leg of the path."""
    st = _GAIT.get(p.name)
    if st is None or st[0] != shot: st = _GAIT[p.name] = [shot, x, y, 0.0]
    d = math.hypot(x - st[1], y - st[2])
    if d < 1.5: st[3] += d
    st[1], st[2] = x, y
    ph = 2 * math.pi * st[3] / (1.34 * p.h * p.stride)
    sw = math.sin(ph) * 0.42 * p.stride
    p.legs[0].rotation_euler = (sw, 0, 0); p.legs[1].rotation_euler = (-sw, 0, 0)
    p.shin[0].rotation_euler = (max(0.0, -math.cos(ph)) * 0.6, 0, 0)
    p.shin[1].rotation_euler = (max(0.0, math.cos(ph)) * 0.6, 0, 0)
    p.hip.location.z += abs(math.cos(ph)) * 0.035
    p.torso.rotation_euler.x += 0.06
    if arms_free and not (p.who and speak_w(p.who) > 0.001):
        p.arms[0].rotation_euler = (-sw * 0.8, 0, -0.08); p.arms[1].rotation_euler = (sw * 0.8, 0, 0.08)
def _idle(p, v):
    """standing life layered over pose(mode='idle'): weight sway, breathing and
    glances around, phased per character (p.ph). Speaking gestures still apply."""
    ph = p.ph
    p.torso.rotation_euler.z += 0.022 * math.sin(v * 0.8 + ph * 1.7)
    p.torso.rotation_euler.x += 0.014 * math.sin(v * 0.53 + ph)
    p.hip.location.z += 0.007 * math.sin(v * 2.1 + ph * 2.0)
    p.head.rotation_euler.y += 0.09 * math.sin(v * 0.34 + ph * 2.3)
    p.head.rotation_euler.z += 0.02 * math.sin(v * 0.62 + ph)
def _speed(pathfn, v):
    x1, y1 = pathfn(v); x2, y2 = pathfn(v + 0.1)
    return math.hypot(x2 - x1, y2 - y1) / 0.1
def pose_move(p, v, shot, x, y, spd, face, arms_free=True, **kw):
    """pose a path character: distance-locked walk cycle when the path is
    actually moving, idle life when it is standing — never a glide."""
    p.pose(v, x, y, face, mode='idle', **kw)
    if spd > 0.05: _gait(p, v, shot, x, y, arms_free)
    else: _idle(p, v)

# ================================================================== the boat: lowered, then rowed away
def boat_z(v):
    if v < 16.5: return 1.02
    if v < 27.0: return L(1.02, -0.55, ss(16.5, 27.0, v))
    return -0.55 + 0.05 * math.sin(v * 1.3)
def boat_pos(v):
    if v < 27.0: return (-4.95, 38.0, boat_z(v))
    u = ss(27.0, 40.0, v)
    return (L(-4.95, -11.0, u), L(38.0, 24.0, u), boat_z(v))

# ================================================================== camera shots
def cam_deck3(v):
    x, y = spath([(0, 4.2, 48.0), (4, 2.6, 45.6), (9, 0.6, 43.4), (13, -0.8, 41.8), (17, -1.2, 41.2)], v)
    lst = [(0, (-3.35, 38.3, 1.45)), (3.4, (-3.9, 38.2, 1.35)), (6.2, (-4.6, 37.8, 1.30)),
           (10.0, (-4.95, 37.6, 1.45)), (13.2, (-3.35, 38.3, 1.50)), (15.2, (-4.95, 37.6, 1.35))]
    return dict(loc=(x, y, EYE + 0.005 * math.sin(v * 1.4)), look=looks(v, lst), lens=22)
def cam_lower(v):
    x, y = spath([(17, -1.2, 41.2), (20, -2.2, 40.6), (29, -2.9, 40.2)], v)
    bz = boat_z(v)
    lst = [(17, (-4.95, 37.6, 1.35)), (21, (-4.95, 37.8, bz + 0.9)), (29, (-4.95, 36.5, -0.2))]
    return dict(loc=(x, y, EYE + 0.004 * math.sin(v * 1.3)), look=looks(v, lst), lens=22)
def cam_sink(v):
    x, y = spath([(29, -2.5, 42.0), (36, -1.8, 46.5), (42, -0.6, 50.5), (46, 0.2, 52.5), (49, 0.4, 53.0)], v)
    z = spath([(29, 1.60, 0), (46, 1.60, 0), (47.5, 1.05, 0), (49, 0.18, 0)], v)[0]
    roll = sched(v, [(29, 0.0), (38, 0.05), (45, 0.13), (47, 0.22), (49, 0.48)])
    sh = shake(v, 45.5, 3.5, 0.05, 9.0)
    lst = [(29, (-2.6, 49.5, 1.45)), (36, (-2.0, 52.5, 1.45)), (42, (-1.1, 55.0, 1.45)),
           (45, (-0.2, 56.5, 2.4)), (47.5, (0.4, 53.0, 0.6))]
    return dict(loc=(x + sh[0], y + sh[1], z + sh[2]), look=looks(v, lst), lens=22, roll=roll)
def cam_sea(v):
    x, y = spath([(49, 200, -16.5), (52, 200, -11.0), (55, 200, -6.5), (56.5, 200, -4.6), (58, 200, -3.1), (59, 200, -2.9)], v)
    z = spath([(49, 0.38, 0), (55, 0.38, 0), (56.5, 0.78, 0), (58, 1.45, 0), (59, 1.40, 0)], v)[0]
    bob = 0.05 * math.sin(v * 2 * math.pi * 0.45) if v < 56.5 else 0.012 * math.sin(v * 1.1)
    lst = [(49, (200, -1.0, 0.9)), (55, (200, -0.6, 1.0)), (57, (200, 0.5, 1.3)), (58.2, (200, 6.0, 1.2))]
    return dict(loc=(x, y, z + bob), look=looks(v, lst), lens=22, roll=0.03 * math.sin(v * 0.8))
def cam_dawn(v):
    x, y = spath([(59, 291.3, 6.0), (61.5, 291.3, 6.0), (63.5, 291.6, 6.0), (64.5, 294.3, 6.0),
                  (66, 296.5, 7.5), (68, 298.5, 9.5), (70.6, 300.0, 10.8), (76, 301.2, 11.6)], v)
    z = spath([(59, 0.70, 0), (61.5, 1.60, 0), (63.5, 3.30, 0), (64.5, 4.55, 0), (66, 4.55, 0), (76, 4.52, 0)], v)[0]
    lst = [(59, (294.0, 6.9, 4.4)), (63.0, (294.0, 6.9, 4.5)), (65.0, (300.0, 4.0, 4.2)),
           (67.0, (294.3, 7.2, 4.4)), (69.8, (294.3, 7.2, 4.4)), (70.8, (303.2, 12.4, 4.35)), (73.0, (302.6, 12.2, 4.30))]
    return dict(loc=(x, y, z + 0.004 * math.sin(v * 1.2)), look=looks(v, lst), lens=22)
def cam_ny(v):
    lst = [(76, (400.15, 0.85, 1.28)), (77.6, (400.15, 0.85, 1.28)), (78.2, (400.0, 0.18, 0.95)),
           (79.4, (400.0, 0.18, 0.95)), (80.2, (400.15, 0.85, 1.30))]
    return dict(loc=(400 + 0.006 * math.sin(v * 0.9), -0.85, 1.16 + 0.004 * math.sin(v * 1.1)), look=looks(v, lst), lens=24)
def set_cam(v):
    c = {'deck3': cam_deck3, 'lower': cam_lower, 'sink': cam_sink, 'sea': cam_sea, 'dawn': cam_dawn, 'ny': cam_ny}[shot_of(v)](v)
    CAM.location = (c['loc'][0] + 0.006 * math.sin(NOWV[0] * 1.7 if NOWV[0] else 0), c['loc'][1] + 0.005 * math.sin((NOWV[0] or 0) * 1.3 + 1), c['loc'][2] + 0.004 * math.sin((NOWV[0] or 0) * 2.3 + 2)); CAM.rotation_euler = look_at(c['loc'], c['look'], c.get('roll', 0.0)); CAM.data.lens = c['lens']
    return c

# ================================================================== per-frame animation
def animate(v):
    shot = shot_of(v)
    def park(p): p.pose(v, 30, 3000, 0)
    bx, by, bz = boat_pos(v)
    # ---- Emma: boards the boat, rides it down and away; found again on the Carpathia; New York
    if shot == 'deck3':
        if v < 3.2:
            EPOS = (-3.55, 38.4, 0.0); EFACE = -0.675
            EMMA.pose(v, -3.55, 38.4, EFACE, carry=1.0, panic=0.15); _idle(EMMA, v)
        elif v < 5.5:
            ex, ey = emma_deck3(v); EPOS = (ex, ey, 0.87 * ss(3.6, 5.5, v))
            EFACE = sched(v, [(3.2, -0.675), (4.2, 1.5708)], 0.45, True)
            pose_move(EMMA, v, shot, ex, ey, _speed(emma_deck3, v), EFACE, arms_free=False, z=EPOS[2], carry=1.0)
        else:
            EPOS = (bx, by - 0.55, bz - 0.15); EFACE = 1.5708
            EMMA.pose(v, EPOS[0], EPOS[1], EFACE, sit=True, z=EPOS[2], carry=1.0, tilt=-0.12)
    elif shot == 'lower':
        EPOS = (bx, by - 0.55, bz - 0.15); EFACE = 1.5708
        EMMA.pose(v, EPOS[0], EPOS[1], EFACE, sit=True, z=EPOS[2], carry=1.0, tilt=-0.30)
    elif shot == 'dawn':
        ex, ey = emma_dawn(v); EPOS = (ex, ey, 3.0)
        EFACE = sched(v, [(59, -1.5708), (70.4, -1.5708), (71.2, -2.25)], 0.45, True)
        pose_move(EMMA, v, shot, ex, ey, _speed(emma_dawn, v), EFACE, z=3.0,
                  panic=0.3 * ss(70.6, 71.2, v) * (1 - ss(73.0, 74.0, v)))
    elif shot == 'ny':
        EPOS = (400.15, 0.85, 0.0); EFACE = 0.0
        EMMA.pose(v, 400.15, 0.85, 0.0, reach=0.55 * ss(77.5, 78.4, v) * (1 - ss(79.6, 80.4, v)), tilt=0.06); _idle(EMMA, v)
    else:
        EPOS = (30, 3000, 0.0); EFACE = 0.0; park(EMMA)
    EMMABLANKET.hide_render = shot not in ('dawn', 'ny')
    # ---- Howard: helps lift Emma, is barred with Thomas, watches her go, stays for the end
    if shot == 'deck3':
        hface = sched(v, [(0, 0.6), (6.0, 0.6), (7.0, -0.675), (12.6, -0.675), (13.4, 0.9)], 0.45, True)
        HOWARD.pose(v, -3.05, 37.1, hface, reach=0.7 * ss(3.4, 3.9, v) * (1 - ss(5.3, 5.8, v)),
                    reachL=0.7 * ss(3.4, 3.9, v) * (1 - ss(5.3, 5.8, v)), panic=0.1); _idle(HOWARD, v)
    elif shot == 'lower':
        HOWARD.pose(v, -3.35, 40.9, 1.5708, tilt=0.1); _idle(HOWARD, v)
    elif shot == 'sink':
        hx, hy = howard_sink(v)
        hface = sched(v, [(29, 3.10), (37.8, 3.10), (38.6, -1.05), (42.4, -1.05), (43.2, 3.10)], 0.5, True)
        pose_move(HOWARD, v, shot, hx, hy, _speed(howard_sink, v), hface, panic=0.25, tilt=0.10)
    else:
        park(HOWARD)
    # ---- Officer at the boat station: loads Emma, bars the men, then works the falls
    if shot == 'deck3':
        oface = sched(v, [(0, -0.464), (12.6, -0.464), (13.2, 0.644), (15.6, 0.644), (16.2, -0.291)], 0.45, True)
        OFFICER.pose(v, -3.35, 38.3, oface, reach=0.85 * ss(12.9, 13.4, v) * (1 - ss(15.6, 16.2, v)), tilt=-0.03); _idle(OFFICER, v)
    elif shot == 'lower':
        OFFICER.pose(v, -3.95, 39.9, -1.2, point=0.5 * ss(20.0, 20.5, v) * (1 - ss(22.0, 22.5, v))); _idle(OFFICER, v)
    else:
        park(OFFICER)
    # ---- Steward at the davits, working the falls while the boat goes down
    if shot in ('deck3', 'lower'):
        STEWARD.pose(v, -4.0, 36.1, 0.35, pipes=0.7, tilt=0.08); _idle(STEWARD, v)
    else:
        park(STEWARD)
    # ---- Carpathia: the crewman hauls Thomas up; the other crewman tends the survivors
    if shot == 'dawn':
        cface = sched(v, [(59, -1.5708), (66.8, -1.5708), (67.6, 2.55), (69.4, 2.55), (70.4, -1.5708)], 0.45, True)
        clk = -0.35 * math.sin((v - 69.6) * 6.0) if 69.6 < v < 70.6 else 0.0   # the unanswered question: a slow shake of the head
        CREWMAN.pose(v, 294.3, 7.2, cface, reach=0.8 * ss(61.3, 61.8, v) * (1 - ss(64.3, 64.8, v)), look=clk, tilt=0.05); _idle(CREWMAN, v)
        CREW.pose(v, 297.5, 11.5, -0.8, reach=0.3); _idle(CREW, v)
        for _i, _p in enumerate(SVS):
            _sx, _sy = _svspots[_i]
            _p.pose(v, _sx, _sy, -1.5708 + 0.4 * math.sin(_i * 2.1), z=3.0, panic=0.12); _idle(_p, v)
    else:
        park(CREWMAN); park(CREW)
        for _p in SVS: park(_p)
    # ---- the men of Collapsible B: standing and sitting the night out on the hull
    if shot == 'sea':
        for _i, _p in enumerate(SEAMEN):
            _sx, _sy, _sit = SEAPOS[_i]
            if _sit:
                _p.pose(v, _sx, _sy, SEAFACE[_i], sit=True, z=0.52, tilt=0.08)
            else:
                _p.pose(v, _sx, _sy, SEAFACE[_i], z=0.52, tilt=0.05)
            _idle(_p, v)
    else:
        for _p in SEAMEN: park(_p)
    # ---- background people on the Titanic's deck: waiting, then surging aft as the stern rises
    if shot in ('deck3', 'lower'):
        BGD1.pose(v, -1.2, 44.5, yaw_to(-0.5, -1)); _idle(BGD1, v)
        BGD2.pose(v, -3.1, 43.5, yaw_to(-0.3, -1)); _idle(BGD2, v)
        BGC.pose(v, 0.8, 38.9, yaw_to(-1, 0.1)); _idle(BGC, v)
        BGS1.pose(v, 2.6, 41.5, yaw_to(-0.6, -1)); _idle(BGS1, v)
        BGS2.pose(v, -0.4, 36.6, yaw_to(-1, 0.3)); _idle(BGS2, v)
    elif shot == 'sink':
        for _p, _fn in ((BGD1, bgd1_sink), (BGD2, bgd2_sink), (BGC, bgc_sink), (BGS1, bgs1_sink), (BGS2, bgs2_sink)):
            _x, _y = _fn(v)
            pose_move(_p, v, shot, _x, _y, _speed(_fn, v), 3.10, panic=0.45, tilt=0.12)
    else:
        park(BGD1); park(BGD2); park(BGC); park(BGS1); park(BGS2)
    _hands(v, shot)
    bpy.context.view_layer.update()
    # ---- the boat rides its falls down, then rows away into the dark
    BOAT3.location = (bx, by, bz)
    BOAT3.rotation_euler = (0.02 * math.sin(v * 0.9), 0.012 * math.sin(v * 0.7 + 1), 0.0)
    if v < 27.2:
        _top = 2.92; _bot = bz + 0.25; _len = max(0.05, _top - _bot)
        for _f, _fy in ((FALL1, 36.5), (FALL2, 39.5)):
            _f.location = (-4.95, _fy, (_top + _bot) / 2); _f.scale = (0.012, 0.012, _len)
    else:
        for _f in (FALL1, FALL2):
            _f.location = (-4.95, 38.0, -5.0); _f.scale = (0.012, 0.012, 0.001)
    # ---- the coat follows Emma: her hand, then her lap in the boat, her arm at dawn, her chair in New York
    hw = EMMA.hand.matrix_world.translation + Vector((0, -0.03, -0.05))
    if shot == 'deck3' and v < 5.5:
        COAT.location = hw; COAT.rotation_euler = (0.3, 0, 0)
    elif shot in ('deck3', 'lower'):
        COAT.location = (bx - 0.1, by - 0.15, bz + 0.38); COAT.rotation_euler = (0.15, 0, 0.1)
    elif shot == 'dawn':
        COAT.location = hw; COAT.rotation_euler = (0.3, 0, 0)
    elif shot == 'ny':
        COAT.location = (400.1, 1.13, 1.02); COAT.rotation_euler = (0.1, 0, 0)
    else:
        COAT.location = (30, 3000, 0.5); COAT.rotation_euler = (0, 0, 0)
    # ---- the locket: at her chest, in her fist on the Carpathia, pressed back into Thomas's palm in New York
    if shot in ('deck3', 'lower'):
        _lz = EPOS[2] + (0.60 if v >= 5.5 or shot == 'lower' else 1.06)
        LOCKET2.location = (EPOS[0] + 0.17 * math.sin(EFACE), EPOS[1] - 0.17 * math.cos(EFACE), _lz)
        LOCKET2.rotation_euler = (0.15, 0, 0)
    elif shot == 'dawn':
        LOCKET2.location = hw; LOCKET2.rotation_euler = (0.15, 0, 0)
    elif shot == 'ny':
        if v < 77.5:
            LOCKET2.location = (EPOS[0] + 0.17 * math.sin(EFACE), EPOS[1] - 0.17 * math.cos(EFACE), EPOS[2] + 1.06)
        else:
            _palm = bpy.data.objects['armLpalm'].matrix_world.translation + Vector((0, 0, 0.03))
            _src = (EPOS[0] + 0.17 * math.sin(EFACE), EPOS[1] - 0.17 * math.cos(EFACE), EPOS[2] + 1.06)
            LOCKET2.location = Vector(_src).lerp(_palm, ss(77.5, 79.0, v))
        LOCKET2.rotation_euler = (0.15, 0, 0)
    else:
        LOCKET2.location = (30, 3000, 0.5)
    # ---- the sea rising up the ship's side as the bow goes down (SINK); parked otherwise
    if shot == 'sink':
        _wz = L(-0.62, 0.38, ss(36.0, 47.0, v))
        WTR_DECK.location = (-5.8, 44, _wz); WTR_DECK.scale = (1, 1, 1)
    else:
        WTR_DECK.location = (-5.8, 44, -0.62)
    # ---- light by shot; the ship's lights flicker and die at story 45-46.5
    if ENGINE != 'WORKBENCH':
        _deck_on = shot in ('deck3', 'lower') or (shot == 'sink' and v < 46.5)
        _fl = 1.0
        if shot == 'sink' and 45.0 <= v < 46.5: _fl = 0.25 + 0.75 * abs(math.sin(v * 47.0))
        for _o, _base in DECKL: _o.data.energy = _base * _fl if _deck_on else 0.0
        for _g in LAMPPOSTS: _g.hide_render = not _deck_on
        SEAL[0].data.energy = 13.0 if shot == 'sea' else 0.0
        DAWNL[0].data.energy = 60.0 if shot == 'dawn' else 0.0
        for _o in NYLS: _o.data.energy = (34.0 if _o.data.type == 'POINT' else 30.0) if shot == 'ny' else 0.0
        BGN[0].inputs[1].default_value = 0.55 if shot == 'dawn' else (0.34 if shot == 'ny' else 0.30)
        SUNL[0].data.energy = 0.85 if shot == 'dawn' else 0.22
        for _s in STARS: _s.hide_render = shot in ('dawn', 'ny')

def _hands(v, shot):
    def offR(): place_arm(ARM_R, FING_R, False, (0, 0, 0), (0, 0, 0))
    def offL(): place_arm(ARM_L, FING_L, False, (0, 0, 0), (0, 0, 0))
    if shot is None: offR(); offL(); return
    # the POV hands are ALWAYS in frame (Part 2 fix): resting low in the frame
    # corners with a gentle handheld sway; the beats below override per side.
    sway_y = 0.005 * math.sin(v * 1.9); sway_x = 0.003 * math.sin(v * 1.3 + 1)
    def restR(): place_arm(ARM_R, FING_R, True, (0.18 + sway_x, -0.44 + sway_y, -0.40), (0.25, 0, 0.06), curl=0.3)
    def restL(): place_arm(ARM_L, FING_L, True, (-0.18 - sway_x, -0.44 + sway_y, -0.40), (0.25, 0, -0.06), curl=0.3)
    restR(); restL()
    if shot == 'deck3':
        if 2.8 < v < 5.9:      # both hands up, lifting her into the boat
            place_arm(ARM_R, FING_R, True, (0.17, -0.36, -0.46), (0.5, 0, 0.1), curl=0.35)
            place_arm(ARM_L, FING_L, True, (-0.17, -0.36, -0.46), (0.5, 0, -0.1), curl=0.35)
        elif 9.6 < v < 12.2:   # the promise: right hand reached out to her
            place_arm(ARM_R, FING_R, True, (0.15, -0.38, -0.45), (0.45, 0, 0.1), curl=0.15)
        elif 12.8 < v < 15.4:  # barred: both hands up, placating the officer
            place_arm(ARM_R, FING_R, True, (0.15, -0.38, -0.42), (0.55, 0, 0.12), curl=0.05)
            place_arm(ARM_L, FING_L, True, (-0.15, -0.38, -0.42), (0.55, 0, -0.12), curl=0.05)
    elif shot == 'lower':
        # both hands gripping the rail the whole way down
        place_arm(ARM_R, FING_R, True, (0.30, -0.30, -0.42), (0.15, 0, -0.35), curl=0.75)
        place_arm(ARM_L, FING_L, True, (-0.30, -0.30, -0.42), (0.15, 0, 0.35), curl=0.75)
        if 18.2 < v < 20.6:    # calling down to her: right hand cupped, pointing her out
            place_arm(ARM_R, FING_R, True, (0.22, -0.42, -0.40), (0.75, 0, 0.15), curl=0.1)
    elif shot == 'sink':
        if v < 44.0:           # right hand locked on the rail as the deck tilts
            place_arm(ARM_R, FING_R, True, (0.34, -0.05, -0.36), (0.3, 0, -0.5), curl=0.8)
        elif v < 46.8:         # both hands up, bracing for what's coming
            place_arm(ARM_R, FING_R, True, (0.16, -0.36, -0.44), (0.5, 0, 0.1), curl=0.3)
            place_arm(ARM_L, FING_L, True, (-0.16, -0.36, -0.44), (0.5, 0, -0.1), curl=0.3)
        else:                  # the plunge: arms thrown up
            place_arm(ARM_R, FING_R, True, (0.20, -0.22, -0.42), (0.9, 0, 0.2), curl=0.2)
            place_arm(ARM_L, FING_L, True, (-0.20, -0.22, -0.42), (0.9, 0, -0.2), curl=0.2)
    elif shot == 'sea':
        if 49.5 < v < 55.2:    # swimming: alternate strokes
            if math.sin(v * 2 * math.pi * 0.55) > 0:
                place_arm(ARM_R, FING_R, True, (0.20, -0.28, -0.36), (0.95, 0, 0.2), curl=0.25)
            else:
                place_arm(ARM_L, FING_L, True, (-0.20, -0.28, -0.36), (0.95, 0, -0.2), curl=0.25)
        elif 55.2 < v < 57.6:  # hauling himself up onto the hull: both hands gripping its edge
            place_arm(ARM_R, FING_R, True, (0.22, -0.26, -0.32), (0.7, 0, 0.1), curl=0.85)
            place_arm(ARM_L, FING_L, True, (-0.22, -0.26, -0.32), (0.7, 0, -0.1), curl=0.85)
        else:                  # aboard: hands low, shaking with cold
            place_arm(ARM_R, FING_R, True, (0.18, -0.44, -0.40), (0.25, 0, 0.06), curl=0.55)
            place_arm(ARM_L, FING_L, True, (-0.18, -0.44, -0.40), (0.25, 0, -0.06), curl=0.55)
    elif shot == 'dawn':
        if 61.5 < v < 64.5:    # up the ladder: alternate rung grabs
            if math.sin(v * 2 * math.pi * 0.8) > 0:
                place_arm(ARM_R, FING_R, True, (0.20, -0.26, -0.38), (1.0, 0, 0.15), curl=0.7)
            else:
                place_arm(ARM_L, FING_L, True, (-0.20, -0.26, -0.38), (1.0, 0, -0.15), curl=0.7)
        elif 67.0 < v < 69.6:  # asking after Howard: left hand half-raised
            place_arm(ARM_L, FING_L, True, (-0.16, -0.35, -0.45), (0.4, 0, -0.1), curl=0.2)
        elif 72.4 < v < 74.6:  # the reunion: both hands up toward her
            place_arm(ARM_R, FING_R, True, (0.16, -0.36, -0.44), (0.5, 0, 0.1), curl=0.2)
            place_arm(ARM_L, FING_L, True, (-0.16, -0.36, -0.44), (0.5, 0, -0.1), curl=0.2)
    elif shot == 'ny':
        if v > 76.8:           # left hand open on the table, palm up, waiting for the locket
            _curl = 0.1 if v < 79.2 else 0.8
            place_arm(ARM_L, FING_L, True, (-0.17, -0.44, -0.62), (-0.35, 0, -0.05), curl=_curl)

# ================================================================== collision check (spom pattern, as Part 2)
_BVH = None
def bvh():
    global _BVH
    if _BVH is None:
        dg = bpy.context.evaluated_depsgraph_get(); verts = []; polys = []
        for o in STATIC:
            if o.type != 'MESH' or o.hide_render: continue
            if o.dimensions.length > 3000: continue
            oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = o.matrix_world; off = len(verts)
            verts += [mw @ vv.co for vv in me.vertices]; polys += [[off + i for i in p.vertices] for p in me.polygons]
            oe.to_mesh_clear()
        _BVH = BVHTree.FromPolygons(verts, polys)
    return _BVH
def check(frames):
    bad = []; prev = None; prevshot = None
    for f in frames:
        NOWV[0] = f / FPS; v = W(NOWV[0]); sh = shot_of(v)
        if not sh: prev = None; continue
        animate(v); set_cam(v); bpy.context.view_layer.update()
        p = CAM.matrix_world.translation.copy(); tr = bvh()
        hit = tr.find_nearest(p)
        if hit[0] is not None and hit[3] < 0.12: bad.append((f, sh, 'near', round(hit[3], 3)))
        if prev is not None and prevshot == sh:
            d = p - prev
            if d.length > 1e-4:
                h = tr.ray_cast(prev, d.normalized(), d.length)
                if h[0] is not None: bad.append((f, sh, 'cross', round(h[3], 3)))
        for per in CHARS:
            for part in (per.head, per.torso, per.hip):
                hw = part.matrix_world.translation
                if (hw - p).length < 0.30: bad.append((f, sh, 'body:' + per.name, round((hw - p).length, 2)))
        prev = p.copy(); prevshot = sh
    return bad

# ================================================================== main (spom contract)
if __name__ == '__main__' and not os.environ.get('NORUN'):
    out = ARGS[0] if ARGS else '/tmp/ftit3/'
    a = int(ARGS[1]) if len(ARGS) > 1 else 0; b = int(ARGS[2]) if len(ARGS) > 2 else int(Winv(NY[1]) * FPS + 0.5)
    step = int(ARGS[3]) if len(ARGS) > 3 else 1
    os.makedirs(out, exist_ok=True)
    if os.environ.get('MP4'):
        _last = [None]
        def _h(scene, *args):
            NOWV[0] = scene.frame_current / FPS; v = W(NOWV[0])
            if shot_of(v): animate(v); set_cam(v); _last[0] = v
            elif _last[0] is not None: animate(_last[0]); set_cam(_last[0])
            else: animate(0.0); set_cam(0.0)
        bpy.app.handlers.frame_change_pre.append(_h)
        S.frame_start, S.frame_end = a, b - 1; S.render.fps = FPS
        try: S.render.image_settings.media_type = 'VIDEO'
        except Exception: pass
        S.render.image_settings.file_format = 'FFMPEG'; S.render.ffmpeg.format = 'MPEG4'; S.render.ffmpeg.codec = 'H264'
        S.render.ffmpeg.constant_rate_factor = 'HIGH'; S.render.ffmpeg.ffmpeg_preset = 'GOOD'
        S.render.filepath = os.path.join(out, os.environ['MP4'])
        print('RENDERING', a, b, ENGINE, RES, flush=True)
        bpy.ops.render.render(animation=True)
        open(os.path.join(out, os.environ['MP4'] + '.done'), 'w').write('ok')
        sys.exit(0)
    frames = [f for f in range(a, b, step) if shot_of(W(f / FPS))]
    if os.environ.get('CHECK'):
        bad = check(frames)
        print('COLLISION_CHECK', len(frames), 'frames', len(bad), 'problems')
        import collections
        print('BYKIND', collections.Counter((x[1], x[2].split(':')[0]) for x in bad))
        for x in bad[:150]: print('BAD', x)
        sys.exit(0)
    import time
    for f in frames:
        fp = os.path.join(out, 'f_%05d.png' % f)
        if os.path.exists(fp): continue
        t0 = time.time(); NOWV[0] = f / FPS; v = W(NOWV[0])
        animate(v); set_cam(v)
        S.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        print('FRAME', f, round(time.time() - t0, 2), flush=True)
