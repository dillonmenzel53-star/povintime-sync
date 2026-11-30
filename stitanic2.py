"""POV Titanic — Part 2. Thomas Ward (POV, 23) goes back down for Emma (16), second class, E-deck.
Usage: blender -b --factory-startup -P stitanic2.py -- OUTDIR START END [STEP]
  env ENGINE=EEVEE (GPU) | WORKBENCH, RES=1080x1920, CHECK=1 (collision check), MP4=name (video render)
PACING WARP (updated pipeline): frames are OUTPUT time, tn = frame / 30; the animation and
camera keyframes below are STORY time, v = W(tn) via ptit2warp.json (loaded over pombase's
PART-based warp below — never inherit Pompeii's pp1warp.json from the shared folder).
Story 0..70 s plays out in 63.2625 output seconds, so the render is frames 0..1898;
the vote card (story 70..78) is compositor work, and the compositor's raw-frame offset F0 = 0.
Part 2 follows Part 1's vote: Thomas went BACK DOWN for Emma. Scenes: Emma's cabin (the
Part 1 corridor-end cabin set), Scotland Road again — now knee-deep, with the FIXED water
system (advancing front edge, dark rough sheet, never mirror-gloss, never vanishes) — a new
second-class staircase set, and the Part 1 boat deck, now crowded, with a boat swung out.
Dialogue timings / speakers come from ptit2lines.json (same folder, OUTPUT time); if a line
has no mouth envelope yet, a synthetic one is generated below so talk() works before the
audio pass. NOWV[0] is set to the output time before every animate()/set_cam() call so
talk(), speak_w() gestures and the handheld sway all run on the output clock.
FIX PASS (2026-11-30, Dillon's notes on Part 1): (a) POV hands always in frame —
a resting pose under the gesture beats in _hands(); (b) character paths run
constant-speed (lpath) with a distance-locked gait (pose_move/_gait) — no more
gliding on straight legs; (c) standing characters get idle sway/glances (_idle).
Story, dialogue, warp, facts, sets and the water system are untouched.
WATER FIX 2 (2026-11-30, Dillon's note on the Part 2 raw): the road sheet read
as dry floor — '#1a2f42' at rough 0.35 was too dark to see around the walkers'
legs, so the flood seemed to fill, then vanish to feet level. The sheet is now
a lighter, glossier blue ('#2b5a80', rough 0.18) at full corridor width, starts
over the ankle (0.20) and rises monotonically to the knee (0.46) across the
road shot on the same single smoothstep — it cannot drop or reset between
shots. Front-edge advance and every other system unchanged.
"""
import os, json
_here = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_here, 'pombase.py')).read())
HERE = _here

# ---- Titanic Part 2 dialogue (overrides the Pompeii lines pombase loaded); synth mouth envelopes if absent
_tit = os.path.join(_here, 'ptit2lines.json')
if os.path.exists(_tit):
    LINES = json.load(open(_tit))
    import random as _rnd
    for _l in LINES:
        if not _l.get('env'):
            _r = _rnd.Random(_l['key']); _n = int(_l['dur'] * 30) + 2
            _l['env'] = [round(max(0.02, min(1.0, (0.35 + 0.65 * abs(math.sin(i * 0.85 + _r.uniform(0, 3)))) * min(1.0, i / 3.0, (_n - i) / 3.0))), 3)
                         for i in range(_n)]

# ---- Titanic Part 2 pacing warp (same override pattern as LINES): pombase loaded its warp
# from 'pp%dwarp.json' % PART, and the shared PC folder holds POMPEII's pp1warp.json —
# inheriting it would silently warp Titanic to Pompeii's pacing. W()/Winv() read the global
# WARP at call time, so rebinding it here (identity if the file is absent) is the whole fix.
_twf = os.path.join(_here, 'ptit2warp.json')
WARP = json.load(open(_twf)) if os.path.exists(_twf) else [[0.0, 0.0], [1000.0, 1000.0]]

# ---- night: pombase builds a day sky + sun for the GPU engines; Part 2 is deep night.
if ENGINE != 'WORKBENCH':
    for _n in W0.node_tree.nodes:
        if _n.type == 'TEX_SKY':
            try: _n.sun_elevation = math.radians(-2.0)   # sun below the horizon -> night sky
            except Exception: pass
    W0.node_tree.nodes['Background'].inputs[1].default_value = 0.30
    _sunl = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN'][0]
    _sunl.data.energy = 0.22; _sunl.data.color = (0.62, 0.72, 0.95)

# ================================================================== shots
CAB2, SCOT2, STAIR, DECK2 = (0.0, 14.0), (14.0, 36.0), (36.0, 52.0), (52.0, 70.0)
SHOTS = [(CAB2[0], CAB2[1], 'cab2'), (SCOT2[0], SCOT2[1], 'scot2'), (STAIR[0], STAIR[1], 'stair'),
         (DECK2[0], DECK2[1], 'deck2')]
def shot_of(v):
    for a, b, n in SHOTS:
        if a <= v < b: return n
    return None

# ================================================================== helpers (spom idiom, as Part 1)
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

