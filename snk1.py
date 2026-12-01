"""POV Defector — Part 1. Minjun (POV, 24), a factory worker in Chongjin, North Korea,
spends one ordinary bright day in the small apartment he shares with his mother — the
Leader's portrait straightened and wiped, the state broadcast on the radio — while she
reveals the bundle she has been preparing for years and the broker's plan: the Tumen
River, tonight or on the winter ice. At nightfall she straps the bundle on his back and
he leaves her standing in the lit doorway of the stairwell. Ends on the vote (compositor).
Usage: blender -b --factory-startup -P snk1.py -- OUTDIR START END [STEP]
  env ENGINE=EEVEE (GPU) | WORKBENCH, RES=1080x1920, CHECK=1 (collision check), MP4=name (video render)
PACING WARP (updated pipeline): frames are OUTPUT time, tn = frame / 30; the animation and
camera keyframes below are STORY time, v = W(tn) via pnk1warp.json (loaded over pombase's
PART-based warp below — never inherit Pompeii's pp1 files).
Story 0..78 s plays out in 62.202 output seconds, so the render is frames 0..1865;
the vote card is compositor work, and the compositor's raw-frame offset F0 = 0.
Scenes: the apartment in the morning (the portrait beat, the broadcast), the bundle
revealed, the plan in the afternoon light, the nightfall goodbye at the door, and the
stairwell look-back. Dialogue timings / speakers come from pnk1lines.json (same folder,
OUTPUT time); if a line has no mouth envelope yet, a synthetic one is generated below so
talk() works before the audio pass. NOWV[0] is set to the output time before every
animate()/set_cam() call.
THE LEADER (locked brief): present ONLY as the portrait on the wall and the broadcast
presence — unnamed, no dialogue, no interaction. The portrait pair is documentary
(portraits hang high on the main wall, nothing else on it; the mother wipes the glass
every morning). Nobody dies; the horror is implication. Part 1 is DAYLIGHT-bright —
the darkness belongs to Part 2's crossing.
FIX PASS rules carried from Titanic Part 2/3: POV hands always in frame (rest pose
under the beats in _hands()); character paths run constant-speed (lpath) with a
distance-locked gait (pose_move/_gait); standing characters get idle life (_idle).
"""
import os, json
_here = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_here, 'pombase.py')).read())
HERE = _here

# ---- Defector Part 1 dialogue (overrides the Pompeii lines pombase loaded); synth mouth envelopes if absent
_nk = os.path.join(_here, 'pnk1lines.json')
if os.path.exists(_nk):
    LINES = json.load(open(_nk))
    import random as _rnd
    for _l in LINES:
        if not _l.get('env'):
            _r = _rnd.Random(_l['key']); _n = int(_l['dur'] * 30) + 2
            _l['env'] = [round(max(0.02, min(1.0, (0.35 + 0.65 * abs(math.sin(i * 0.85 + _r.uniform(0, 3)))) * min(1.0, i / 3.0, (_n - i) / 3.0))), 3)
                         for i in range(_n)]

# ---- Defector Part 1 pacing warp (same override pattern as LINES): pombase loaded its
# warp from 'pp%dwarp.json' % PART, and the shared PC folder holds POMPEII's pp1warp.json —
# inheriting it would silently warp this episode to Pompeii's pacing. W()/Winv() read the
# global WARP at call time, so rebinding it here (identity if the file is absent) is the fix.
_twf = os.path.join(_here, 'pnk1warp.json')
WARP = json.load(open(_twf)) if os.path.exists(_twf) else [[0.0, 0.0], [1000.0, 1000.0]]

# ================================================================== shots
MORN, HAND, PLAN, NIGHT, STAIR = (0.0, 20.0), (20.0, 42.0), (42.0, 60.0), (60.0, 74.5), (74.5, 78.0)
SHOTS = [(MORN[0], MORN[1], 'morn'), (HAND[0], HAND[1], 'hand'), (PLAN[0], PLAN[1], 'plan'),
         (NIGHT[0], NIGHT[1], 'night'), (STAIR[0], STAIR[1], 'stair')]
def shot_of(v):
    for a, b, n in SHOTS:
        if a <= v < b: return n
    return None

# ================================================================== helpers (spom idiom, as Titanic Parts 1-3)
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

WOOD = ('#8a6a48', 'pom_floor.png', 1.6)        # tinted floor texture
CREAM = ('#ffffff', 'pom_plaster_cream.png', 2.2)

