"""POV Pompeii AD 79 — Part 3 (FINALE): the wait on the shore, the coast road south, the dawn surge, Naples.
Usage: blender -b --factory-startup -P spom3.py -- OUTDIR START END [STEP]   (env ENGINE, RES, CHECK, MP4, NORUN, STILLS)
Modeled strictly on spom2.py: same exec of spom.py (same world edits), same rig calls, set grammar and
camera grammar; new story content, values and keys only. MOVEMENT PASS pacing (Dillon, standing for
Part 2 onward): dense camera keys on every route, NOWV micro-sway in set_cam, gestures on every line.
"""
import os
os.environ['PART'] = '3'
_here3 = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here3, 'spom.py')).read()
_src = _src.replace("\nfinalize_batches()\n", "\n").split("# ================================================================== collision check")[0]
# Part 3 world changes: identical to Part 2's proven edits (street south, gate opening, shore sea/beach)
_src = _src.replace("tb('road', (4.0, 420, 0.4), (0, 70, -0.2), *PAVE)", "tb('road', (4.0, 700, 0.4), (0, -70, -0.2), *PAVE)")
_src = _src.replace("tb('walk', (1.8, 420, 0.75), (sx * 2.9, 70, -0.025), *TUFF)", "tb('walk', (1.8, 440, 0.75), (sx * 2.9, 60, -0.025), *TUFF)")
_src = _src.replace("tb('curb', (0.14, 420, 0.06), (sx * 2.02, 70, 0.35), '#5a5650', rough=0.9)", "tb('curb', (0.14, 440, 0.06), (sx * 2.02, 60, 0.35), '#5a5650', rough=0.9)")
_src = _src.replace("box('rut', (0.09, 420, 0.02), (rx, 70, 0.006), '#1c1b1a', rough=0.9)", "box('rut', (0.09, 700, 0.02), (rx, -70, 0.006), '#1c1b1a', rough=0.9)")
_src = _src.replace("for sxw, syw, lw, ld in ((0, -230, 640, 3),", "for sxw, syw, lw, ld in ((-163.5, -230, 313, 3), (163.5, -230, 313, 3),")
_src = _src.replace("box('beach', (300, 40000, 0.2), (-2100, 0, -0.42), '#b7a483', rough=1.0)", "box('beach', (100, 40000, 0.2), (-2000, 0, -0.42), '#b7a483', rough=1.0)")
_src = _src.replace("box('sea', (16000, 40000, 0.2), (-10200, 0, -0.5), '#2c5f86', rough=0.12)", "box('sea', (16000, 40000, 0.2), (-10100, 0, -1.0), '#1f3f55', rough=0.15)")
_src = _src.replace("for k in range(26):\n    cx = R.uniform(-9000, 9000)", "for k in range(0):\n    cx = R.uniform(-9000, 9000)")
_src = _src.replace("bounds = [-200.0] +", "bounds = [-227.0] +")
__file__ = os.path.join(_here3, 'spom.py')
exec(_src)
HERE = _here3
LINES = json.load(open(os.path.join(HERE, 'pp3lines.json')))
SHORE2, ROAD, DAWN, EPI = (4.6, 26.0), (27.4, 52.0), (53.4, 74.0), (75.4, 87.0)
GY = -230.0          # the Marina Gate on the main street axis (world consistency; not visited in Part 3)

# ================================================================== the gate + outroad (world consistency, as Part 2)
for sx in (-1, 1):
    tb('gatepier', (4.6, 5.0, 10.5), (sx * 4.8, GY, 5.25), '#ffffff', 'pom_tuff.png', 2.0)
tb('gatetop', (14.4, 5.0, 3.0), (0, GY, 10.0), '#ffffff', 'pom_tuff.png', 2.0)
for k in range(9):
    a = math.pi * k / 8; r = 2.5
    box('voussoir', (0.9, 5.0, 0.55), (math.cos(a) * r, GY, 6.0 + math.sin(a) * r), '#7a6e5a', rot=(0, -a + math.pi / 2, 0))
tb('gatefill', (5.0, 5.0, 1.2), (0, GY, 8.9), '#ffffff', 'pom_tuff.png', 2.0)
for sx in (-1, 1):
    for k in range(3): tb('gateside', (12, 12, 7), (sx * (10 + k * 12), GY + 9, 3.5), '#ffffff', PL[R.choice(['cream', 'ochre', 'white'])], 3.0)
    tb('gaterooft', (36, 12.6, 0.4), (sx * 22, GY + 9, 7.2), '#ffffff', TILES, 1.4)
plane_img('gsign', 1.6, 0.53, (-2.62, GY + 2.51, 3.2), (math.pi / 2, 0, 0), 'pom_sign3.png')
for k in range(12): tb('outroad', (5.0, 20, 0.4), (0, GY - 12 - k * 20, -0.2 - k * 0.35), '#ffffff', 'pom_paving.png', 3.0, rot=(0.0175, 0, 0))
for k in range(30):
    sx = R.choice([-1, 1]); y = GY - 14 - k * 8 + R.uniform(-2, 2); hh = R.uniform(1.5, 4.0)
    tb('tomb', (R.uniform(1.5, 3), R.uniform(1.5, 3), hh), (sx * R.uniform(5.5, 9), y, hh / 2 - 0.3 - (GY - y) * -0.0175), '#ffffff', PL['white'], 2.0)