# ================================================================== SET A: E-deck corridor + Emma's cabin (Part 1 scene-3 set, verbatim)
# corridor along Y: inner faces x 29.15 / 30.85, floor top z=0, ceiling underside 2.5, end wall y=8.5
tb('kfloor', (2.1, 17.15, 0.3), (30, -0.075, -0.15), '#5e5148', 'pom_floor.png', 1.2)
tb('kceil', (2.1, 17.3, 0.25), (30, 0, 2.625), *WHITE)
tb('kwallW', (0.2, 17.3, 2.5), (29.05, 0, 1.25), *OCHRE)
tb('kwallE', (0.2, 17.3, 2.5), (30.95, 0, 1.25), *OCHRE)
for sx in (-1, 1):
    tb('kdado', (0.03, 17.2, 0.95), (30 + sx * 0.835, 0, 0.475), '#5e4230', rough=0.7)
    for k in range(6):   # cabin doors along both sides
        dy = -6.9 + k * 2.85
        if sx > 0 and abs(dy - 1.8) < 0.8: continue
        box('kdoor', (0.04, 0.92, 2.05), (30 + sx * 0.83, dy, 1.02), '#5a3a22', rough=0.7)
        box('kdoorf', (0.03, 1.04, 0.07), (30 + sx * 0.845, dy, 2.08), '#4a3220')
        sphere('kknob', (0.03, 0.03, 0.03), (30 + sx * 0.80, dy + 0.34, 1.02), '#c8a050', metal=0.7, rough=0.3)
for k in range(5):   # ceiling lamp globes
    sphere('klamp', (0.09, 0.09, 0.07), (30, -6.4 + k * 3.4, 2.44), '#ffd9a0', seg=10, ring=6, emit=2.2, dyn=True)
# end wall with Emma's cabin doorway (gap x 29.5..30.5, door head z 2.1)
tb('kendW', (0.6, 0.2, 2.5), (29.2, 8.5, 1.25), *OCHRE)
tb('kendE', (0.6, 0.2, 2.5), (30.8, 8.5, 1.25), *OCHRE)
tb('kendL', (1.0, 0.2, 0.4), (30.0, 8.5, 2.3), *OCHRE)
# Emma's cabin behind the end wall (x 28.5..31.5, y 8.5..11.9)
tb('efloor', (3.2, 3.6, 0.3), (30, 10.2, -0.15), *WOOD)
tb('eceil', (3.2, 3.6, 0.25), (30, 10.2, 2.625), *WHITE)
tb('ewallW', (0.2, 3.6, 2.5), (28.5, 10.2, 1.25), *CREAM)
tb('ewallE', (0.2, 3.6, 2.5), (31.5, 10.2, 1.25), *CREAM)
tb('ewallN', (3.2, 0.2, 2.5), (30, 11.9, 1.25), *CREAM)
box('eberthfr', (1.7, 0.8, 0.56), (29.9, 11.35, 0.28), '#5a3a22', rough=0.8)
box('eberthmt', (1.66, 0.76, 0.08), (29.9, 11.35, 0.60), '#ddd5c2', rough=0.95)
box('eberthbl', (1.6, 0.7, 0.05), (29.9, 11.38, 0.66), '#7a4a56', rough=1.0)
box('eberthpw', (0.5, 0.3, 0.1), (29.45, 11.45, 0.68), '#efe9dc', rough=0.95)
box('etrunk', (0.8, 0.42, 0.4), (30.9, 9.2, 0.2), '#4a3626', rough=0.8, bevel=0.02)
sphere('ehook', (0.02, 0.02, 0.02), (31.38, 10.15, 1.62), '#c8a050', metal=0.7, rough=0.3)
cyl('eport', 0.26, 0.05, (31.51, 10.6, 1.62), '#8a6a34', rot=(0, math.pi / 2, 0), verts=18, metal=0.6, rough=0.35)
cyl('eportg', 0.21, 0.055, (31.51, 10.6, 1.62), '#aebfca', rot=(0, math.pi / 2, 0), verts=18, emit=0.3, rough=0.2)
# the door itself: a real object on a hinge empty at (29.5, 8.5), swings INTO the cabin
DOORH = empty('doorH', (29.5, 8.5, 0))
box('edoor', (0.98, 0.05, 2.08), (0.49, 0, 1.04), '#5a3a22', DOORH, rough=0.7, static=False)
sphere('edknob', (0.032, 0.032, 0.032), (0.88, -0.06, 1.02), '#c8a050', DOORH, metal=0.7, rough=0.3, static=False)
# Part 2: the seep under Emma's cabin door (dynamic, grows in animate) + the corridor puddle
WTR_D = box('wtrD', (0.92, 1.0, 0.012), (30.0, 9.05, 0.003), '#1a2f42', rough=0.35, dyn=True, static=False)
WTR_C = box('wtrC', (1.6, 2.2, 0.015), (30, 7.3, 0.004), '#263f50', rough=0.35, dyn=True, static=False)