# ================================================================== SET A: the apartment (centre origin)
# Room x -2.8..2.8, y -2.6..2.6, walls to z 2.6. The portrait wall is the NORTH wall
# (y=+2.6): the pair hangs high with NOTHING else on that wall (documentary rule).
tb('afloor', (5.9, 5.5, 0.2), (0, 0, -0.1), *WOOD)
tb('awallN', (5.9, 0.15, 2.6), (0, 2.68, 1.3), *CREAM)
tb('awallW', (0.15, 5.5, 2.6), (-2.87, 0, 1.3), *CREAM)
tb('awallE', (0.15, 5.5, 2.6), (2.87, 0, 1.3), *CREAM)
# south wall with the door opening at x 0.5..1.3
tb('awallSL', (3.3, 0.15, 2.6), (-1.15, -2.68, 1.3), *CREAM)
tb('awallSR', (1.5, 0.15, 2.6), (2.05, -2.68, 1.3), *CREAM)
tb('awallLintel', (0.8, 0.15, 0.56), (0.9, -2.68, 2.32), *CREAM)
tb('aceil', (5.9, 5.5, 0.15), (0, 0, 2.68), '#cbb9a0', rough=0.95)
box('arug', (2.6, 2.0, 0.02), (0, 0.3, 0.011), '#6a4038', rough=1.0)
# the dark vestibule behind the door: night, nothing to see
box('vestfloor', (1.6, 1.4, 0.1), (0.9, -3.35, -0.05), '#0c0e12', rough=1.0)
box('vestback', (1.6, 0.1, 2.2), (0.9, -4.0, 1.1), '#0c0e12', rough=1.0)
box('vestside', (0.1, 1.4, 2.2), (0.05, -3.35, 1.1), '#0c0e12', rough=1.0)
box('vestside', (0.1, 1.4, 2.2), (1.75, -3.35, 1.1), '#0c0e12', rough=1.0)
# ---- the portrait pair (north wall, centres z 1.75, y front ~2.56)
# LEFT: the founder — rounder face, centre-parted hair (static)
box('porLf', (0.62, 0.05, 0.78), (-0.45, 2.58, 1.75), '#a8883e', metal=0.6, rough=0.35)
box('porLp', (0.52, 0.03, 0.68), (-0.45, 2.565, 1.75), '#5a2320', rough=0.7)
sphere('porLh', (0.105, 0.085, 0.125), (-0.45, 2.545, 1.82), '#e8b48a', seg=16, ring=10)
sphere('porLhair', (0.11, 0.09, 0.095), (-0.45, 2.55, 1.93), '#1a1410', seg=14, ring=8, rough=0.9)
box('porLs', (0.36, 0.03, 0.20), (-0.45, 2.55, 1.52), '#23252c', rough=0.7)
# RIGHT: the Leader — swept-back hair, unmistakable silhouette (DYNAMIC group: it hangs
# a touch crooked until Mother straightens it, story 4.8-5.8)
PORTR = empty('portr', (0.45, 2.58, 1.75))
box('porRf', (0.62, 0.05, 0.78), (0, 0, 0), '#a8883e', PORTR, metal=0.6, rough=0.35, static=False)
box('porRp', (0.52, 0.03, 0.68), (0, -0.015, 0), '#5a2320', PORTR, rough=0.7, static=False)
sphere('porRh', (0.105, 0.085, 0.13), (0, -0.035, 0.07), '#e8b48a', PORTR, seg=16, ring=10, static=False)
sphere('porRhair', (0.112, 0.09, 0.095), (0, -0.02, 0.155), '#141210', PORTR, seg=14, ring=8, rough=0.9, static=False)
box('porRsweep', (0.19, 0.05, 0.06), (0, -0.03, 0.205), '#141210', PORTR, rot=(-0.25, 0, 0), rough=0.9, static=False)
box('porRs', (0.36, 0.03, 0.20), (0, -0.01, -0.24), '#23252c', PORTR, rough=0.7, static=False)
box('porRcollar', (0.10, 0.032, 0.06), (0, -0.028, -0.155), '#e8e2d4', PORTR, rough=0.6, static=False)
# ---- the window (east wall): three emissive variants toggled by shot
box('winfT', (0.05, 1.66, 0.09), (2.78, 0.6, 2.30), '#4a3a2a', rough=0.6)
box('winfB', (0.05, 1.66, 0.09), (2.78, 0.6, 0.90), '#4a3a2a', rough=0.6)
box('winfL', (0.05, 0.09, 1.49), (2.78, -0.185, 1.60), '#4a3a2a', rough=0.6)
box('winfR', (0.05, 0.09, 1.49), (2.78, 1.385, 1.60), '#4a3a2a', rough=0.6)
box('winbar', (0.04, 0.05, 1.35), (2.78, 0.6, 1.60), '#4a3a2a', rough=0.6)
box('curt', (0.05, 0.30, 1.60), (2.78, -0.32, 1.58), '#7a6a52', rough=1.0)
box('curt', (0.05, 0.30, 1.60), (2.78, 1.52, 1.58), '#7a6a52', rough=1.0)
WIN_DAY = box('winDay', (0.03, 1.5, 1.32), (2.79, 0.6, 1.60), '#e8f0f4', emit=1.15, rough=0.4, dyn=True, static=False)
WIN_DUSK = box('winDusk', (0.03, 1.5, 1.32), (2.79, 0.6, 1.60), '#eec39a', emit=0.85, rough=0.4, dyn=True, static=False)
WIN_NIGHT = box('winNight', (0.03, 1.5, 1.32), (2.79, 0.6, 1.60), '#141e2c', emit=0.12, rough=0.4, dyn=True, static=False)
# ---- the table and Mother's chair
box('atable', (1.5, 0.9, 0.06), (0, 0.9, 0.74), '#5a3a22', rough=0.6)
for _lx, _ly in ((-0.65, 0.55), (0.65, 0.55), (-0.65, 1.25), (0.65, 1.25)):
    box('atableleg', (0.07, 0.07, 0.72), (_lx, _ly, 0.37), '#4a3220', rough=0.6)