# ================================================================== the shore (Part 2's set, same place an hour later)
HX, HY = -2100.0, -300.0
BZ = -0.32           # beach surface
tb('beach2', (100, 160, 0.4), (HX + 40, HY, BZ - 0.2), '#c8b48e', rough=1.0)
tb('dunes', (60, 160, 2.0), (HX + 95, HY, BZ + 0.6), '#a89470', rough=1.0)
for k in range(12): pine(HX + 110 + R.uniform(0, 30), HY + R.uniform(-80, 80), R.uniform(0.8, 1.1))
for k in range(8):
    tb('warehouse', (8, 14, 5), (HX + 72 + (k % 2) * 10, HY - 60 + k * 15, BZ + 2.5), '#ffffff', PL[R.choice(['cream', 'ochre'])], 3.0)
    tb('whroof', (9, 15, 0.4), (HX + 72 + (k % 2) * 10, HY - 60 + k * 15, BZ + 5.2), '#ffffff', TILES, 1.4)
for k in range(10): box('pierpost', (0.25, 0.25, 2.6), (HX - 6 - k * 3.0, HY + 6, -1.0), '#4a3220')
tb('pier', (31, 2.6, 0.2), (HX - 19, HY + 6, 0.25), '#7a5a3a', rough=0.9)
for k in range(30): box('plank', (0.06, 2.6, 0.02), (HX - 4.5 - k * 1.0, HY + 6, 0.36), '#5a3a22', rough=0.9)
WAVE_RES = 46
def _wave_mesh():
    bm = bmesh.new(); vs = {}
    for i in range(WAVE_RES + 1):
        for j in range(WAVE_RES + 1):
            vs[i, j] = bm.verts.new((HX - 2 - i * 4.0, HY - 90 + j * 4.0, -0.4))
    for i in range(WAVE_RES):
        for j in range(WAVE_RES): bm.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]))
    me = _mesh_from_bm('waves', bm, smooth=True); me.materials.append(mat('#24485f', rough=0.18))
    o = bpy.data.objects.new('waves', me); link(o); return o
WAVES = _wave_mesh()
FOAM = [box('foam', (0.6, R.uniform(3, 8), 0.05), (0, 0, 0), '#d8d8d0', dyn=True, static=False, rough=1.0) for k in range(26)]
FOAMP = [(R.uniform(0, 1), HY + R.uniform(-80, 80), R.uniform(0, 6.28)) for k in range(26)]
RAFT = [sphere('raft', (0.12, 0.12, 0.06), (0, 0, 0), R.choice(['#c8c0b0', '#b0a898', '#d8d0c0']), dyn=True, seg=8, ring=5) for k in range(160)]
RAFTP = [(HX - R.uniform(4, 60), HY + R.uniform(-40, 40), R.uniform(0, 6.28)) for k in range(160)]
def boat(name, big=False):
    g = empty(name); s = 1.6 if big else 1.0
    box('hull', (2.2 * s, 7 * s, 1.0 * s), (0, 0, 0.3 * s), '#5a3a22', g, bevel=0.2, static=False)
    box('hullb', (1.4 * s, 6 * s, 0.4 * s), (0, 0, -0.2 * s), '#3a2416', g, bevel=0.1, static=False)
    box('deck', (1.9 * s, 6.4 * s, 0.06), (0, 0, 0.78 * s), '#8a6a42', g, static=False)
    if big:
        box('mast', (0.2, 0.2, 7), (0, 0.5, 4.2), '#4a3220', g, static=False)
        box('yard', (0.15, 0.15, 5), (0, 0.5, 6.8), '#4a3220', g, rot=(0, math.pi / 2, 0), static=False)
        box('sail', (4.6, 0.05, 3.6), (0, 0.6, 5.0), '#d8ccb0', g, static=False)
    for k in range(4): box('oar', (3.0, 0.08, 0.08), (0, -2 + k * 1.3, 0.6 * s), '#6b4a2c', g, rot=(0, 0.3, 0.2), static=False)
    return g
BOATS = [(boat('ship1', True), HX - 70, HY + 20, 0.0), (boat('ship2', True), HX - 120, HY - 30, 1.0), (boat('ship3', True), HX - 180, HY + 60, 2.0),
         (boat('rowb1'), HX - 22, HY - 14, 3.0), (boat('rowb2'), HX - 34, HY + 18, 4.0)]