# ================================================================== SET B: Scotland Road (Part 1 scene-4 set, verbatim), stairwell at the north end
tb('sfloor', (3.4, 44, 0.3), (60, -2, -0.15), '#7c766c', 'pom_tuff.png', 2.4)
tb('sceil', (3.4, 48.5, 0.25), (60, 0.25, 3.025), '#4c4c4c', rough=0.9)
tb('swallW', (0.3, 48.5, 2.9), (58.35, 0.25, 1.45), '#cfd4d2', 'pom_plaster_white.png', 2.6)
tb('swallE', (0.3, 48.5, 2.9), (61.65, 0.25, 1.45), '#cfd4d2', 'pom_plaster_white.png', 2.6)
tb('sendN', (3.4, 0.3, 2.9), (60, 24.65, 1.45), '#ffffff', 'pom_brick.png', 1.6)
tb('sendS', (3.4, 0.3, 2.9), (60, -24.15, 1.45), '#ffffff', 'pom_brick.png', 1.6)
for sx in (-1, 1):   # steam/water pipes running the length of the alley
    cyl('spipe', 0.06, 46, (60 + sx * 1.38, 0, 2.32), '#6a7076', rot=(math.pi / 2, 0, 0), verts=10, metal=0.5, rough=0.45)
    cyl('spipe', 0.045, 46, (60 + sx * 1.40, 0, 1.12), '#7a6a4a', rot=(math.pi / 2, 0, 0), verts=10, metal=0.4, rough=0.5)
    for k in range(6):
        box('spipebr', (0.1, 0.08, 0.3), (60 + sx * 1.42, -20 + k * 8, 2.32), '#565c62')
        if k % 2 == 0: cyl('svalve', 0.11, 0.03, (60 + sx * 1.30, -16 + k * 8, 1.12), '#8a3a2a', rot=(0, 0, math.pi / 2), verts=12, metal=0.4, rough=0.5)
    for k in range(7):   # cabin/crew doors
        dy = -21 + k * 6.5
        box('sdoor', (0.04, 0.95, 2.05), (60 + sx * 1.485, dy, 1.02), '#4e4238', rough=0.8)
        sphere('sknob', (0.028, 0.028, 0.028), (60 + sx * 1.455, dy + 0.35, 1.02), '#8a8f96', metal=0.6, rough=0.4)
for k in range(7):   # ceiling lamps, cooler light than the passenger decks
    sphere('slamp', (0.10, 0.10, 0.07), (60, -21 + k * 7, 2.86), '#e8f0f4', seg=10, ring=6, emit=2.0, dyn=True)
# stairwell at the north end: floor stops at y=20, steps descend to a lower landing (z=-1.3)
tb('sland', (3.4, 4.8, 0.3), (60, 22.4, -1.45), '#6a655c', 'pom_tuff.png', 2.0)
for i in range(7):
    box('sstep', (3.0, 0.64, 0.19), (60, 20.32 + i * 0.64, -0.095 - 0.19 * i), '#5c5852', rough=0.9)
box('srail', (0.05, 4.6, 0.05), (58.62, 22.3, 0.55), '#565c62', rot=(0.32, 0, 0), metal=0.5, rough=0.4)
for k in range(3): cyl('srailp', 0.03, 1.0, (58.62, 20.6 + k * 1.7, -0.3 + k * 0.31), '#565c62', verts=8, metal=0.5, rough=0.4)

# ---- the FIXED water system: sheet whose front edge ADVANCES and whose depth CLIMBS.
# WATER FIX 2: lighter, glossier blue at FULL corridor width (3.1 tucks the sides into the
# walls, inner faces at x 58.5/61.5) so the surface catches the ceiling lamps and reads as
# water around the walkers' legs for the whole road sequence — the old '#1a2f42' / rough
# 0.35 sheet was too dark to see and the floor read as dry tile.
WTR_S = box('wtrS', (3.1, 1.0, 0.02), (60, 17, 0.005), '#2b5a80', rough=0.18, dyn=True, static=False)
WTR_T = box('wtrT', (0.35, 1.0, 0.008), (59.2, 17, 0.004), '#2a4a5e', rough=0.35, dyn=True, static=False)
WTR_P = box('wtrP', (2.9, 4.4, 0.02), (60, 22.3, -0.05), '#2b5a80', rough=0.18, dyn=True, static=False)

# ================================================================== SET C: the second-class staircase (NEW, centre x=90)
# bottom hall floor z=0 (y -2.2..4.2), one straight flight y 4..14 rising to z=2.9, top landing (y 14..20.6)
def stepz(y):
    """floor height of the staircase at hall-y: landings 0 / 2.9, step tops between"""
    if y < 4.0: return 0.0
    if y >= 14.0: return 2.9
    return 0.29 * (int(y - 4.0) + 1)
tb('tfloor', (5.4, 6.4, 0.3), (90, 1.0, -0.15), '#5e5148', 'pom_floor.png', 1.6)
tb('tland', (5.4, 6.6, 0.3), (90, 17.3, 2.75), '#5e5148', 'pom_floor.png', 1.6)
for i in range(10):
    box('tstep', (3.4, 1.04, 0.29), (90, 4.5 + i * 1.0, 0.145 + i * 0.29), '#6a5a48', rough=0.85)
tb('twallW', (0.3, 23.0, 6.4), (87.75, 9.2, 3.2), *CREAM)
tb('twallE', (0.3, 23.0, 6.4), (92.25, 9.2, 3.2), *CREAM)
tb('tendS', (5.4, 0.3, 6.4), (90, -2.35, 3.2), *CREAM)
tb('tendN', (5.4, 0.3, 6.4), (90, 20.75, 3.2), *CREAM)
tb('tceil', (5.4, 23.0, 0.25), (90, 9.2, 6.5), *WHITE)
box('tdoorS', (1.1, 0.06, 2.2), (89.2, -2.18, 1.1), '#5a3a22', rough=0.7)          # door back toward Scotland Road
box('tdoorSf', (1.24, 0.05, 0.08), (89.2, -2.19, 2.24), '#4a3220')
box('tdoorN', (1.1, 0.06, 2.2), (90.8, 20.58, 4.0), '#5a3a22', rough=0.7)          # door at the top landing
box('tdoorNf', (1.24, 0.05, 0.08), (90.8, 20.59, 5.14), '#4a3220')
box('ttransom', (1.1, 0.05, 0.35), (90.8, 20.57, 5.32), '#ffca7a', emit=1.6, rough=0.3)   # warm light over the top door
for sx in (-1, 1):   # dado strips on the two landings
    tb('tdado', (0.03, 5.9, 0.95), (90 + sx * 2.535, 1.0, 0.475), '#5e4230', rough=0.7)
    tb('tdado', (0.03, 6.2, 0.95), (90 + sx * 2.535, 17.3, 3.375), '#5e4230', rough=0.7)