box('achairseat', (0.48, 0.44, 0.05), (0.1, 1.82, 0.455), '#5a3a22', rough=0.6)
box('achairback', (0.48, 0.05, 0.55), (0.1, 2.02, 0.75), '#5a3a22', rough=0.6)
for _lx, _ly in ((-0.08, 1.66), (0.28, 1.66), (-0.08, 1.98), (0.28, 1.98)):
    box('achairleg', (0.05, 0.05, 0.45), (_lx, _ly, 0.225), '#4a3220', rough=0.6)
# breakfast: two bowls, and the radio the broadcast comes out of
cyl('bowl1', 0.09, 0.07, (-0.25, 0.80, 0.805), '#c9cdd2', verts=14, rough=0.4)
cyl('bowl2', 0.09, 0.07, (0.30, 1.15, 0.805), '#b9bdc2', verts=14, rough=0.4)
box('radio', (0.36, 0.19, 0.21), (0.55, 1.02, 0.875), '#4e3a26', rough=0.6)
box('radiog', (0.20, 0.02, 0.13), (0.46, 0.92, 0.875), '#2a2018', rough=0.8)
cyl('radiod', 0.028, 0.02, (0.66, 0.915, 0.90), '#c8a050', rot=(math.pi / 2, 0, 0), verts=10, metal=0.6, rough=0.35)
cyl('radiod2', 0.028, 0.02, (0.66, 0.915, 0.83), '#c8a050', rot=(math.pi / 2, 0, 0), verts=10, metal=0.6, rough=0.35)
# ---- the cabinet (west wall) where the bundle has waited for years
box('cabinet', (0.55, 1.15, 1.15), (-2.50, 1.6, 0.575), '#4e3a26', rough=0.7)
box('cabtop', (0.60, 1.20, 0.05), (-2.50, 1.6, 1.175), '#5a4630', rough=0.7)
box('cabline', (0.02, 0.03, 1.0), (-2.21, 1.6, 0.575), '#3a2a1c', rough=0.8)
# ---- stove corner, wall clock, the oil lamp (dyn flame)
box('stove', (0.6, 0.6, 0.55), (-2.30, -1.95, 0.275), '#33363c', rough=0.6, metal=0.3)
cyl('kettle', 0.11, 0.16, (-2.30, -1.95, 0.63), '#6a7076', verts=12, metal=0.5, rough=0.4)
box('clockb', (0.04, 0.32, 0.32), (-2.78, -0.6, 1.9), '#4a3220', rough=0.6)
cyl('clockf', 0.115, 0.02, (-2.755, -0.6, 1.9), '#e8e2d4', rot=(0, 0, math.pi / 2), verts=16, rough=0.4)
cyl('lampbase', 0.05, 0.05, (0.42, 0.72, 0.795), '#8a6a34', verts=10, metal=0.6, rough=0.35)
LAMPFLAME = sphere('lampflame', (0.028, 0.028, 0.045), (0.42, 0.72, 0.90), '#ffca7a', seg=8, ring=6, emit=2.6, dyn=True, static=False)
# ---- dynamic props: the door, the bundle, the broker's folded paper
DOOR = empty('door', (0.52, -2.60, 0))
box('doorpanel', (0.76, 0.045, 2.04), (0.38, 0, 1.02), '#4e3a26', DOOR, rough=0.7, static=False)
sphere('doorknob', (0.03, 0.03, 0.03), (0.68, -0.05, 1.02), '#c8a050', DOOR, metal=0.7, rough=0.3, static=False)
BUNDLE = empty('bundle', (-2.42, 1.6, 0.80))
box('bundlemain', (0.42, 0.30, 0.18), (0, 0, 0), '#8a7a5c', BUNDLE, rough=1.0, static=False, bevel=0.03)
box('bundlestrap', (0.44, 0.06, 0.20), (0, 0, 0), '#5e5240', BUNDLE, rough=1.0, static=False)
box('bundlestrap2', (0.06, 0.32, 0.20), (0, 0, 0), '#5e5240', BUNDLE, rough=1.0, static=False)
sphere('bundlepouch', (0.09, 0.07, 0.09), (0.16, 0.10, 0.10), '#77694e', BUNDLE, seg=10, ring=6, rough=1.0, static=False)
PAPER = box('paper', (0.24, 0.17, 0.008), (0, 0, -5.0), '#e8e2d4', rough=0.9, dyn=True, static=False)