BEACHED = boat('beached'); BEACHED.location = (HX + 6, HY - 6, BZ + 0.2); BEACHED.rotation_euler = (0.25, 0.4, 0.3)
for o in BEACHED.children: STATIC.append(o)
for k in range(14): sphere('amphB', (0.17, 0.17, 0.4), (HX + 10 + (k % 5) * 0.4, HY + 10 + (k // 5) * 0.5, BZ + 0.38), '#b06a3a')
for k in range(6): box('crate', (0.7, 0.7, 0.6), (HX + 14 + k * 0.9, HY - 12, BZ + 0.3), '#7a5a3a', bevel=0.03)
FIRES = []
for (fx_, fy_) in ((HX + 16, HY + 7), (HX + 20, HY - 9), (HX + 8, HY + 16)):
    for k in range(6): box('log', (1.0, 0.12, 0.12), (fx_, fy_, BZ + 0.08), '#3a2416', rot=(0, 0, k * 0.5))
    FIRES.append(sphere('bonfire', (0.45, 0.45, 0.6), (fx_, fy_, BZ + 0.45), '#ff8a30', emit=7.0, dyn=True, static=False))
if ENGINE != 'WORKBENCH':
    for f_ in FIRES:
        bpy.ops.object.light_add(type='POINT', location=(f_.location.x, f_.location.y, BZ + 1.4)); o_ = bpy.context.object
        o_.data.energy = 220; o_.data.color = (1.0, 0.55, 0.25); o_.data.shadow_soft_size = 0.6
for k in range(8): box('net', (1.6, 1.2, 0.06), (HX + 18 + R.uniform(-4, 4), HY + R.uniform(-20, 20), BZ + 0.03), '#5a5040', rot=(0, 0, R.uniform(0, 3)))

# ================================================================== the coast road south + the dawn terrace
RX = HX + 30.0                       # coast road centreline x (shore set is the anchor; road runs -Y)
for k in range(34): tb('croad', (5.0, 20, 0.4), (RX, HY - 20 - k * 20, BZ - 0.2), '#ffffff', 'pom_paving.png', 3.0)
tb('rdune', (26, 700, 3.2), (HX + 58, HY - 350, BZ + 0.9), '#a89470', rough=1.0)
for k in range(16):
    sx = R.choice([-1, 1]); y = HY - 40 - k * 40 + R.uniform(-6, 6); hh = R.uniform(1.5, 3.6)
    tb('rtomb', (R.uniform(1.5, 3), R.uniform(1.5, 3), hh), (RX + sx * R.uniform(6.5, 10), y, BZ + hh / 2 - 0.1), '#ffffff', PL['white'], 2.0)
TPOSTS = []
for k in range(9):
    px, py = RX + (4.2 if k % 2 else -4.2), HY - 60 - k * 62
    cyl('tpost', 0.06, 2.4, (px, py, BZ + 1.2), '#4a3220', verts=8)
    TPOSTS.append(sphere('tpostf', (0.11, 0.11, 0.17), (px, py, BZ + 2.55), '#ffb040', emit=8.0, dyn=True, static=False, seg=8, ring=5))
TZ = BZ + 5.5                        # terrace top (high ground at the road's end)
for k in range(6): tb('ramp', (5.0, 14, 0.5 + k * 0.95), (RX + 4, HY - 566 - k * 13, BZ + (0.5 + k * 0.95) / 2 - 0.25), '#ffffff', 'pom_paving.png', 3.0)
tb('terr', (30, 24, 5.5), (RX + 10, HY - 655, BZ + 2.75), '#ffffff', 'pom_tuff.png', 2.0)
tb('terrwall', (24, 0.6, 1.05), (RX + 10, HY - 666.5, TZ + 0.52), '#ffffff', 'pom_tuff.png', 2.0)
tb('terrwallE', (0.6, 18, 0.8), (RX + 24.5, HY - 656, TZ + 0.4), '#ffffff', 'pom_tuff.png', 2.0)
for k in range(7): box('rubble', (R.uniform(0.5, 1.3), R.uniform(0.4, 1.0), R.uniform(0.2, 0.5)), (RX + R.uniform(-2, 22), HY - 648 + R.uniform(-6, 6), TZ + 0.2), '#8a7a5f', rough=1.0)
# the surge cloud: a wall of grey that rolls over the distant town at dawn (seen from miles away)
SURGE = [sphere('surge', (1, 1, 1), (0, 0, -500), R.choice(['#8a847c', '#7a746c', '#9a948c', '#6a645c']), dyn=True, static=False, seg=14, ring=8, rough=1.0) for k in range(14)]
# pumice fall (as Part 2)
FALL = [sphere('fall', (0.03, 0.03, 0.028), (0, 0, 0), R.choice(['#cfc8ba', '#b8b0a2', '#8a8478', '#e0d8ca']), dyn=True, seg=6, ring=4) for k in range(320)]
FALLP = [(R.uniform(-7, 7), R.uniform(-3, 16), R.uniform(0, 1), R.uniform(7, 11)) for k in range(320)]
BIG = [sphere('rock', (0.09, 0.08, 0.07), (0, 0, 0), '#4a4440', dyn=True, seg=8, ring=5) for k in range(14)]

# ================================================================== people for Part 3
def pillow(p, col='#e8e0cc'):
    hs = 1.25 if p.kid else 1.0
    box(p.name + 'pil', (0.36 * hs, 0.32 * hs, 0.11 * hs), (0, 0, 0.215 * hs + 0.03), col, p.head, bevel=0.04)
    box(p.name + 'pilt', (0.04, 0.34 * hs, 0.36 * hs), (0, 0, 0.08), col if col != '#e8e0cc' else '#c8b088', p.head)
pillow(JULIA, '#d8c8a8')
box('livpil', (0.26, 0.23, 0.08), (0, 0, 0.27 + 0.02), '#d8c8b8', LIVIA.head, bevel=0.03)
PHILO = Person('philo', skin='#a06a44', top='#6a7a8a', legs='#a06a44', hair='#b8b0a4', h=0.98, w=1.05, tunic=True, belt='#4a3220', beard='#b8b0a4', hairstyle='bald')
REFUGEE = Person('refugee', skin='#b57a52', top='#6a5a48', legs='#b57a52', hair='#b8b0a4', h=0.97, w=1.0, tunic=True, belt='#3a2a1e', beard='#b8b0a4', hairstyle='bald')
box('refbundle', (0.42, 0.3, 0.5), (0, 0.24, 0.25), '#8a7a5a', REFUGEE.torso, bevel=0.05)
PHILO.who = 'PHILO'; REFUGEE.who = 'REFUGEE'
TORCHES = []
for k in range(12):
    g = empty('torch%d' % k)
    cyl('tstick', 0.025, 0.7, (0, 0, 0), '#4a3220', g, verts=6, static=False)
    sphere('tflame', (0.07, 0.07, 0.12), (0, 0, 0.4), '#ffb040', g, emit=8.0, seg=8, ring=5)
    TORCHES.append(g)
if ENGINE != 'WORKBENCH':
    for l_ in list(W0.node_tree.links):
        if l_.to_node == BGN and l_.to_socket == BGN.inputs[0]: W0.node_tree.links.remove(l_)
    BGN.inputs[0].default_value = (0.05, 0.042, 0.036, 1.0)
    TL = []
    for k in range(6):
        bpy.ops.object.light_add(type='POINT', location=(0, 0, 0)); o = bpy.context.object
        o.data.energy = 60; o.data.color = (1.0, 0.62, 0.28); o.data.shadow_soft_size = 0.15; TL.append(o)
    bpy.ops.object.light_add(type='POINT', location=(0, 0, 0)); CAML = bpy.context.object
    CAML.data.energy = 70; CAML.data.color = (1.0, 0.72, 0.48); CAML.data.shadow_soft_size = 0.8
finalize_batches()

# ================================================================== camera
SHOTS = [(SHORE2[0], SHORE2[1], 'shore2'), (ROAD[0], ROAD[1], 'road'), (DAWN[0], DAWN[1], 'dawn'), (EPI[0], EPI[1], 'epi')]
def shot_of(v):
    for a, b, n in SHOTS:
        if a <= v < b: return n
    return None
SHP3 = [(4.6, HX + 11, HY - 1), (6.2, HX + 12, HY - 2), (7.8, HX + 12.5, HY - 2.5), (9.4, HX + 13, HY - 2), (11.0, HX + 12.5, HY - 3), (12.6, HX + 12, HY - 3.5),
        (14.2, HX + 11.5, HY - 3), (15.8, HX + 11.5, HY - 2), (17.4, HX + 12, HY - 1.5), (19.0, HX + 12.5, HY - 1), (20.6, HX + 13, HY - 2), (22.2, HX + 13.5, HY - 2.5),
        (23.8, HX + 14.5, HY - 3.5), (25.2, HX + 15.5, HY - 4.5), (26.0, HX + 16, HY - 5)]
RDP = [(27.4, RX, HY - 14), (29.0, RX + 0.4, HY - 21), (30.6, RX - 0.4, HY - 29), (32.2, RX + 0.4, HY - 36), (33.8, RX - 0.3, HY - 44), (35.4, RX + 0.3, HY - 51),
       (37.0, RX, HY - 58), (38.6, RX - 0.4, HY - 65), (40.2, RX + 0.4, HY - 72), (41.8, RX - 0.3, HY - 79), (43.4, RX + 0.3, HY - 85), (45.0, RX, HY - 91),
       (46.6, RX - 0.4, HY - 97), (48.2, RX + 0.3, HY - 102), (49.8, RX, HY - 106), (51.0, RX + 0.5, HY - 109), (52.0, RX + 1, HY - 112)]
DWP = [(53.4, RX + 1, HY - 540), (54.8, RX + 2, HY - 556), (56.2, RX + 3.5, HY - 578), (57.6, RX + 5, HY - 600), (59.0, RX + 6.5, HY - 620), (60.4, RX + 8, HY - 636),
       (61.8, RX + 9, HY - 646), (63.2, RX + 9.5, HY - 650), (64.6, RX + 10, HY - 652), (66.0, RX + 10, HY - 653), (67.4, RX + 10, HY - 654), (68.8, RX + 10, HY - 654),
       (70.2, RX + 10.5, HY - 653), (71.6, RX + 10.5, HY - 652), (73.0, RX + 11, HY - 651), (74.0, RX + 11, HY - 651)]
EPP = [(75.4, 5.9, -1.3), (77.0, 5.85, -1.45), (78.6, 5.8, -1.6), (80.2, 5.9, -1.5), (81.8, 6.0, -1.4), (83.4, 5.95, -1.3), (85.0, 5.9, -1.2), (87.0, 5.9, -1.3)]
def path_of(v):
    sh = shot_of(v)
    return {'shore2': SHP3, 'road': RDP, 'dawn': DWP, 'epi': EPP}[sh]
def fwd_dir(v):
    sh = shot_of(v)
    if sh == 'epi': return Vector((1, 0, 0))
    p = path_of(v); a = spath(p, v); b = spath(p, v + 0.25)
    d = Vector((b[0] - a[0], b[1] - a[1], 0))
    if d.length < 1e-3:
        return Vector((-1, 0, 0)) if sh == 'shore2' else Vector((0, -1, 0))
    return d.normalized()
def ground_z3(v, x, y):
    sh = shot_of(v)
    if sh == 'dawn':
        if y >= HY - 559: return BZ
        if y <= HY - 643: return TZ
        return BZ + (TZ - BZ) * (HY - 559 - y) / 84.0
    if sh == 'epi': return FL
    return BZ
def cam3(v):
    sh = shot_of(v); x, y = spath(path_of(v), v)
    walking = (sh == 'road') or (sh == 'dawn' and v < 60.4) or (sh == 'shore2' and v < 7.5)
    bob = 0.026 * math.sin(v * 2 * math.pi * 2.0) if walking else 0.009 * math.sin(v * 1.5) + 0.004 * math.sin(v * 2.7 + 1.0)
    z = ground_z3(v, x, y) + EYE - 0.1
    if sh == 'epi': z = FL + 1.52
    if sh == 'dawn': z += -0.78 * ss(66.6, 67.3, v) * (1 - ss(70.2, 70.9, v))     # the crouch behind the wall
    fd = fwd_dir(v)
    if sh == 'shore2':
        lk = looks(v, [(0, (HX - 70, HY + 20, 3.0)), (5.2, (HX - 52, HY + 16, 2.0)), (7.4, (HX - 38, HY + 12, 1.7)), (9.4, (HX - 30, HY + 10, 1.6)),
                       (11.8, (HX - 26, HY + 7, 1.5)), (13.6, (HX - 32, HY + 9, 1.8)), (15.8, (HX - 62, HY + 17, 2.2)), (17.9, (HX + 14.5, HY - 5.0, BZ + 1.5)),
                       (20.6, (HX - 95, HY + 24, 2.4)), (22.7, (RX + 4, HY - 170, 1.0)), (24.6, (HX + 14.0, HY - 4.0, BZ + 1.5))])
    elif sh == 'road':
        lk = looks(v, [(0, (RX, HY - 200, 0.8)), (29.0, (RX - 0.8, y - 2.4, BZ + 0.95)), (31.8, (RX, y - 14, 1.1)), (34.6, (RX + 2.5, y - 16, 1.2)),
                       (36.4, (RX + 3.4, y - 9, BZ + 1.45)), (39.2, (RX + 3.2, y - 2.0, BZ + 1.4)), (41.8, (RX + 0.5, y - 3.0, BZ + 1.3)),
                       (44.4, (RX, y - 16, 1.0)), (47.2, (RX - 1.5, y - 8, 0.9)), (49.6, (RX - 0.6, y + 1.8, BZ + 0.35)), (51.0, (RX + 2, y - 20, 0.8))])
    elif sh == 'dawn':
        lk = looks(v, [(0, (-1500, 300, 800)), (54.8, (VX + 400, VY - 1800, 700)), (56.6, (VX + 100, VY - 800, 900)), (58.9, (VX, VY, VH + 600)),
                       (60.6, (VX + 300, VY - 2400, 500)), (62.2, (-300, 100, 320)), (64.6, (-100, 60, 260)), (66.9, (RX + 10, HY - 674, TZ + 0.6)),
                       (69.0, (RX + 10, HY - 676, TZ + 0.8)), (70.4, (RX + 11.8, HY - 652, TZ + 1.45)), (72.6, (-300, 100, 300))])
    else:
        lk = looks(v, [(0, (8.8, -3.6, FL + 1.15)), (76.9, (6.4, -3.2, FL + 0.95)), (79.8, (6.6, -3.1, FL + 1.0)), (80.4, (8.3, -4.9, FL + 1.35)),
                       (82.6, (6.5, -3.15, FL + 0.98)), (84.3, (6.1, -2.6, FL + 0.75)), (85.6, (6.5, -3.1, FL + 1.0))])
    s1 = shake(v, 66.8, 1.6, 0.05, 12) if sh == 'dawn' else (0, 0, 0)
    return dict(loc=(x + s1[0], y + s1[1], z + bob + s1[2]), look=lk, lens=21 if sh != 'epi' else 22)
def set_cam(v):
    c = cam3(v); nw = NOWV[0] or 0
    CAM.location = (c['loc'][0] + 0.016 * math.sin(nw * 2.1), c['loc'][1] + 0.013 * math.sin(nw * 1.7 + 1), c['loc'][2] + 0.010 * math.sin(nw * 2.9 + 2))
    lk = (c['look'][0] + 0.07 * math.sin(nw * 0.9 + 0.5), c['look'][1] + 0.07 * math.sin(nw * 0.75 + 2.0), c['look'][2] + 0.035 * math.sin(nw * 1.15 + 1.0))
    CAM.rotation_euler = look_at(c['loc'], lk); CAM.data.lens = c['lens']; return c

# ================================================================== per-frame animation
def rel(v, side, fwd, dz=0.0):
    x, y = spath(path_of(v), v); fd = fwd_dir(v); left = Vector((-fd.y, fd.x, 0))
    p = Vector((x, y, 0)) + fd * fwd + left * side
    return p.x, p.y
def torch_light(k, v): return 1.0 + 0.05 * math.sin(v * 2.3 + k) + 0.03 * math.sin(v * 3.7 + 2 * k)
def animate3(v):
    sh = shot_of(v)
    # ---- the column / umbrella overhead (as Part 2)
    for o, z, r, ox, oy in COL:
        o.hide_render = False; rr = r * (1 + 0.04 * math.sin(v * 0.6 + z))
        o.location = (VX + ox * r + 40 * math.sin(v * 0.2 + z * 0.01), VY + oy * r, VH - 40 + z + 60 * math.sin(v * 0.4 + z)); o.scale = (rr, rr, rr * 0.9)
    for o, a, rf, dz, sc in UMB:
        o.hide_render = True
    if ENGINE != 'WORKBENCH':
        if sh == 'epi':
            SUN.data.energy = 2.4; SUN.data.color = (1.0, 0.85, 0.66); BGN.inputs[1].default_value = 1.8
        elif sh == 'dawn':
            e = 0.25 + 0.75 * ss(53.4, 60.0, v); e *= 1 - 0.45 * ss(62.0, 66.8, v)
            SUN.data.energy = e; SUN.data.color = (1.0, 0.8, 0.6); BGN.inputs[1].default_value = 0.9
        elif sh == 'road':
            SUN.data.energy = 0.22; SUN.data.color = (0.9, 0.7, 0.55); BGN.inputs[1].default_value = 0.9
        else:
            SUN.data.energy = 0.5; SUN.data.color = (1.0, 0.78, 0.58); BGN.inputs[1].default_value = 1.0
    # ---- falling pumice + bigger stones (not indoors)
    cx, cy = spath(path_of(v), v); fd = fwd_dir(v); left = Vector((-fd.y, fd.x, 0))
    gz = ground_z3(v, cx, cy)
    if sh != 'epi':
        for o, (ox, oy, ph, spd) in zip(FALL, FALLP):
            h = 9.0; z = (h - ((v * spd + ph * h) % h))
            p = Vector((cx, cy, 0)) + left * ox + fd * oy
            o.location = (p.x, p.y, gz + z - 0.5); o.hide_render = False
        for k, o in enumerate(BIG):
            t0 = 6.0 + k * 4.6; t = v - t0
            o.hide_render = not (0 <= t < 1.6)
            if not o.hide_render:
                p = Vector((cx, cy, 0)) + left * (2.2 * (1 if k % 2 else -1)) + fd * (3.5 + k % 3)
                o.location = (p.x, p.y, max(gz + 0.05, gz + 9 - 9.8 * t * t / 2 * 1.2)); o.rotation_euler = (t * 4, t * 3, 0)
    else:
        for o in FALL + BIG: o.hide_render = True
    # ---- the surge over the town (dawn only, watched from miles away)
    u = ss(61.5, 71.5, v) if sh == 'dawn' else 0.0
    for k, o in enumerate(SURGE):
        if u <= 0: o.hide_render = True; continue
        o.hide_render = False
        f = k / (len(SURGE) - 1)
        px = L(VX + 500, 300, u * (0.55 + 0.45 * f)) + (f - 0.5) * 2600 * u
        py = L(VY - 1500, 150, u * (0.55 + 0.45 * f)) + 300 * math.sin(k * 2.3)
        s = (500 + 1500 * u) * (0.7 + 0.5 * ((k * 37) % 10) / 10)
        o.location = (px, py, 150 + 130 * math.sin(k * 1.7)); o.scale = (s, s * 0.8, s * 0.32)
    # ---- the sea (shore only): swell, foam, rafts, and ship1's failed approach
    if sh == 'shore2':
        me = WAVES.data
        for k, vv in enumerate(me.vertices):
            i, j = divmod(k, WAVE_RES + 1)
            x0 = HX - 2 - i * 4.0; y0 = HY - 90 + j * 4.0
            dist = HX - x0
            h = 0.45 * math.sin(dist * 0.35 - v * 2.2 + y0 * 0.03) + 0.25 * math.sin(dist * 0.9 + v * 1.7 + y0 * 0.11)
            h *= min(1, dist / 12)
            vv.co = (x0, y0, -0.42 + h)
        me.update()
        for o, (uu, fy, ph) in zip(FOAM, FOAMP):
            xx = HX - 2 - ((v * 3.0 + uu * 30) % 30)
            o.location = (xx, fy, -0.2 + 0.15 * math.sin(v * 2 + ph)); o.hide_render = False
        for o, (rx, ry, ph) in zip(RAFT, RAFTP):
            o.location = (rx + 0.5 * math.sin(v * 0.8 + ph), ry, -0.3 + 0.35 * math.sin((HX - rx) * 0.35 - v * 2.2 + ph * 0.1)); o.hide_render = False
        for gi, (g, bx, by, ph) in enumerate(BOATS):
            if gi == 0:     # the one boat that tries: in by 13.5, turned away by 16, gone by 24
                ax = spath([(4.6, 0.0), (13.5, 38.0), (16.0, 40.0), (24.0, -55.0), (26.0, -60.0)], v)[0]
                yaw = ph + sched(v, [(0, 0.0), (13.5, 0.0), (16.5, 2.4), (24.0, 2.9)], 0.8, True)
                g.location = (bx + ax + 3 * math.sin(v * 0.3 + ph), by + 4 * math.sin(v * 0.23 + ph), -0.1 + 0.9 * math.sin(v * 1.3 + ph))
                g.rotation_euler = (0.25 * math.sin(v * 1.1 + ph), 0.18 * math.sin(v * 0.9 + ph), yaw + 0.2 * math.sin(v * 0.4))
            else:
                g.location = (bx + 3 * math.sin(v * 0.3 + ph), by, -0.1 + 0.9 * math.sin(v * 1.3 + ph)); g.rotation_euler = (0.25 * math.sin(v * 1.1 + ph), 0.18 * math.sin(v * 0.9 + ph), ph + 0.2 * math.sin(v * 0.4))
    else:
        for o in FOAM + RAFT: o.hide_render = True
    # ---- family + cast
    face = math.atan2(fd.x, -fd.y)
    crouch = ss(66.6, 67.3, v) * (1 - ss(70.2, 70.9, v)) if sh == 'dawn' else 0.0
    if sh == 'shore2':
        walking = v < 7.5
        lx, ly = rel(v, -0.85, 1.0); JX, JY = rel(v, 1.2, 2.3)
        LIVIA.pose(v, lx, ly, face, z=BZ, mode='walk' if walking else 'idle', speed=1.25,
                   point=sched(v, [(0, 0.0), (5.4, 0.8), (8.2, 0.0)], 0.3), panic=sched(v, [(0, 0.0), (13.6, 0.7), (16.4, 0.0)], 0.4))
        JULIA.pose(v, JX, JY, face, z=BZ, mode='walk' if walking else 'idle', speed=1.2,
                   wave=sched(v, [(0, 0.0), (5.2, 0.9), (8.6, 0.0)], 0.3), point=sched(v, [(0, 0.0), (13.5, 0.7), (16.2, 0.0)], 0.3),
                   panic=sched(v, [(0, 0.0), (13.6, 0.5), (16.4, 0.0)], 0.4))
        PHILO.pose(v, HX + 14.5, HY - 5.0, yaw_to(1, 0.1), z=BZ, point=sched(v, [(0, 0.0), (5.4, 0.8), (8.4, 0.0), (17.9, 0.9), (20.6, 0.0)], 0.3),
                   wave=sched(v, [(0, 0.0), (5.2, 1.0), (8.2, 0.0)], 0.3), panic=0.4)
        REFUGEE.pose(v, 30, 3100, 0)
        fx, fy = rel(v, 0.3, 2.4)
        FELIX.z = BZ; FELIX.pose(v, fx, fy, face, mode='idle', bark=1.0 if 13.4 < v < 14.8 else 0.0)
    elif sh == 'road':
        lx, ly = rel(v, -0.85, 1.35); JX, JY = rel(v, 1.05, 2.3)
        LIVIA.pose(v, lx, ly, face, z=ground_z3(v, lx, ly) - 0.05, mode='walk', speed=1.1, reachL=0.7,
                   tilt=sched(v, [(0, 0.0), (28.6, 0.4), (31.4, 0.0), (49.4, 0.3), (51.6, 0.0)], 0.5))
        JULIA.pose(v, JX, JY, face + sched(v, [(0, 0.0), (41.6, -0.9), (44.2, 0.0)], 0.5), z=ground_z3(v, JX, JY) - 0.05, mode='walk', speed=1.15,
                   reach=sched(v, [(0, 0.0), (41.8, 0.5), (44.0, 0.0)], 0.3))
        px, py = rel(v, -2.0, -1.6)
        PHILO.pose(v, px, py, face, z=ground_z3(v, px, py) - 0.05, mode='walk', speed=1.1)
        TORCHES[0].parent = PHILO.hand; TORCHES[0].location = (0, 0, 0.12); TORCHES[0].rotation_euler = (0.3, 0, 0)
        rp = spath([(27.4, RX + 3.4, HY - 95), (52.0, RX + 3.4, HY + 25)], v)
        REFUGEE.pose(v, rp[0], rp[1], yaw_to(0, 1), z=BZ - 0.05, mode='walk', speed=1.0,
                     point=sched(v, [(0, 0.0), (37.2, 0.7), (39.6, 0.0)], 0.3))
        fx, fy = rel(v, 0.15 + 0.5 * math.sin(v * 0.7), 2.6 + 0.5 * math.sin(v * 0.5))
        FELIX.z = ground_z3(v, fx, fy) - 0.05; FELIX.pose(v, fx, fy, face, mode='run')
    elif sh == 'dawn':
        walking = v < 60.4
        lx, ly = rel(v, -0.75, 1.25); JX, JY = rel(v, -1.7, 1.9)
        LIVIA.pose(v, lx, ly, face, z=ground_z3(v, lx, ly) - 0.05, mode='walk' if walking else 'idle', speed=1.15, reachL=0.7,
                   reach=sched(v, [(0, 0.0), (66.8, 0.6), (70.2, 0.0)], 0.3), bend=0.55 * crouch)
        JULIA.pose(v, JX, JY, face, z=ground_z3(v, JX, JY) - 0.05, mode='walk' if walking else 'idle', speed=1.15,
                   point=sched(v, [(0, 0.0), (62.2, 0.8), (65.4, 0.0)], 0.3), bend=0.55 * crouch, panic=sched(v, [(0, 0.0), (62.2, 0.6), (66.0, 0.0)], 0.4))
        px, py = rel(v, 1.9, 1.1)
        PHILO.pose(v, px, py, face + sched(v, [(0, 0.0), (54.6, -0.8), (57.6, 0.0)], 0.5), z=ground_z3(v, px, py) - 0.05, mode='walk' if walking else 'idle', speed=1.1,
                   point=sched(v, [(0, 0.0), (54.8, 0.9), (57.8, 0.0)], 0.3), bend=0.55 * crouch)
        REFUGEE.pose(v, 30, 3100, 0)
        fx, fy = rel(v, 0.4, 0.9)
        FELIX.z = ground_z3(v, fx, fy) - 0.05; FELIX.pose(v, fx, fy, face, mode='idle', bark=1.0 if 66.8 < v < 68.0 else 0.0)
    else:   # epi: the new bakery in Naples
        lp = spath([(75.4, 4.75, -3.9), (78.2, 6.55, -3.15), (87.0, 6.55, -3.15)], v)
        LIVIA.pose(v, lp[0], lp[1], yaw_to(-1, 0.15), z=FL, mode='walk' if v < 78.2 else 'idle', speed=0.9,
                   wave=sched(v, [(0, 0.0), (76.9, 0.5), (78.6, 0.0)], 0.3))
        TABLET_L.hide_render = False; TABLET_L.parent = LIVIA.hand; TABLET_L.location = (0, 0.02, 0.05); TABLET_L.rotation_euler = (0.9, 0, 0.2)
        JULIA.pose(v, 8.3, -4.9, yaw_to(-1, -0.3), z=FL, mode='idle', reach=sched(v, [(0, 0.0), (80.4, 0.4), (83.4, 0.0)], 0.3))
        PHILO.pose(v, 30, 3200, 0); REFUGEE.pose(v, 30, 3300, 0)
        FELIX.z = FL; FELIX.pose(v, 5.1, -0.5, yaw_to(0, -1), mode='idle')
    if sh != 'epi': TABLET_L.hide_render = True
    for p in (SECUNDUS, AURELIA, GAIUS): p.pose(v, 30, 3400, 0)
    DONKEY.pose(v, 30, 3500, 0)
    for (g, m), *_ in CARTS: g.location = (0, 3600, 0)
    # ---- crowd: waiting on the beach, streaming south on the road, a few on the climb
    for i, d in enumerate(CROWD):
        p = d['p']
        if sh == 'shore2':
            if i < 80:
                ang = i * 2.4; rr = 5 + (i % 13) * 1.9
                px = HX + 4 + math.cos(ang) * rr * 0.8; py = HY + math.sin(ang) * rr * 1.6
                if px > HX + 7 and abs(py - HY) < 5: py = HY + (5.5 if py >= HY else -5.5)
                wade = px < HX + 1
                p.pose(v, px, py, yaw_to(-1, 0.2 * math.sin(i)) if i % 3 else yaw_to(1, 0), z=BZ - (0.35 if wade else 0.0),
                       mode='walk' if i % 5 == 0 else 'idle', speed=0.6, point=1.0 if i % 7 == 0 else 0.0, panic=1.0 if i % 4 == 0 else 0.0,
                       tilt=0.4 if i % 6 == 0 else 0.0)
            else: p.pose(v, 0, 4000 + i, 0)
        elif sh == 'road':
            lane = RX - 1.6 if i % 2 else RX + 1.8
            yy = HY + 30 - ((i * 7.3 + 3.4 * (v - 27.4)) % 150)
            p.pose(v, lane + 0.15 * math.sin(i), yy, yaw_to(0.05 * math.sin(v + i), -1), z=BZ - 0.05, mode='walk', speed=1.05,
                   panic=1.0 if i % 4 == 0 else 0.0, look=0.6 * ss(0.4, 0.9, math.sin(v * 0.7 + i)) if i % 6 == 0 else 0.0)
        elif sh == 'dawn':
            if i < 10:
                p.pose(v, RX + (i % 3) - 1, HY - 500 - i * 13, yaw_to(0, -1), z=BZ - 0.05, mode='walk', speed=0.9)
            else: p.pose(v, 0, 4000 + i, 0)
        else:
            p.pose(v, 0, 4000 + i, 0)
    # ---- torches in hands on the road (one rides with Philo, the rest with crowd carriers)
    if sh == 'road':
        carriers = [CROWD[i]['p'] for i in (0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 1)]
        for k, g in enumerate(TORCHES[1:]):
            g.parent = carriers[k].hand; g.location = (0, 0, 0.12); g.rotation_euler = (0.3, 0, 0)
    for k, g in enumerate(TORCHES): g.scale = (1, 1, torch_light(k, v))
    if ENGINE != 'WORKBENCH':
        for k, L_ in enumerate(TL):
            if L_.parent is None: L_.parent = TORCHES[k]; L_.location = (0, 0, 0.5)
            L_.data.energy = (60 if sh in ('road', 'dawn') else 12) * torch_light(k, v)
        CAML.location = (cx + fd.x * 1.2, cy + fd.y * 1.2, gz + 2.6)
        CAML.data.energy = 70 if sh != 'epi' else 25
    _hands3(v, sh)

def _hands3(v, sh):
    TABLET_H.hide_render = True; hide_tree(PEEL, True); hide_tree(LOAF_H, True)
    for o_ in (TABLET_T, JAR): o_.hide_render = True
    hide_tree(LOAF_A, True)
    for o_ in DUST + PUMICE: o_.hide_render = True
    place_arm(ARM_R, FING_R, True, (0.26, -0.56, -0.44), (0.45, 0, 0.5), curl=0.9)
    point = (sh == 'shore2' and 22.6 < v < 25.4) or (sh == 'dawn' and 54.6 < v < 57.4)   # "South. Now." / "Up here!"
    if point:
        place_arm(ARM_L, FING_L, True, (-0.16, -0.30, -0.52), (1.35, 0, -0.15), curl=0.1)
    else:
        place_arm(ARM_L, FING_L, True, (-0.14, -0.22, -0.50), (1.25, 0, -0.2), curl=0.35)

# ================================================================== collision check
_BVH3 = None
def bvh3():
    global _BVH3
    if _BVH3 is None:
        dg = bpy.context.evaluated_depsgraph_get(); verts = []; polys = []
        for o in STATIC:
            if o.type != 'MESH' or o.hide_render or o.dimensions.length > 3000: continue
            oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = o.matrix_world; off = len(verts)
            verts += [mw @ vv.co for vv in me.vertices]; polys += [[off + i for i in p.vertices] for p in me.polygons]
            oe.to_mesh_clear()
        _BVH3 = BVHTree.FromPolygons(verts, polys)
    return _BVH3
CHARS3 = [JULIA, LIVIA, PHILO, REFUGEE]
def check3(frames):
    bad = []; prev = None; prevshot = None
    for f in frames:
        NOWV[0] = f / FPS; v = W(NOWV[0]); sh = shot_of(v)
        if not sh: prev = None; continue
        animate3(v); set_cam(v); bpy.context.view_layer.update()
        p = CAM.matrix_world.translation.copy(); tr = bvh3()
        hit = tr.find_nearest(p)
        if hit[0] is not None and hit[3] < 0.12: bad.append((f, sh, 'near', round(hit[3], 3)))
        if prev is not None and prevshot == sh:
            d = p - prev
            if d.length > 1e-4:
                h = tr.ray_cast(prev, d.normalized(), d.length)
                if h[0] is not None: bad.append((f, sh, 'cross', round(h[3], 3)))
        for per in CHARS3 + [d['p'] for d in CROWD]:
            for part in (per.head, per.torso, per.hip):
                if (part.matrix_world.translation - p).length < 0.32: bad.append((f, sh, 'body:' + per.name, round((part.matrix_world.translation - p).length, 2)))
        if (FELIX.body.matrix_world.translation - p).length < 0.4: bad.append((f, sh, 'felix', 0))
        for per in (JULIA, LIVIA):
            if per.root.location.x > 2000: continue
            g = ground_z3(v, per.root.location.x, per.root.location.y)
            off = 0.05 if sh in ('road', 'dawn') else 0.0
            if abs(per.root.location.z - (g - off)) > 0.05: bad.append((f, sh, 'float:' + per.name, round(per.root.location.z - (g - off), 3)))
        prev = p.copy(); prevshot = sh
    return bad

# ================================================================== main
if __name__ == '__main__' and not os.environ.get('NORUN'):
    out = ARGS[0] if ARGS else '/tmp/fpom3/'
    a = int(ARGS[1]) if len(ARGS) > 1 else int(SHORE2[0] * FPS); b = int(ARGS[2]) if len(ARGS) > 2 else int(87.0 * FPS)
    step = int(ARGS[3]) if len(ARGS) > 3 else 1
    os.makedirs(out, exist_ok=True)
    if os.environ.get('MP4'):
        _last = [None]
        def _h(scene, *args):
            NOWV[0] = scene.frame_current / FPS; v = W(NOWV[0])
            if shot_of(v): animate3(v); set_cam(v); _last[0] = v
            elif _last[0] is not None: animate3(_last[0]); set_cam(_last[0])
            else: animate3(SHORE2[0]); set_cam(SHORE2[0])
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
    if os.environ.get('STILLS'):
        frames = sorted({int(round(Winv(float(t)) * FPS)) for t in os.environ['STILLS'].split(',')})
        frames = [f for f in frames if shot_of(W(f / FPS))]
    else:
        frames = [f for f in range(a, b, step) if shot_of(W(f / FPS))]
    if os.environ.get('CHECK'):
        bad = check3(frames)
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
        animate3(v); set_cam(v)
        S.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        print('FRAME', f, round(time.time() - t0, 2), flush=True)