for sx in (-1, 1):   # handrails: sloped rails + newels + balusters following the flight
    rx = 90 + sx * 1.38
    box('trail', (0.07, 10.6, 0.07), (rx, 9.0, 2.42), '#6b4a2c', rot=(0.282, 0, 0), rough=0.6)
    sphere('tnewel', (0.07, 0.07, 0.07), (rx, 3.9, 1.02), '#6b4a2c', seg=10, ring=6, rough=0.6)
    sphere('tnewel', (0.07, 0.07, 0.07), (rx, 14.1, 3.97), '#6b4a2c', seg=10, ring=6, rough=0.6)
    for by in (5.0, 7.0, 9.0, 11.0, 13.0):
        cyl('tbal', 0.022, 0.95, (rx, by, stepz(by) + 0.48), '#5a4632', verts=8, rough=0.6)
box('tpic', (0.04, 0.7, 0.9), (87.93, 7.0, 2.6), '#4a3a2a', rough=0.6)            # framed pictures on the well walls
box('tpic', (0.04, 0.7, 0.9), (92.07, 11.0, 3.9), '#4a3a2a', rough=0.6)
box('tpicg', (0.03, 0.58, 0.78), (87.945, 7.0, 2.6), '#7a6a4a', rough=0.4)
box('tpicg', (0.03, 0.58, 0.78), (92.055, 11.0, 3.9), '#7a6a4a', rough=0.4)
for lx, ly, lz in ((88.0, 2.0, 3.1), (92.0, 8.0, 4.3), (88.0, 14.5, 5.2)):        # wall lamp globes up the well
    sphere('tlamp', (0.09, 0.09, 0.07), (lx, ly, lz), '#ffd9a0', seg=10, ring=6, emit=2.2, dyn=True)

# ================================================================== SET D: boat deck at night (Part 1 scene-2 set, verbatim) + a boat swung out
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
# Part 2: the boat at the rail station, swung OUT over the side on its davits, falls taut
box('boatout', (0.95, 3.1, 0.5), (-4.95, 38.0, 1.02), '#e8e4da', rough=0.5)
box('boatoutin', (0.75, 2.9, 0.1), (-4.95, 38.0, 1.30), '#5a4632', rough=0.8)
for sy in (-1, 1):
    cyl('odavit', 0.05, 2.9, (-4.32, 38.0 + sy * 1.65, 1.45), '#3f454e', verts=8, metal=0.5, rough=0.4)
    cyl('odavitarm', 0.04, 1.15, (-4.62, 38.0 + sy * 1.65, 2.95), '#3f454e', rot=(0, -0.7, 0), verts=8, metal=0.5, rough=0.4)
    cyl('ofall', 0.012, 1.75, (-4.95, 38.0 + sy * 1.5, 2.05), '#9a8a6a', verts=6, rough=0.9)
box('crate', (0.7, 0.7, 0.7), (2.8, 36.5, 0.35), '#5a4632', rough=0.85)

# ================================================================== people (Part 1 cast + the OFFICER)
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
CHARS = [EMMA, HOWARD, STEWARD, OFFICER, CREW, BGD1, BGD2, BGC, BGS1, BGS2]
# Emma's coat, on its hook in her cabin until she takes it down (then it rides in her hand)
COAT = box('coat', (0.34, 0.09, 0.62), (31.30, 10.15, 1.28), '#5a2e35', rough=1.0, dyn=True, static=False, bevel=0.03)
# her mother's brass locket: starts on her berth, is picked up, then worn at her chest
LOCKET2 = empty('locket2', (29.62, 11.30, 0.72))
cyl('locket2d', 0.021, 0.007, (0, 0, 0), '#c8a050', LOCKET2, rot=(math.pi / 2, 0, 0), verts=14, metal=0.8, rough=0.25, static=False)
sphere('locket2g', (0.008, 0.004, 0.008), (0, -0.005, 0.012), '#7a2a3a', LOCKET2, seg=8, ring=5, static=False)
cyl('locket2ch', 0.0016, 0.16, (0, 0, 0.09), '#a8883e', LOCKET2, verts=6, metal=0.8, rough=0.3, static=False)

# ================================================================== POV arms: jacket sleeves, skin hands (spom pov_arm pattern, as Part 1)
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