# ================================================================== SET B: the stairwell (centre x=100)
# Landing at the top (z 1.0), six concrete steps down toward -Y, a bare bulb, and the
# doorway Mother stands in — lit warm from the room behind her.
box('slfloor', (2.6, 3.6, 0.1), (100, -0.7, -0.05), '#565a60', rough=0.95)
box('slland', (2.6, 1.5, 0.15), (100, 1.95, 0.925), '#5e6266', rough=0.95)
for _k in range(6):
    _topz = 0.83 - 0.17 * _k
    box('sstep', (2.6, 0.30, _topz), (100, 1.06 - 0.28 * _k, _topz / 2), '#5e6266', rough=0.95)
box('slwallW', (0.12, 5.6, 3.6), (98.62, 0.3, 1.8), '#6a6e72', rough=0.95)
box('slwallE', (0.12, 5.6, 3.6), (101.38, 0.3, 1.8), '#6a6e72', rough=0.95)
box('slwallB', (2.6, 0.12, 3.6), (100, -2.45, 1.8), '#62666a', rough=0.95)
box('sldoorL', (0.85, 0.15, 2.5), (99.125, 2.72, 2.25), '#6a6e72', rough=0.95)
box('sldoorR', (0.85, 0.15, 2.5), (100.875, 2.72, 2.25), '#6a6e72', rough=0.95)
box('sldoorT', (0.9, 0.15, 0.75), (100, 2.72, 3.12), '#6a6e72', rough=0.95)
box('sldoorGlow', (0.9, 0.03, 1.95), (100, 2.86, 1.98), '#ffca7a', emit=1.5, rough=0.5)
cyl('slcord', 0.008, 0.5, (100, 0.3, 3.05), '#2a2c30', verts=6, rough=0.8)
BULB = sphere('slbulb', (0.045, 0.045, 0.06), (100, 0.3, 2.78), '#ffe9c4', seg=10, ring=6, emit=2.8, dyn=True, static=False)

# ================================================================== people
MOTHER = Person('mother', skin='#e8b48a', top='#5e5648', legs='#3a3230', shoes='#2a1e16', hair='#2a1b12',
                h=0.94, w=0.88, hairstyle='bun', female=True)
MOTHER.who = 'MOTHER'
# the badge every adult wears, pinned over her heart
box('mothbadge', (0.05, 0.015, 0.07), (0.09, -0.125, 0.42), '#a02318', MOTHER.torso, rough=0.4, static=False)
sphere('mothbadgedot', (0.012, 0.006, 0.012), (0.09, -0.135, 0.42), '#c8a050', MOTHER.torso, seg=8, ring=5, static=False)
CHARS = [MOTHER]