# ---- lights for the GPU engines (Part 1's LIFTED values; cabin set of Part 1 scene 1 is not rebuilt)
CORRL = []
if ENGINE != 'WORKBENCH':
    def area(loc, size, power, col=(1.0, 0.94, 0.84), rot=(0, 0, 0)):
        bpy.ops.object.light_add(type='AREA', location=loc, rotation=rot); o = bpy.context.object
        o.data.size = size; o.data.energy = power; o.data.color = col; return o
    def point(loc, power, col=(1.0, 0.85, 0.6)):
        bpy.ops.object.light_add(type='POINT', location=loc); o = bpy.context.object
        o.data.energy = power; o.data.color = col; o.data.shadow_soft_size = 0.25; return o
    for ly in (35.0, 53.0): point((-3.85, ly, 2.55), 120, (1.0, 0.72, 0.42))   # deck lamps (lifted)
    point((-3.30, 44.30, 2.00), 30, (1.0, 0.73, 0.44))                  # warm spill at the rail mark
    point((3.40, 46.40, 2.00), 16, (1.0, 0.74, 0.46))                   # deckhouse door glow
    point((-3.70, 38.20, 2.50), 42, (1.0, 0.73, 0.44))                  # boat station: officer + Emma read at the rail
    area((-1.5, 44, 3.2), 6.0, 36, (0.55, 0.68, 0.95))                  # cold night wash on deck
    for ly in (-5.0, 0.5, 6.0): CORRL.append(point((30, ly, 2.32), 55, (1.0, 0.88, 0.70)))
    point((30, 10.2, 2.3), 22, (1.0, 0.7, 0.45))                       # Emma's cabin lamp
    for ly in (-16, -8, 0, 8, 16): point((60, ly, 2.7), 120, (0.88, 0.94, 1.0))   # Scotland Road ceiling lamps (lifted)
    for ly in (-12, 4, 13): point((60, ly, 2.05), 30, (0.88, 0.94, 1.0))   # low fills between the lamp pools
    point((60, 21.5, 0.9), 45, (0.88, 0.94, 1.0))   # stairwell fill (water-fix)
    point((90, 1.5, 3.1), 34, (1.0, 0.85, 0.62))                        # staircase: bottom hall
    point((90, 9.0, 4.7), 44, (1.0, 0.85, 0.62))                        # staircase: mid-flight
    point((90, 17.0, 4.7), 50, (1.0, 0.85, 0.62))                       # staircase: top landing
    BGN = W0.node_tree.nodes['Background']
finalize_batches()

# ================================================================== shared paths
# FIX PASS (2026-11-30): character paths run on lpath (constant speed per leg).
# spath's smoothstep eased to a dead stop at every key while pose()'s legs swung
# at a fixed rate — feet skated and travel read as gliding/teleporting. Camera
# paths keep spath (eased camera moves are wanted; the camera is not a body).
def lpath(keys, v):
    """piecewise-linear path: constant ground speed between keys"""
    if v <= keys[0][0]: return tuple(keys[0][1:])
    for a, b in zip(keys, keys[1:]):
        if v <= b[0]:
            u = (v - a[0]) / (b[0] - a[0]); return tuple(L(p, q, u) for p, q in zip(a[1:], b[1:]))
    return tuple(keys[-1][1:])
def emma_cab(v): return lpath([(0, 29.95, 10.6), (11.0, 29.95, 10.6), (12.6, 30.0, 9.5), (14.0, 30.0, 8.75)], v)
def emma_scot(v): return lpath([(14, 59.6, -14.5), (20, 59.55, -7.0), (26, 59.6, 0.0), (31, 59.65, 6.5), (36, 59.9, 11.5)], v)
def emma_stair(v): return lpath([(36, 89.3, 3.4), (40, 89.2, 6.8), (46, 89.3, 11.8), (50, 89.4, 15.2), (52, 89.6, 16.8)], v)
def emma_deck(v): return lpath([(52, 3.6, 46.8), (56, 1.8, 44.6), (60, -0.6, 42.2), (63, -2.2, 40.2), (66, -3.0, 39.0), (70, -3.75, 37.7)], v)
def howard_scot(v): return lpath([(14, 59.3, -2.5), (21, 59.3, -2.5), (27, 59.5, 4.5), (31, 59.5, 4.8), (36, 59.4, -1.0)], v)
def bgd1_scot(v): return lpath([(14, 61.05, -10.0), (36, 61.0, -2.0)], v)
def bgc_scot(v): return lpath([(14, 61.0, 2.0), (36, 60.9, 9.0)], v)
def bgc_stair(v): return lpath([(36, 89.3, 2.0), (52, 89.3, 9.5)], v)
def bgs1_stair(v): return lpath([(36, 90.85, 5.5), (52, 90.85, 15.0)], v)
def bgs2_stair(v): return lpath([(36, 89.15, 8.0), (52, 89.15, 16.5)], v)

# ================================================================== locomotion + idle life (fix pass)
_GAIT = {}
def _gait(p, v, shot, x, y, arms_free):
    """distance-locked walk cycle layered over pose(mode='idle'): the leg phase
    advances with the distance actually travelled (accumulated per character,
    re-anchored at every shot change), so feet plant instead of skating and the
    cadence follows the ground speed on every leg of the path. Leg swing /
    knee bend / hip bob use pose()'s own walk numbers (0.42 rad, 0.6, 0.035)."""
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
    glances around, phased per character (p.ph) so nobody moves in sync and
    nobody on screen is a statue. Speaking gestures from pose() still apply."""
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
    actually moving, idle life when it is standing — never a glide on
    straight legs (the old mode windows left movers in 'idle' for seconds)."""
    p.pose(v, x, y, face, mode='idle', **kw)
    if spd > 0.05: _gait(p, v, shot, x, y, arms_free)
    else: _idle(p, v)

# ================================================================== camera shots
def cam_cabin2(v):
    x, y = spath([(0, 30.05, 8.95), (10.6, 30.05, 8.95), (12.6, 30.0, 7.7), (14.0, 30.0, 6.7)], v)
    emma = (29.95, 10.6, 1.42)
    lst = [(0, emma), (8.3, (30.28, 8.52, 0.22)), (10.3, emma), (12.8, (30.0, 9.3, 1.40)), (13.6, (30.0, 8.75, 1.40))]
    return dict(loc=(x, y, 1.55 + 0.004 * math.sin(v * 1.7)), look=looks(v, lst), lens=22)
def cam_scot2(v):
    x, y = spath([(14, 60.2, -15.5), (20, 60.15, -8.0), (26, 60.2, -1.0), (31, 60.25, 5.5), (36, 60.3, 10.5)], v)
    bob = 0.028 * math.sin(v * 2 * math.pi * 1.35)
    lst = [(14, (59.3, -2.5, 1.50)), (24.0, (59.45, 1.2, 1.50)), (26.5, (59.5, 4.5, 1.50)),
           (29.0, (60.8, 12.8, 1.50)), (31.2, (59.5, 4.8, 1.50)), (34.5, (60.3, 17.0, 1.00))]
    return dict(loc=(x, y, EYE + bob), look=looks(v, lst), lens=22, roll=0.012 * math.sin(v * 0.9))
def cam_stair(v):
    x, y = spath([(36, 90.0, 0.8), (40, 89.8, 4.5), (46, 90.2, 9.5), (50, 90.0, 13.8), (52, 90.0, 16.2)], v)
    z = spath([(36, 1.58, 0), (40, 1.78, 0), (46, 3.32, 0), (50, 4.32, 0), (52, 4.48, 0)], v)[0]
    bob = 0.02 * math.sin(v * 2 * math.pi * 1.9) if v < 51.0 else 0.004 * math.sin(v * 1.3)
    lst = [(36, (89.3, 3.4, 1.35)), (40, (89.2, 6.8, 2.22)), (46, (89.3, 11.8, 3.67)),
           (49.0, (89.4, 15.2, 4.25)), (50.5, (91.3, 17.8, 4.30)), (51.6, (89.6, 16.8, 4.25))]
    return dict(loc=(x, y, z + bob), look=looks(v, lst), lens=22)
def cam_deck2(v):
    x, y = spath([(52, 4.2, 48.0), (55, 3.4, 46.6), (58, 1.6, 44.6), (62, -0.2, 42.4), (70, -1.6, 40.6)], v)
    lst = [(52, (0.5, 44.0, 1.40)), (55.5, (-3.35, 38.3, 1.50)), (58.3, (-0.2, 42.9, 1.40)),
           (60.8, (-3.35, 38.3, 1.50)), (63.2, (-2.7, 39.5, 1.35)), (65.5, (-3.7, 37.8, 1.30))]
    return dict(loc=(x, y, EYE + 0.005 * math.sin(v * 1.4)), look=looks(v, lst), lens=22)
def set_cam(v):
    c = {'cab2': cam_cabin2, 'scot2': cam_scot2, 'stair': cam_stair, 'deck2': cam_deck2}[shot_of(v)](v)
    CAM.location = (c['loc'][0] + 0.006 * math.sin(NOWV[0] * 1.7 if NOWV[0] else 0), c['loc'][1] + 0.005 * math.sin((NOWV[0] or 0) * 1.3 + 1), c['loc'][2] + 0.004 * math.sin((NOWV[0] or 0) * 2.3 + 2)); CAM.rotation_euler = look_at(c['loc'], c['look'], c.get('roll', 0.0)); CAM.data.lens = c['lens']
    return c