# ================================================================== POV arms: work-jacket sleeves, skin hands (spom pov_arm pattern, as Titanic)
HANDS = empty('hands', (0, 0, 0), None)
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); link(CAM); S.camera = CAM; CAM.data.clip_start = 0.08; CAM.data.clip_end = 30000
HANDS.parent = CAM
def pov_arm(name, side):
    g = empty(name, (0, 0, 0), HANDS)
    cyl(name + 'arm', 0.052, 0.42, (0, 0, 0.21), '#3a4149', g, verts=14, static=False)
    cyl(name + 'cuff', 0.056, 0.05, (0, 0, 0.03), '#6a7076', g, verts=14, static=False)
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

# ---- lights for the GPU engines (per-shot energies set in animate)
DAYL = [None]; WINL = [None]; LAMPL = [None]; STAIRL = [None]; DOORL = [None]
BGN = [None]; SUNL = [None]
if ENGINE != 'WORKBENCH':
    def area(loc, size, power, col=(1.0, 0.94, 0.84), rot=(0, 0, 0)):
        bpy.ops.object.light_add(type='AREA', location=loc, rotation=rot); o = bpy.context.object
        o.data.size = size; o.data.energy = power; o.data.color = col; return o
    def point(loc, power, col=(1.0, 0.85, 0.6)):
        bpy.ops.object.light_add(type='POINT', location=loc); o = bpy.context.object
        o.data.energy = power; o.data.color = col; o.data.shadow_soft_size = 0.25; return o
    DAYL[0] = area((0, 0.3, 2.45), 4.0, 0, (0.96, 0.98, 1.0))          # flat washed daylight, the room's main light
    WINL[0] = point((2.25, 0.6, 1.7), 0, (1.0, 0.97, 0.90))            # daylight through the window
    LAMPL[0] = point((0.42, 0.72, 1.02), 0, (1.0, 0.62, 0.30))         # the oil lamp, night only
    STAIRL[0] = point((100, 0.3, 2.62), 0, (0.90, 0.95, 1.0))          # the bare bulb
    DOORL[0] = point((100, 2.45, 2.0), 0, (1.0, 0.75, 0.50))           # warm spill from her doorway
    BGN[0] = W0.node_tree.nodes['Background']
    SUNL[0] = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN'][0]
finalize_batches()

# ================================================================== shared paths (lpath idiom, as Titanic Part 2/3)
def lpath(keys, v):
    """piecewise-linear path: constant ground speed between keys"""
    if v <= keys[0][0]: return tuple(keys[0][1:])
    for a, b in zip(keys, keys[1:]):
        if v <= b[0]:
            u = (v - a[0]) / (b[0] - a[0]); return tuple(L(p, q, u) for p, q in zip(a[1:], b[1:]))
    return tuple(keys[-1][1:])
def mother_morn(v): return lpath([(0, 0.45, 2.12), (6.8, 0.45, 2.12), (7.8, 0.15, 1.95), (8.6, 0.10, 1.80), (20, 0.10, 1.80)], v)
def mother_hand(v): return lpath([(20, 0.10, 1.80), (21.0, 0.10, 1.80), (22.5, -1.10, 1.75), (24.0, -2.00, 1.62),
                                  (26.5, -2.00, 1.62), (28.5, -1.50, 1.30), (30.0, -0.98, 1.05), (42, -0.98, 1.05)], v)
def mother_night(v): return lpath([(60, 0.10, 1.80), (61.5, 0.10, 1.80), (63.5, -0.50, 0.90), (65.5, -0.62, -0.05),
                                   (69.5, -0.62, -0.05), (71.0, -0.10, -0.90), (73.0, 0.15, -1.85), (74.5, 0.15, -1.85)], v)

# ================================================================== locomotion + idle life (fix pass, verbatim pattern from Titanic Part 2/3)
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

# ================================================================== camera shots (POV = Minjun)
def cam_morn(v):
    x, y = spath([(0, 0.0, -0.35), (20, 0.05, -0.30)], v)
    lst = [(0, (2.50, 0.60, 1.35)), (2.6, (0.45, 2.55, 1.80)), (8.8, (0.10, 1.80, 1.30)), (17.0, (-0.20, 1.00, 0.85))]
    return dict(loc=(x, y, 1.18 + 0.004 * math.sin(v * 1.1)), look=looks(v, lst), lens=22)