# ================================================================== per-frame animation
def animate(v):
    shot = shot_of(v)
    def park(p): p.pose(v, 30, 3000, 0)
    # ---- Emma (EPOS/EFACE feed the worn-locket placement below)
    if shot == 'cab2':
        ex, ey = emma_cab(v); EPOS = (ex, ey, 0.0)
        EFACE = sched(v, [(0, 0.0), (5.5, 0.0), (6.1, 1.27), (7.4, 1.27), (8.0, 0.0)], 0.45, True)
        pose_move(EMMA, v, shot, ex, ey, _speed(emma_cab, v), EFACE, arms_free=False,
                  panic=0.35 * ss(8.6, 9.2, v) * (1 - ss(10.8, 11.4, v)),
                  reach=ss(5.7, 6.1, v) * (1 - ss(6.5, 6.9, v)),
                  carry=ss(6.3, 6.7, v), tilt=0.05)
    elif shot == 'scot2':
        ex, ey = emma_scot(v); EPOS = (ex, ey, 0.0)
        EFACE = sched(v, [(14, 3.10), (30.8, 3.10), (31.6, -0.09), (33.8, -0.09), (34.6, 3.10)], 0.5, True)
        pose_move(EMMA, v, shot, ex, ey, _speed(emma_scot, v), EFACE, arms_free=False, carry=1.0, panic=0.15, tilt=0.06)
    elif shot == 'stair':
        ex, ey = emma_stair(v); EPOS = (ex, ey, stepz(ey))
        EFACE = sched(v, [(36, 3.10), (43.3, 3.10), (44.0, 0.0), (45.7, 0.0), (46.4, 3.10)], 0.5, True)
        pose_move(EMMA, v, shot, ex, ey, _speed(emma_stair, v), EFACE, arms_free=False, z=stepz(ey), carry=1.0)
    elif shot == 'deck2':
        ex, ey = emma_deck(v); EPOS = (ex, ey, 0.0)
        EFACE = sched(v, [(52, -0.675), (58.4, -0.675), (59.2, 2.373), (61.0, -0.5), (63.2, 2.373), (65.2, -0.5)], 0.5, True)
        pose_move(EMMA, v, shot, ex, ey, _speed(emma_deck, v), EFACE, arms_free=False, carry=1.0,
                  panic=0.25 * ss(58.5, 59.5, v) * (1 - ss(66.0, 67.0, v)) + 0.10)
    else:
        EPOS = (30, 3000, 0.0); EFACE = 0.0; park(EMMA)
    # ---- Howard: Scotland Road only — helping a passenger, walking with them, then turning back
    if shot == 'scot2':
        hx, hy = howard_scot(v)
        hface = sched(v, [(14, 0.0), (21.5, 0.0), (22.3, 3.10), (30.6, 3.10), (31.4, 0.0)], 0.5, True)
        pose_move(HOWARD, v, shot, hx, hy, _speed(howard_scot, v), hface, arms_free=True,
                  reach=0.5 * ss(15.0, 15.5, v) * (1 - ss(20.5, 21.0, v)), panic=0.2)
    else:
        park(HOWARD)
    # ---- Steward: directing up in Scotland Road, then working the far boat on deck
    if shot == 'scot2':
        STEWARD.pose(v, 60.8, 12.8, -0.08, point=ss(27.5, 28.0, v) * (1 - ss(29.2, 29.7, v)), tilt=0.05); _idle(STEWARD, v)
    elif shot == 'deck2':
        STEWARD.pose(v, 2.9, 50.6, yaw_to(-1, -0.2), reach=0.4 * ss(52.0, 53.0, v)); _idle(STEWARD, v)
    else:
        park(STEWARD)
    # ---- Officer at the swung-out boat: the raised arm that stops Thomas
    if shot == 'deck2':
        oface = sched(v, [(52, -0.464), (60.8, -0.464), (61.4, 0.644), (65.8, 0.644), (66.4, -0.291)], 0.45, True)
        OFFICER.pose(v, -3.35, 38.3, oface, reach=0.85 * ss(61.2, 61.7, v) * (1 - ss(68.3, 68.9, v)), tilt=-0.03); _idle(OFFICER, v)
    else:
        park(OFFICER)
    # ---- Crew at the top of the staircase, waving people up
    if shot == 'stair':
        CREW.pose(v, 91.3, 17.8, 0.0, z=2.9, point=0.75 * ss(46.0, 46.5, v)); _idle(CREW, v)
    else:
        park(CREW)
    # ---- background people, pre-placed in their own sets (never pop in)
    if shot == 'scot2':
        bx, by = bgd1_scot(v); pose_move(BGD1, v, shot, bx, by, _speed(bgd1_scot, v), 3.10)
        BGD2.pose(v, 59.2, 14.6, yaw_to(0.3, -1), panic=0.2); _idle(BGD2, v)
        bx, by = bgc_scot(v); pose_move(BGC, v, shot, bx, by, _speed(bgc_scot, v), 3.10, panic=0.3)
        BGS1.pose(v, 59.0, -3.6, yaw_to(0.4, -1), panic=0.45, tilt=0.15); _idle(BGS1, v)
        park(BGS2)
    elif shot == 'stair':
        BGD1.pose(v, 89.0, 0.3, yaw_to(0.2, 1)); _idle(BGD1, v)
        park(BGD2)
        bx, by = bgc_stair(v); pose_move(BGC, v, shot, bx, by, _speed(bgc_stair, v), 3.10, z=stepz(by))
        bx, by = bgs1_stair(v); pose_move(BGS1, v, shot, bx, by, _speed(bgs1_stair, v), 3.10, z=stepz(by))
        bx, by = bgs2_stair(v); pose_move(BGS2, v, shot, bx, by, _speed(bgs2_stair, v), 3.10, z=stepz(by))
    elif shot == 'deck2':
        BGD1.pose(v, -1.2, 44.5, yaw_to(-0.5, -1)); _idle(BGD1, v)
        BGD2.pose(v, -2.6, 41.5, yaw_to(-0.3, -1)); _idle(BGD2, v)
        BGC.pose(v, 0.8, 38.9, yaw_to(-1, 0.1)); _idle(BGC, v)
        BGS1.pose(v, 2.6, 41.5, yaw_to(-0.6, -1)); _idle(BGS1, v)
        BGS2.pose(v, -0.4, 36.6, yaw_to(-1, 0.3)); _idle(BGS2, v)
    else:
        park(BGD1); park(BGD2); park(BGC); park(BGS1); park(BGS2)
    # ---- Emma's cabin door: Thomas pushes it open on the way out
    op = ss(10.9, 11.7, v) if shot == 'cab2' else 0.0
    DOORH.rotation_euler = (0, 0, 1.82 * op)
    # ---- the coat and the locket follow Emma once she has them
    bpy.context.view_layer.update()
    hw = EMMA.hand.matrix_world.translation + Vector((0, -0.03, -0.05))
    if shot == 'cab2':
        u = ss(5.7, 6.3, v)
        COAT.location = Vector((31.30, 10.15, 1.28)).lerp(hw, u); COAT.rotation_euler = (0.3 * u, 0, 0)
    else:
        COAT.location = hw; COAT.rotation_euler = (0.3, 0, 0)
    if shot == 'cab2' and v < 6.5:
        LOCKET2.location = (29.62, 11.30, 0.72); LOCKET2.rotation_euler = (0, 0, 0)
    elif shot == 'cab2' and v < 7.1:
        LOCKET2.location = Vector((29.62, 11.30, 0.72)).lerp(hw, ss(6.5, 7.1, v)); LOCKET2.rotation_euler = (0.15, 0, 0)
    else:
        LOCKET2.location = (EPOS[0] + 0.17 * math.sin(EFACE), EPOS[1] - 0.17 * math.cos(EFACE), EPOS[2] + 1.06)
        LOCKET2.rotation_euler = (0.15, 0, 0)
    # ---- water: knee-deep and rising in Scotland Road; the seep spreading inside Emma's cabin;
    # the stairwell pool deepening; the corridor puddle growing. It only ever advances.
    ln = L(26, 35, ss(14, 36, v)); th = L(0.20, 0.46, ss(14, 36, v))   # WATER FIX 2: over the ankle at entry, knee-deep by the stairs — one smoothstep of v, so the depth is monotonic across both road shots and can never drop or reset
    WTR_S.scale = (1, ln, th / 0.02); WTR_S.location = (60, 20 - ln / 2, th / 2)
    WTR_T.scale = (1, 0.001, 0.001); WTR_T.location = (59.2, 0, -0.5)   # Part 1's trickle lane lies under the main sheet now — parked below the floor
    thp = L(0.30, 0.44, ss(14, 36, v))
    WTR_P.scale = (1, 1, thp / 0.02); WTR_P.location = (60, 22.3, -0.14 + thp / 2)
    lnd = L(0.3, 2.3, ss(6.5, 12.5, v)); thd = L(0.006, 0.040, ss(6.5, 12.5, v))
    WTR_D.scale = (1, lnd, thd / 0.012); WTR_D.location = (30.0, 8.55 + lnd / 2, thd / 2)
    thc = L(0.03, 0.09, ss(0, 14, v))
    WTR_C.scale = (1, 1, thc / 0.015); WTR_C.location = (30, 7.3, thc / 2)
    # ---- corridor lights run dim all through Part 2 (the engines have stopped)
    if ENGINE != 'WORKBENCH':
        for o in CORRL: o.data.energy = 55 * 0.82
    _hands(v, shot)

def _hands(v, shot):
    def offR(): place_arm(ARM_R, FING_R, False, (0, 0, 0), (0, 0, 0))
    def offL(): place_arm(ARM_L, FING_L, False, (0, 0, 0), (0, 0, 0))
    if shot is None: offR(); offL(); return
    # FIX: the POV hands are ALWAYS in frame in every POV shot — one rig, one
    # model (sleeve + cuff + palm + capsule fingers from pov_arm), resting low
    # in the frame corners with a gentle handheld sway. The story beats below
    # override the rest pose on their side(s) for their window, exactly as
    # before; a hand is never simply absent any more.
    sway_y = 0.005 * math.sin(v * 1.9); sway_x = 0.003 * math.sin(v * 1.3 + 1)
    def restR(): place_arm(ARM_R, FING_R, True, (0.18 + sway_x, -0.44 + sway_y, -0.40), (0.25, 0, 0.06), curl=0.3)
    def restL(): place_arm(ARM_L, FING_L, True, (-0.18 - sway_x, -0.44 + sway_y, -0.40), (0.25, 0, -0.06), curl=0.3)
    restR(); restL()
    if shot == 'cab2':
        if 5.7 < v < 7.2:      # "Stay close to me" — both hands up, urging her
            place_arm(ARM_R, FING_R, True, (0.16, -0.35, -0.45), (0.4, 0, 0.1), curl=0.2)
            place_arm(ARM_L, FING_L, True, (-0.16, -0.35, -0.45), (0.4, 0, -0.1), curl=0.2)
        elif 11.0 < v < 12.2:  # pushing her door open on the way out
            place_arm(ARM_R, FING_R, True, (0.12, -0.18, -0.50), (0.8, 0, 0), curl=0.2)
    elif shot == 'scot2':
        if 31.2 < v < 33.8:    # half-raised hand to Howard as he turns back
            place_arm(ARM_L, FING_L, True, (-0.16, -0.35, -0.45), (0.4, 0, -0.1), curl=0.2)
    elif shot == 'stair':
        if 38.0 < v < 50.0:    # right hand on the handrail, climbing
            place_arm(ARM_R, FING_R, True, (0.34, -0.02, -0.38), (0.25, 0, -0.55), curl=0.5)
    elif shot == 'deck2':
        if 61.0 < v < 68.5:    # both hands up, placating the officer
            place_arm(ARM_R, FING_R, True, (0.15, -0.38, -0.42), (0.55, 0, 0.12), curl=0.05)
            place_arm(ARM_L, FING_L, True, (-0.15, -0.38, -0.42), (0.55, 0, -0.12), curl=0.05)

# ================================================================== collision check (spom pattern)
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
    out = ARGS[0] if ARGS else '/tmp/ftit2/'
    a = int(ARGS[1]) if len(ARGS) > 1 else 0; b = int(ARGS[2]) if len(ARGS) > 2 else int(Winv(DECK2[1]) * FPS + 0.5)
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