def cam_hand(v):
    x, y = spath([(20, 0.05, -0.30), (42, 0.05, -0.30)], v)
    lst = [(20, (0.10, 1.80, 1.30)), (22.5, (-2.20, 1.60, 1.10)), (27.0, (-0.90, 1.20, 1.00)),
           (30.5, (0.25, 0.95, 0.86)), (34.5, (0.05, 0.55, 0.82)), (37.0, (-0.60, 1.30, 1.25))]
    return dict(loc=(x, y, 1.18 + 0.004 * math.sin(v * 1.1)), look=looks(v, lst), lens=22)
def cam_plan(v):
    x, y = spath([(42, 0.05, -0.30), (60, 0.05, -0.30)], v)
    lst = [(42, (0.10, 1.80, 1.30)), (44.5, (0.05, 1.00, 0.80)), (49.5, (0.10, 1.80, 1.30)),
           (55.0, (2.70, 0.60, 1.50)), (57.5, (0.10, 1.80, 1.30))]
    return dict(loc=(x, y, 1.18 + 0.004 * math.sin(v * 1.1)), look=looks(v, lst), lens=22)
def cam_night(v):
    x, y = spath([(60, 0.05, -0.30), (70.5, 0.05, -0.30), (74.5, 0.85, -1.55)], v)
    z = spath([(60, 1.18, 0), (70.5, 1.18, 0), (71.5, 1.58, 0), (74.5, 1.58, 0)], v)[0]
    lst = [(60, (0.10, 1.80, 1.30)), (63.5, (-0.55, 0.30, 1.30)), (66.0, (-0.62, -0.05, 1.35)),
           (70.8, (0.90, -2.60, 1.15)), (74.5, (0.90, -3.40, 1.10))]
    return dict(loc=(x, y, z + 0.004 * math.sin(v * 1.2)), look=looks(v, lst), lens=22)
def cam_stair(v):
    x, y = spath([(74.5, 100.0, -0.55), (78, 100.0, -0.95)], v)
    z = spath([(74.5, 0.62, 0), (78, 0.50, 0)], v)[0]
    lst = [(74.5, (100.0, 2.42, 2.35)), (78, (100.0, 2.42, 2.35))]
    return dict(loc=(x, y, z), look=looks(v, lst), lens=22)
def set_cam(v):
    c = {'morn': cam_morn, 'hand': cam_hand, 'plan': cam_plan, 'night': cam_night, 'stair': cam_stair}[shot_of(v)](v)
    CAM.location = (c['loc'][0] + 0.006 * math.sin(NOWV[0] * 1.7 if NOWV[0] else 0), c['loc'][1] + 0.005 * math.sin((NOWV[0] or 0) * 1.3 + 1), c['loc'][2] + 0.004 * math.sin((NOWV[0] or 0) * 2.3 + 2)); CAM.rotation_euler = look_at(c['loc'], c['look'], c.get('roll', 0.0)); CAM.data.lens = c['lens']
    return c

# ================================================================== per-frame animation
def animate(v):
    shot = shot_of(v)
    # ---- Mother
    if shot == 'morn':
        mx, my = mother_morn(v)
        if v < 3.8:      # at the portrait wall, back to the room
            MOTHER.pose(v, mx, my, math.pi); _idle(MOTHER, v)
        elif v < 6.8:    # straightening and wiping the Leader's frame
            _wob = 0.06 * math.sin(v * 7.0)
            MOTHER.pose(v, mx, my, math.pi, reach=0.78 + _wob, reachL=0.55 - _wob, tilt=-0.10)
        elif v < 8.4:    # turning, coming to the table with the bowls
            mface = sched(v, [(6.8, math.pi), (7.8, 0.0)], 0.45, True)
            pose_move(MOTHER, v, shot, mx, my, _speed(mother_morn, v), mface)
        else:            # seated across from him
            MOTHER.pose(v, mx, my, 0.0, sit=True); _idle(MOTHER, v)
    elif shot == 'hand':
        mx, my = mother_hand(v)
        mface = sched(v, [(20, 0.0), (21.5, -1.2), (24.0, -math.pi / 2), (26.5, 1.2), (29.5, math.pi / 2)], 0.45, True)
        if v < 20.8:
            MOTHER.pose(v, mx, my, 0.0, sit=True); _idle(MOTHER, v)
        elif v < 24.0:
            pose_move(MOTHER, v, shot, mx, my, _speed(mother_hand, v), mface)
        elif v < 26.5:   # at the cabinet, taking the bundle out
            MOTHER.pose(v, mx, my, -math.pi / 2, reach=0.7, tilt=0.08); _idle(MOTHER, v)
        elif v < 30.0:
            pose_move(MOTHER, v, shot, mx, my, _speed(mother_hand, v), mface, arms_free=False, carry=0.8)
        else:            # standing at the table's west side, the bundle laid out
            MOTHER.pose(v, mx, my, math.pi / 2, reach=0.35 * (1 - ss(31.0, 33.0, v))); _idle(MOTHER, v)
    elif shot == 'plan':
        MOTHER.pose(v, 0.10, 1.80, 0.0, sit=True); _idle(MOTHER, v)
    elif shot == 'night':
        mx, my = mother_night(v)
        if v < 61.0:
            MOTHER.pose(v, mx, my, 0.0, sit=True); _idle(MOTHER, v)
        elif v < 65.5:   # fetching the bundle, coming around behind him
            mface = sched(v, [(61.0, 0.0), (63.0, -1.9), (65.5, 1.45)], 0.45, True)
            pose_move(MOTHER, v, shot, mx, my, _speed(mother_night, v), mface, arms_free=False, carry=0.7)
        elif v < 69.5:   # strapping the bundle on his back
            MOTHER.pose(v, mx, my, 1.45, reach=0.85, reachL=0.85, tilt=0.06)
        elif v < 71.0:
            MOTHER.pose(v, mx, my, 1.45); _idle(MOTHER, v)
        else:            # stepping back toward the door, watching him go
            mface = sched(v, [(71.0, 1.45), (73.0, 1.98)], 0.45, True)
            pose_move(MOTHER, v, shot, mx, my, _speed(mother_night, v), mface)
    elif shot == 'stair':
        MOTHER.pose(v, 100.0, 2.42, 0.0, z=1.0); _idle(MOTHER, v)
    _hands(v, shot)
    bpy.context.view_layer.update()
    # ---- the Leader's portrait: crooked until she straightens it (story 4.8-5.8)
    PORTR.rotation_euler = (0, 0.021 * (1 - ss(4.8, 5.8, v)), 0)
    # ---- the door: shut all day; opens as he leaves (story 73.2-74.3)
    DOOR.rotation_euler = (0, 0, -1.85 * ss(73.2, 74.3, v))
    # ---- the bundle: cabinet -> her hands -> the table -> his back
    hw = MOTHER.hand.matrix_world.translation + Vector((0, -0.02, -0.10))
    if v < 24.0:
        BUNDLE.location = (-2.42, 1.60, 0.80); BUNDLE.rotation_euler = (0, 0, 0)
    elif v < 26.0:
        BUNDLE.location = Vector((-2.42, 1.60, 0.80)).lerp(Vector((-2.12, 1.60, 0.85)), ss(24.0, 26.0, v))
    elif v < 29.8:
        BUNDLE.location = hw
    elif v < 30.8:
        BUNDLE.location = Vector(hw).lerp(Vector((0.25, 0.95, 0.86)), ss(29.8, 30.8, v))
    elif v < 34.0:
        BUNDLE.location = (0.25, 0.95, 0.86); BUNDLE.rotation_euler = (0, 0.3, 0)
    elif v < 36.0:
        BUNDLE.location = Vector((0.25, 0.95, 0.86)).lerp(Vector((0.05, 0.52, 0.82)), ss(34.0, 36.0, v))
    elif v < 61.0:
        BUNDLE.location = (0.05, 0.52, 0.82); BUNDLE.rotation_euler = (0, 0.3, 0)
    elif v < 62.5:
        BUNDLE.location = Vector((0.05, 0.52, 0.82)).lerp(hw, ss(61.0, 62.5, v))
    elif v < 66.0:
        BUNDLE.location = hw
    elif v < 69.0:
        _back = CAM.matrix_world.translation + CAM.matrix_world.col[2].xyz * 0.30 + Vector((0, 0, -0.32))
        BUNDLE.location = Vector(hw).lerp(_back, ss(66.0, 69.0, v))
    else:
        BUNDLE.location = CAM.matrix_world.translation + CAM.matrix_world.col[2].xyz * 0.30 + Vector((0, 0, -0.32))
    if 26.0 <= v < 66.0: BUNDLE.rotation_euler = (0.15, 0, 0)
    # ---- the broker's paper: in her sleeve until she slides it across (story 43-44)
    if v < 43.0:
        PAPER.location = (0, 0, -5.0)
    elif v < 44.0:
        PAPER.location = Vector((0.10, 1.32, 0.775)).lerp(Vector((0.05, 1.00, 0.775)), ss(43.0, 44.0, v))
    else:
        PAPER.location = (0.05, 1.00, 0.775)
    # ---- window light state + lamp by shot
    WIN_DAY.hide_render = shot not in ('morn', 'hand')
    WIN_DUSK.hide_render = shot != 'plan'
    WIN_NIGHT.hide_render = shot not in ('night', 'stair')
    LAMPFLAME.hide_render = shot != 'night'
    if ENGINE != 'WORKBENCH':
        DAYL[0].data.energy = {'morn': 55.0, 'hand': 55.0, 'plan': 34.0}.get(shot, 0.0)
        DAYL[0].data.color = (1.0, 0.90, 0.78) if shot == 'plan' else (0.96, 0.98, 1.0)
        WINL[0].data.energy = {'morn': 18.0, 'hand': 18.0, 'plan': 12.0}.get(shot, 0.0)
        LAMPL[0].data.energy = 9.0 if shot == 'night' else 0.0
        STAIRL[0].data.energy = 14.0 if shot == 'stair' else 0.0
        DOORL[0].data.energy = 12.0 if shot == 'stair' else 0.0
        BGN[0].inputs[1].default_value = {'morn': 0.45, 'hand': 0.45, 'plan': 0.38, 'night': 0.10, 'stair': 0.08}.get(shot, 0.3)
        SUNL[0].data.energy = {'morn': 0.5, 'hand': 0.5, 'plan': 0.35}.get(shot, 0.03)

def _hands(v, shot):
    def offR(): place_arm(ARM_R, FING_R, False, (0, 0, 0), (0, 0, 0))
    def offL(): place_arm(ARM_L, FING_L, False, (0, 0, 0), (0, 0, 0))
    if shot is None: offR(); offL(); return
    # the POV hands are ALWAYS in frame (Titanic fix): resting low in the frame
    # corners with a gentle handheld sway; the beats below override per side.
    sway_y = 0.005 * math.sin(v * 1.9); sway_x = 0.003 * math.sin(v * 1.3 + 1)
    def restR(): place_arm(ARM_R, FING_R, True, (0.18 + sway_x, -0.44 + sway_y, -0.40), (0.25, 0, 0.06), curl=0.3)
    def restL(): place_arm(ARM_L, FING_L, True, (-0.18 - sway_x, -0.44 + sway_y, -0.40), (0.25, 0, -0.06), curl=0.3)
    restR(); restL()
    if shot == 'hand':
        if 34.0 < v < 38.5:    # both hands come up and take the bundle at the table's edge
            place_arm(ARM_R, FING_R, True, (0.13, -0.32, -0.34), (0.45, 0, 0.08), curl=0.55)
            place_arm(ARM_L, FING_L, True, (-0.13, -0.32, -0.34), (0.45, 0, -0.08), curl=0.55)
    elif shot == 'plan':
        # forearms resting on the table's edge while they talk it through
        place_arm(ARM_R, FING_R, True, (0.17, -0.33, -0.52), (0.10, 0, 0.05), curl=0.25)
        place_arm(ARM_L, FING_L, True, (-0.17, -0.33, -0.52), (0.10, 0, -0.05), curl=0.25)
        if 44.0 < v < 47.0:    # right hand turns the broker's paper over
            place_arm(ARM_R, FING_R, True, (0.10, -0.36, -0.44), (0.55, 0, 0.1), curl=0.3)
    elif shot == 'night':
        if 70.0 < v < 72.2:    # the promise: right hand reached out toward her
            place_arm(ARM_R, FING_R, True, (0.15, -0.38, -0.45), (0.45, 0, 0.1), curl=0.15)
        elif 73.3 < v < 74.5:  # his hand on the door, pushing it open
            place_arm(ARM_R, FING_R, True, (0.24, -0.30, -0.38), (0.35, 0, -0.2), curl=0.2)

# ================================================================== collision check (spom pattern, as Titanic Part 2/3)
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
    out = ARGS[0] if ARGS else '/tmp/fnk1/'
    a = int(ARGS[1]) if len(ARGS) > 1 else 0; b = int(ARGS[2]) if len(ARGS) > 2 else int(Winv(STAIR[1]) * FPS + 0.5)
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
