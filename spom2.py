"""POV Pompeii AD 79 — Part 2: the run for the harbor. Lucius (fictional), Julia, Livia, Felix.
Usage: blender -b --factory-startup -P spom2.py -- OUTDIR START END [STEP]   (env ENGINE, RES, CHECK, MP4, NORUN)
MOVEMENT PASS revision (2026-12-01, Dillon-approved trial): camera VALUES + gesture timing only —
denser position/look keys on the same routes, stronger micro-sway + look drift in set_cam, raised
shore idle bob, and added gesture schedules on the rig's existing pose parameters. Same story,
beats, lines, frame defaults and LINES/WARP contract; ppom2comp.py works unchanged.
"""
import os
os.environ['PART'] = '2'
_here2 = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here2, 'spom.py')).read()
_src = _src.replace("\nfinalize_batches()\n", "\n").split("# ================================================================== collision check")[0]
# Part 2 world changes: the street continues south to the Marina Gate; the town wall gets a gate opening
_src = _src.replace("tb('road', (4.0, 420, 0.4), (0, 70, -0.2), *PAVE)", "tb('road', (4.0, 700, 0.4), (0, -70, -0.2), *PAVE)")
_src = _src.replace("tb('walk', (1.8, 420, 0.75), (sx * 2.9, 70, -0.025), *TUFF)", "tb('walk', (1.8, 440, 0.75), (sx * 2.9, 60, -0.025), *TUFF)")
_src = _src.replace("tb('curb', (0.14, 420, 0.06), (sx * 2.02, 70, 0.35), '#5a5650', rough=0.9)", "tb('curb', (0.14, 440, 0.06), (sx * 2.02, 60, 0.35), '#5a5650', rough=0.9)")
_src = _src.replace("box('rut', (0.09, 420, 0.02), (rx, 70, 0.006), '#1c1b1a', rough=0.9)", "box('rut', (0.09, 700, 0.02), (rx, -70, 0.006), '#1c1b1a', rough=0.9)")
_src = _src.replace("for sxw, syw, lw, ld in ((0, -230, 640, 3),", "for sxw, syw, lw, ld in ((-163.5, -230, 313, 3), (163.5, -230, 313, 3),")
_src = _src.replace("box('beach', (300, 40000, 0.2), (-2100, 0, -0.42), '#b7a483', rough=1.0)", "box('beach', (100, 40000, 0.2), (-2000, 0, -0.42), '#b7a483', rough=1.0)")
_src = _src.replace("box('sea', (16000, 40000, 0.2), (-10200, 0, -0.5), '#2c5f86', rough=0.12)", "box('sea', (16000, 40000, 0.2), (-10100, 0, -1.0), '#1f3f55', rough=0.15)")
_src = _src.replace("for k in range(26):\n    cx = R.uniform(-9000, 9000)", "for k in range(0):\n    cx = R.uniform(-9000, 9000)")
_src = _src.replace("bounds = [-200.0] +", "bounds = [-227.0] +")
__file__ = os.path.join(_here2, 'spom.py')
exec(_src)
HERE = _here2
LINES = json.load(open(os.path.join(HERE, 'pp2lines.json')))
STRA, GATE, SHORE = (4.6, 27.0), (28.4, 48.0), (49.4, 70.4)
GY = -230.0          # the Marina Gate on the main street axis

# ================================================================== the gate, the plaza inside it, the road down to the shore
for sx in (-1, 1):
    tb('gatepier', (4.6, 5.0, 10.5), (sx * 4.8, GY, 5.25), '#ffffff', 'pom_tuff.png', 2.0)
tb('gatetop', (14.4, 5.0, 3.0), (0, GY, 10.0), '#ffffff', 'pom_tuff.png', 2.0)
for k in range(9):   # the vault
    a = math.pi * k / 8; r = 2.5
    box('voussoir', (0.9, 5.0, 0.55), (math.cos(a) * r, GY, 6.0 + math.sin(a) * r), '#7a6e5a', rot=(0, -a + math.pi / 2, 0))
tb('gatefill', (5.0, 5.0, 1.2), (0, GY, 8.9), '#ffffff', 'pom_tuff.png', 2.0)
for sx in (-1, 1):
    for k in range(3): tb('gateside', (12, 12, 7), (sx * (10 + k * 12), GY + 9, 3.5), '#ffffff', PL[R.choice(['cream', 'ochre', 'white'])], 3.0)
    tb('gaterooft', (36, 12.6, 0.4), (sx * 22, GY + 9, 7.2), '#ffffff', TILES, 1.4)
plane_img('gsign', 1.6, 0.53, (-2.62, GY + 2.51, 3.2), (math.pi / 2, 0, 0), 'pom_sign3.png')
for k in range(12): tb('outroad', (5.0, 20, 0.4), (0, GY - 12 - k * 20, -0.2 - k * 0.35), '#ffffff', 'pom_paving.png', 3.0, rot=(0.0175, 0, 0))
for k in range(30):   # tombs along the road outside the gate (Pompeii's road of tombs)
    sx = R.choice([-1, 1]); y = GY - 14 - k * 8 + R.uniform(-2, 2); hh = R.uniform(1.5, 4.0)
    tb('tomb', (R.uniform(1.5, 3), R.uniform(1.5, 3), hh), (sx * R.uniform(5.5, 9), y, hh / 2 - 0.3 - (GY - y) * -0.0175), '#ffffff', PL['white'], 2.0)

# ================================================================== the shore: beach, wild sea, boats, pumice rafts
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
# wave surface near shore: a displaced grid (animated per frame)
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

# ================================================================== pumice everywhere: rising layer on the ground, stones falling
mat('#ffffff', img='pom_pumice.png', tile=1.2)
PDEP = 0.30
box('pumroad', (4.04, 700, PDEP), (0, -70, PDEP / 2), '#ffffff', img='pom_pumice.png', tile=1.2, rough=1.0, static=False)
for sx in (-1, 1): box('pumwalk', (1.8, 440, PDEP), (sx * 2.9, 60, FL + PDEP / 2), '#ffffff', img='pom_pumice.png', tile=1.2, rough=1.0, static=False)
for k in range(12): box('pumout', (5.04, 20, 0.2), (0, GY - 12 - k * 20, -k * 0.35 + 0.06), '#ffffff', img='pom_pumice.png', tile=1.2, rough=1.0, rot=(0.0175, 0, 0), static=False)
for sx in (-1, 1):   # drifts against the walls
    for k in range(40):
        y = R.uniform(-225, 60)
        if any(abs(y - cy) < 3 for cy in CROSS_Y): continue
        sphere('drift', (0.5, R.uniform(1.5, 4), 0.3), (sx * (FXF - 0.2), y, FL + 0.15), '#b8b0a2', seg=10, ring=5, rough=1.0)
FALL = [sphere('fall', (0.03, 0.03, 0.028), (0, 0, 0), R.choice(['#cfc8ba', '#b8b0a2', '#8a8478', '#e0d8ca']), dyn=True, seg=6, ring=4) for k in range(320)]
FALLP = [(R.uniform(-7, 7), R.uniform(-3, 16), R.uniform(0, 1), R.uniform(7, 11)) for k in range(320)]
BIG = [sphere('rock', (0.09, 0.08, 0.07), (0, 0, 0), '#4a4440', dyn=True, seg=8, ring=5) for k in range(14)]

# the balcony / roof collapse on the street at 25 s (ahead on the left)
COLL_T = 24.9; COLL_Y = -46.0
COLL = []
for k in range(16):
    o = box('debris', (R.uniform(0.5, 1.6), R.uniform(0.4, 1.2), R.uniform(0.08, 0.2)), (0, 0, 0), R.choice(['#a24a2a', '#8a3a22', '#6b4a2c', '#c8b088']), dyn=True, static=False)
    COLL.append((o, R.uniform(-0.8, 0.8), R.uniform(-1.5, 1.5), R.uniform(4.6, 6.6), R.uniform(-3, 3), R.uniform(0.0, 0.25)))
DUSTC = [sphere('dustc', (1, 1, 1), (0, 0, 0), '#9a9288', dyn=True, seg=12, ring=8, rough=1.0) for k in range(12)]
for o in DUSTC: o.hide_render = True

# ================================================================== people for Part 2
def pillow(p, col='#e8e0cc'):
    hs = 1.25 if p.kid else 1.0
    box(p.name + 'pil', (0.36 * hs, 0.32 * hs, 0.11 * hs), (0, 0, 0.215 * hs + 0.03), col, p.head, bevel=0.04)
    box(p.name + 'pilt', (0.04, 0.34 * hs, 0.36 * hs), (0, 0, 0.08), col if col != '#e8e0cc' else '#c8b088', p.head)
pillow(JULIA, '#d8c8a8'); pillow(GAIUS)
box('livpil', (0.26, 0.23, 0.08), (0, 0, 0.27 + 0.02), '#d8c8b8', LIVIA.head, bevel=0.03)
RUFUS = Person('rufus', skin='#c48a5c', top='#8a3a2a', legs='#c48a5c', hair='#2a1b12', h=1.03, w=1.1, tunic=True, belt='#3a2a1e', beard='#2a1b12', shoes='#3a2a1e')
box('rufhelm', (0.36, 0.38, 0.16), (0, 0, 0.2), '#8a8478', RUFUS.head, bevel=0.06)
PHILO = Person('philo', skin='#a06a44', top='#6a7a8a', legs='#a06a44', hair='#b8b0a4', h=0.98, w=1.05, tunic=True, belt='#4a3220', beard='#b8b0a4', hairstyle='bald')
RUFUS.who = 'RUFUS'; PHILO.who = 'PHILO'
for d in CROWD:
    if R.random() < 0.55: pillow(d['p'], R.choice(['#e8e0cc', '#d8c8a8', '#c8b088', '#e8d0d0', '#b0a898']))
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
SHOTS = [(STRA[0], STRA[1], 'stra'), (GATE[0], GATE[1], 'gate'), (SHORE[0], SHORE[1], 'shore')]
def shot_of(v):
    for a, b, n in SHOTS:
        if a <= v < b: return n
    return None
def DEPTH(v): return PDEP
SAP = [(4.6, 2.9, 2.6), (6.0, 2.2, -0.6), (7.4, 1.1, -3.4), (10.8, 1.08, -10.7), (14.2, 1.06, -17.9), (17.6, 1.04, -25.2), (21.0, 1.02, -32.5), (25.0, 1.0, -41.0), (26.0, 1.0, -42.4), (27.0, 1.0, -43.4)]
GAP = [(28.4, 1.0, -206.0), (31.2, 1.0, -209.5), (34.0, 1.0, -213.0), (36.8, 0.9, -216.5), (38.6, 0.9, -218.0), (41.6, 0.9, -224.0), (44.0, 0.8, -233.5), (46.0, 0.75, -238.2), (48.0, 0.7, -243.0)]
SHP = [(49.4, HX + 26, HY - 4), (52.6, HX + 18, HY - 2), (55.0, HX + 15.5, HY - 3.4), (57.6, HX + 13.8, HY - 0.6), (60.0, HX + 12, HY - 1), (62.0, HX + 11.4, HY - 1.8), (64.0, HX + 11, HY - 1), (67.2, HX + 10.8, HY - 1.2), (70.4, HX + 10.5, HY - 0.5)]
def path_of(v):
    sh = shot_of(v)
    return {'stra': SAP, 'gate': GAP, 'shore': SHP}[sh]
def fwd_dir(v):
    p = path_of(v); a = spath(p, v); b = spath(p, v + 0.25)
    d = Vector((b[0] - a[0], b[1] - a[1], 0))
    if d.length < 1e-3:
        return Vector((0, -1, 0)) if shot_of(v) != 'shore' else Vector((-1, 0, 0))
    return d.normalized()
def ground_z(v, x, y):
    sh = shot_of(v)
    if sh == 'shore': return BZ
    if y < GY - 2: return (y - (GY - 12)) * 0.0175 + 0.05
    return (FL if abs(x) > 2.0 else 0.0) + DEPTH(v) if abs(x) < 3.8 else FL
def cam2(v):
    sh = shot_of(v); x, y = spath(path_of(v), v)
    walking = True
    if sh == 'shore': walking = v < 52.6
    bob = 0.026 * math.sin(v * 2 * math.pi * 2.0) if walking else 0.009 * math.sin(v * 1.5) + 0.004 * math.sin(v * 2.7 + 1.0)
    z = ground_z(v, x, y) + EYE - 0.1
    fd = fwd_dir(v)
    if sh == 'stra':
        lst = [(0, (x + fd.x * 10, y + fd.y * 10, 1.2)), (4.6, (1.5, -10, 1.5))]
        lk = looks(v, [(0, (2.0, -9.0, FL + 1.2)), (5.0, (2.4, -1.8, FL + 1.0)), (6.8, (1.0, -18.0, 1.6)), (8.6, (2.2, -11.5, FL + 1.45)), (11.5, (0.5, -10.0, 0.9)),
                       (12.9, (1.6, -18.0, FL + 1.35)), (14.2, (1.0, -40.0, 3.0)), (17.4, (-2.9, -20.0, FL + 1.6)), (19.3, (0.8, -31.5, 2.2)), (20.8, (-2.6, -22.0, FL + 1.5)), (22.9, (-2.7, -38.0, FL + 1.55)), (24.6, (-3.0, COLL_Y, 3.5)),
                       (25.7, (-1.5, COLL_Y + 2, 1.2)), (26.2, (1.0, -80, 2.0))])
        lk = (lk[0], lk[1] if lk[1] < y - 1.5 or v < 7 else y - 6.0, lk[2])
    elif sh == 'gate':
        lk = looks(v, [(0, (0.4, GY, 6.0)), (29.0, (1.8, y - 1.6, 1.4)), (30.2, (-2.8, GY + 3.5, FL + 1.5)), (31.6, (-1.0, GY - 4, 2.0)), (33.0, (0.6, y - 2.2, 0.8)),
                       (34.0, (-0.4, GY + 2.5, 1.9)), (36.6, (2.0, GY + 30, 1.0)), (38.6, (0.2, y - 1.6, 1.0)), (39.8, (1.4, y - 3.0, 1.3)), (41.4, (0.5, GY - 30, 1.5)),
                       (44.2, (-3, GY - 200, -2.0)), (46.6, (2.2, y - 2.0, 1.4))])
    else:
        lk = looks(v, [(0, (HX - 60, HY, 3.0)), (49.9, (HX + 12.0, HY - 2.2, BZ + 1.6)), (51.6, (HX + 30, HY + 26, BZ + 1.2)), (53.4, (HX - 40, HY + 20, 1.0)),
                       (55.0, (HX + 12.5, HY - 1.4, BZ + 1.5)), (56.0, (HX + 12.0, HY - 2.2, BZ + 1.6)), (57.4, (HX - 14, HY, -0.6)), (58.9, (HX - 30, HY - 6, -0.4)), (60.0, (HX + 10.6, HY + 1.6, BZ + 1.4)),
                       (62.9, (HX + 10.2, HY - 0.9, BZ + 0.9)), (64.8, (VX, VY, VH + 2500)), (66.2, (HX + 11.5, HY + 0.8, BZ + 1.3)), (67.5, (HX - 80, HY - 10, 2.0))])
    s1 = shake(v, COLL_T + 0.1, 1.0, 0.04, 14)
    return dict(loc=(x + s1[0], y + s1[1], z + bob + s1[2]), look=lk, lens=21)
def set_cam(v):
    c = cam2(v); nw = NOWV[0] or 0
    CAM.location = (c['loc'][0] + 0.016 * math.sin(nw * 2.1), c['loc'][1] + 0.013 * math.sin(nw * 1.7 + 1), c['loc'][2] + 0.010 * math.sin(nw * 2.9 + 2))
    lk = (c['look'][0] + 0.07 * math.sin(nw * 0.9 + 0.5), c['look'][1] + 0.07 * math.sin(nw * 0.75 + 2.0), c['look'][2] + 0.035 * math.sin(nw * 1.15 + 1.0))
    CAM.rotation_euler = look_at(c['loc'], lk); CAM.data.lens = c['lens']; return c

# ================================================================== per-frame animation
def rel(v, side, fwd, dz=0.0):
    """a point beside / ahead of the camera along its walking direction (side>0 = Lucius's left)"""
    x, y = spath(path_of(v), v); fd = fwd_dir(v); left = Vector((-fd.y, fd.x, 0))
    p = Vector((x, y, 0)) + fd * fwd + left * side
    return p.x, p.y
def torch_light(k, v): return 1.0 + 0.05 * math.sin(v * 2.3 + k) + 0.03 * math.sin(v * 3.7 + 2 * k)
def animate2(v):
    sh = shot_of(v)
    # ---- the column / umbrella: full darkness overhead
    for o, z, r, ox, oy in COL:
        o.hide_render = False; rr = r * (1 + 0.04 * math.sin(v * 0.6 + z))
        o.location = (VX + ox * r + 40 * math.sin(v * 0.2 + z * 0.01), VY + oy * r, VH - 40 + z + 60 * math.sin(v * 0.4 + z)); o.scale = (rr, rr, rr * 0.9)
    for o, a, rf, dz, sc in UMB:
        u = 1.0; spread = 600 + 4200 * u; drift = TOWN * (3600 + 40 * v)
        o.hide_render = True
        o.location = (VX + math.cos(a) * spread * rf + drift.x, VY + math.sin(a) * spread * rf * 0.7 + drift.y, VH + 5200 + dz); s = (2600 + 300 * math.sin(v * 0.1 + a)) * sc
        o.scale = (s, s, s * 0.32)
    if ENGINE != 'WORKBENCH':
        flash = 0.0
        for t0 in (43.0, 66.4):     # two lightning flashes in the whole part, each a soft 0.4 s glow
            if t0 <= v < t0 + 0.45: flash = max(flash, math.sin(math.pi * (v - t0) / 0.45))
        SUN.data.energy = 0.5 + 3.0 * flash; SUN.data.color = (1.0, 0.78, 0.58)
        BGN.inputs[1].default_value = 1.0 + 3.0 * flash
    # ---- falling pumice around the camera, a few bigger stones, and the roof collapse
    cx, cy = spath(path_of(v), v); fd = fwd_dir(v); left = Vector((-fd.y, fd.x, 0))
    gz = ground_z(v, cx, cy)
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
    for o, ox, oy, dz, rz, delay in COLL:
        t = v - COLL_T - delay
        o.hide_render = not (sh == 'stra' and t > -0.0 and v > COLL_T - 1)
        x0, y0, z0 = -FXF + 0.6 + ox, COLL_Y + oy, FL + dz
        if t <= 0: o.location = (x0, y0, z0); o.rotation_euler = (0, 0, 0); o.hide_render = sh != 'stra'; continue
        zz = max(FL + DEPTH(v) + 0.05, z0 - 4.9 * t * t)
        o.location = (x0 + 0.8 * min(t, 0.7), y0, zz); o.rotation_euler = (min(t, 0.8) * rz, min(t, 0.8) * rz * 0.5, 0)
    for k, o in enumerate(DUSTC):
        t = v - COLL_T - 0.5 - k * 0.05
        o.hide_render = True
        if False:
            r = 0.6 + 2.4 * min(1, t / 1.2)
            o.location = (-FXF + 1.2 + math.cos(k) * r * 0.6, COLL_Y + math.sin(k * 1.7) * r * 0.8, FL + 0.5 + t * 0.6 + (k % 3) * 0.4)
            o.scale = (r * 0.7, r * 0.7, r * 0.5)
    # ---- family: Livia holds Lucius's right hand, Julia just ahead on the left, Felix in front
    face = math.atan2(fd.x, -fd.y)
    walking = not (sh == 'shore' and v > 52.6) and not (sh == 'gate' and 36.8 < v < 38.6)
    lx, ly = rel(v, -0.85, 1.35); JX, JY = rel(v, 1.05, 2.3)
    if sh == 'shore' and v > 52.6:
        lx, ly = rel(v, -0.85, 1.0); JX, JY = rel(v, 1.2, 2.3)
    LIVIA.pose(v, lx, ly, face + sched(v, [(0, 0.0), (11.5, 0.5), (14.2, 0.0), (36.6, -0.9), (38.8, 0.0), (62.8, 2.6), (65.0, 0.0)], 0.5),
               z=ground_z(v, lx, ly) - (0.12 if sh != 'shore' else 0.0), mode='walk' if walking else 'idle', speed=1.25,
               reachL=0.7, reach=sched(v, [(0, 0.0), (36.9, 0.8), (38.4, 0.0)], 0.3), tilt=sched(v, [(0, 0.0), (11.5, 0.45), (14.2, 0.0), (64.6, 0.6), (66.0, 0.0)], 0.5),
               panic=sched(v, [(0, 0.0), (11.7, 0.7), (13.8, 0.0), (COLL_T, 1.0), (COLL_T + 2, 0.0), (62.8, 0.6), (65.0, 0.0)], 0.4))
    JULIA.pose(v, JX, JY, face + sched(v, [(0, 0.0), (4.9, 2.8), (7.8, 0.0), (29.0, 2.5), (31.2, 0.0), (38.8, -0.9), (40.4, 0.0), (60.0, 2.6), (62.8, 0.4)], 0.5),
               z=ground_z(v, JX, JY) - (0.12 if sh != 'shore' else 0.0), mode='walk' if walking else 'idle', speed=1.2,
               wave=sched(v, [(0, 0.0), (5.0, 0.6), (7.6, 0.0), (21.3, 0.6), (23.0, 0.0), (50.2, 0.5), (52.0, 0.0)], 0.3), reach=sched(v, [(0, 0.0), (8.2, 0.5), (10.0, 0.0), (29.0, 0.6), (31.0, 0.0)], 0.3),
               point=sched(v, [(0, 0.0), (29.2, 0.7), (31.0, 0.0), (53.6, 0.6), (55.2, 0.0)], 0.3),
               panic=sched(v, [(0, 0.0), (COLL_T, 1.0), (COLL_T + 2, 0.0), (60.2, 0.5), (62.6, 0.0)], 0.4))
    fx, fy = rel(v, 0.1 + 0.5 * math.sin(v * 0.7), 2.6 + 0.5 * math.sin(v * 0.5))
    if sh == 'gate' and 36.0 < v < 39.0: fx, fy = rel(v, -1.6, -1.2)     # Felix behind them (Livia looks back for him)
    FELIX.z = ground_z(v, fx, fy) - (0.1 if sh != 'shore' else 0.0)
    FELIX.pose(v, fx, fy, face, mode='run' if walking else 'idle', bark=1.0 if (COLL_T < v < COLL_T + 1.5 or 37.0 < v < 38.2 or 64.6 < v < 66.4) else 0.0)
    # ---- Gaius (street), Rufus the watchman (gate), Philo the sailor (shore)
    if sh == 'stra':
        gp = spath([(4.6, -2.9, -20.0), (17.4, -2.9, -20.0), (19.0, -2.6, -22.0), (21.0, -2.6, -22.0), (23.0, -2.9, -14.0), (27.0, -2.9, -6.0)], v)
        GAIUS.pose(v, *gp, sched(v, [(0, yaw_to(0, -1)), (17.0, yaw_to(1, 0.2)), (22.8, yaw_to(0, 1))], 0.4, True), z=FL + DEPTH(v) - 0.12,
                   mode='run' if v > 22.8 else 'idle', point=sched(v, [(0, 0.0), (17.6, 1.0), (20.6, 0.0), (22.6, 0.8), (23.6, 0.0), (25.5, 0.6), (26.5, 0.0)], 0.3), panic=0.6)
    else:
        GAIUS.pose(v, 30, 3000, 0)
    if sh == 'gate':
        RUFUS.pose(v, -3.4, GY + 4.2, yaw_to(1, -0.3), z=FL + DEPTH(v) - 0.12, wave=sched(v, [(0, 0.3), (34.0, 1.0), (36.6, 0.3)], 0.3), point=sched(v, [(0, 0.0), (35.6, 0.9), (37.4, 0.0)], 0.3))
        TORCHES[0].parent = RUFUS.hand; TORCHES[0].location = (0, 0, 0.1)
    else:
        RUFUS.pose(v, 30, 3100, 0)
    if sh == 'shore':
        PHILO.pose(v, HX + 12.0, HY - 2.2, yaw_to(1, 0.1) if v < 56.6 else yaw_to(1, 0.1) + sched(v, [(0, 0.0), (56.6, -1.4), (59.6, 0.0)], 0.4),
                   z=BZ, point=sched(v, [(0, 0.0), (53.4, 0.8), (55.4, 0.0), (56.8, 1.0), (59.4, 0.0)], 0.3), wave=sched(v, [(0, 0.0), (49.9, 1.0), (53.0, 0.0)], 0.3), panic=0.4)
    else:
        PHILO.pose(v, 30, 3200, 0)
    for p in (SECUNDUS, AURELIA): p.pose(v, 30, 3300, 0)
    DONKEY.pose(v, 30, 3400, 0)
    for (g, m), *_ in CARTS: g.location = (0, 3500, 0)
    # ---- crowd: fleeing south in the street, squeezing through the gate, standing on the beach
    for i, d in enumerate(CROWD):
        p = d['p']
        if sh == 'stra':
            lane = [-2.9, -2.3, -1.6, 2.95][i % 4]; sp = 2.2 + (i % 7) * 0.15
            y = 30 - (i * 3.1) % 90 - sp * (v - 4.6)
            p.pose(v, lane + 0.15 * math.sin(i), y, yaw_to(0.05 * math.sin(v + i), -1), z=ground_z(v, lane, y) - 0.12, mode='run' if i % 3 else 'walk',
                   speed=1.1, look=0.8 * ss(0.4, 0.9, math.sin(v * 0.8 + i)) if i % 5 == 0 else 0.0, panic=1.0 if i % 4 == 0 else 0.0)
        elif sh == 'gate':
            lane = [-1.1, -1.7, -2.2, -1.4][i % 4]; sp = 1.3 + (i % 5) * 0.12
            y = GY + 22 - (i * 2.3) % 60 - sp * (v - 28.4)
            xx = lane if y > GY + 6 or y < GY - 6 else max(lane, -2.0)
            p.pose(v, xx, y, yaw_to(0.0, -1), z=ground_z(v, xx, y) - 0.12, mode='walk', speed=1.15, panic=1.0 if i % 4 == 0 else 0.0,
                   look=0.6 * ss(0.4, 0.9, math.sin(v * 0.7 + i)) if i % 6 == 0 else 0.0)
        elif sh == 'shore':
            if i < 80:
                ang = i * 2.4; rr = 5 + (i % 13) * 1.9
                px = HX + 4 + math.cos(ang) * rr * 0.8; py = HY + math.sin(ang) * rr * 1.6
                if px > HX + 7 and abs(py - HY) < 5: py = HY + (5.5 if py >= HY else -5.5)
                wade = px < HX + 1
                p.pose(v, px, py, yaw_to(-1, 0.2 * math.sin(i)) if i % 3 else yaw_to(1, 0), z=BZ - (0.35 if wade else 0.0),
                       mode='walk' if i % 5 == 0 else 'idle', speed=0.6, point=1.0 if i % 7 == 0 else 0.0, panic=1.0 if i % 4 == 0 else 0.0,
                       tilt=0.4 if i % 6 == 0 else 0.0)
            else:
                p.pose(v, 0, 4000 + i, 0)
        else:
            p.pose(v, 0, 4000 + i, 0)
    # ---- torches carried by people near the camera (gentle, steady flame)
    carriers = [CROWD[i]['p'] for i in (0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 1)]
    for k, g in enumerate(TORCHES[1:]):
        g.parent = carriers[k].hand; g.location = (0, 0, 0.12); g.rotation_euler = (0.3, 0, 0)
        g.scale = (1, 1, torch_light(k, v))
    TORCHES[0].scale = (1, 1, torch_light(0, v))
    if ENGINE != 'WORKBENCH':
        for k, L_ in enumerate(TL):     # each light rides with one torch for the whole part (no re-assigning = no popping)
            if L_.parent is None: L_.parent = TORCHES[k]; L_.location = (0, 0, 0.5)
            L_.data.energy = 60 * torch_light(k, v)
        CAML.location = (cx + fd.x * 1.2, cy + fd.y * 1.2, gz + 2.6)
    # ---- the sea: swell, sucking back at 56-59 s, foam lines, pumice rafts, boats tossing
    if sh == 'shore':
        back = ss(56.2, 58.6, v) * (1 - ss(60.5, 63.0, v))
        me = WAVES.data
        for k, vv in enumerate(me.vertices):
            i, j = divmod(k, WAVE_RES + 1)
            x0 = HX - 2 - i * 4.0; y0 = HY - 90 + j * 4.0
            dist = HX - x0
            h = 0.45 * math.sin(dist * 0.35 - v * 2.2 + y0 * 0.03) + 0.25 * math.sin(dist * 0.9 + v * 1.7 + y0 * 0.11)
            h *= min(1, dist / 12)
            vv.co = (x0 + 14 * back, y0, -0.42 + h * (1 - 0.5 * back) - 0.7 * back * max(0, 1 - dist / 40))
        me.update()
        for o, (u, fy, ph) in zip(FOAM, FOAMP):
            xx = HX - 2 - ((v * 3.0 + u * 30) % 30) + 14 * back
            o.location = (xx, fy, -0.2 + 0.15 * math.sin(v * 2 + ph)); o.hide_render = False
        for o, (rx, ry, ph) in zip(RAFT, RAFTP):
            o.location = (rx + 14 * back + 0.5 * math.sin(v * 0.8 + ph), ry, -0.3 + 0.35 * math.sin((HX - rx) * 0.35 - v * 2.2 + ph * 0.1)); o.hide_render = False
        for g, bx, by, ph in BOATS:
            g.location = (bx + 3 * math.sin(v * 0.3 + ph), by, -0.1 + 0.9 * math.sin(v * 1.3 + ph)); g.rotation_euler = (0.25 * math.sin(v * 1.1 + ph), 0.18 * math.sin(v * 0.9 + ph), ph + 0.2 * math.sin(v * 0.4))
    else:
        for o in FOAM + RAFT: o.hide_render = True
    _hands2(v, sh)

def _hands2(v, sh):
    TABLET_H.hide_render = True; hide_tree(PEEL, True); hide_tree(LOAF_H, True)
    for o_ in (TABLET_L, TABLET_T, JAR): o_.hide_render = True
    hide_tree(LOAF_A, True)
    for o_ in DUST + PUMICE: o_.hide_render = True
    hold = not (sh == 'shore' and 62.6 < v < 65.4)
    place_arm(ARM_R, FING_R, hold, (0.26, -0.56, -0.44), (0.45, 0, 0.5), curl=0.9)
    reach = sh == 'gate' and 31.6 < v < 33.8   # pushing a way through the crowd
    point = (sh == 'stra' and 14.5 < v < 16.2) or (sh == 'gate' and 44.1 < v < 45.6)   # POV point: "The Marina Gate, then the sea!" / "There! I can see the water!"
    if point:
        place_arm(ARM_L, FING_L, True, (-0.16, -0.30, -0.52), (1.35, 0, -0.15), curl=0.1)
    else:
        place_arm(ARM_L, FING_L, reach, (-0.14, -0.22 + 0.06 * ss(31.6, 32.1, v), -0.50), (1.25, 0, -0.2), curl=0.1)

# ================================================================== collision check
_BVH2 = None
def bvh2():
    global _BVH2
    if _BVH2 is None:
        dg = bpy.context.evaluated_depsgraph_get(); verts = []; polys = []
        for o in STATIC:
            if o.type != 'MESH' or o.hide_render or o.dimensions.length > 3000: continue
            oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = o.matrix_world; off = len(verts)
            verts += [mw @ vv.co for vv in me.vertices]; polys += [[off + i for i in p.vertices] for p in me.polygons]
            oe.to_mesh_clear()
        _BVH2 = BVHTree.FromPolygons(verts, polys)
    return _BVH2
CHARS2 = [JULIA, LIVIA, GAIUS, RUFUS, PHILO]
def check2(frames):
    bad = []; prev = None; prevshot = None
    for f in frames:
        NOWV[0] = f / FPS; v = W(NOWV[0]); sh = shot_of(v)
        if not sh: prev = None; continue
        animate2(v); set_cam(v); bpy.context.view_layer.update()
        p = CAM.matrix_world.translation.copy(); tr = bvh2()
        hit = tr.find_nearest(p)
        if hit[0] is not None and hit[3] < 0.12: bad.append((f, sh, 'near', round(hit[3], 3)))
        if prev is not None and prevshot == sh:
            d = p - prev
            if d.length > 1e-4:
                h = tr.ray_cast(prev, d.normalized(), d.length)
                if h[0] is not None: bad.append((f, sh, 'cross', round(h[3], 3)))
        for per in CHARS2 + [d['p'] for d in CROWD]:
            for part in (per.head, per.torso, per.hip):
                if (part.matrix_world.translation - p).length < 0.32: bad.append((f, sh, 'body:' + per.name, round((part.matrix_world.translation - p).length, 2)))
        if (FELIX.body.matrix_world.translation - p).length < 0.4: bad.append((f, sh, 'felix', 0))
        for o in COLL:
            if not o[0].hide_render and (o[0].matrix_world.translation - p).length < 1.2: bad.append((f, sh, 'debris', 0))
        # characters must stand on the ground, not float or sink deep
        for per in (JULIA, LIVIA):
            if per.root.location.x > 2000: continue
            g = ground_z(v, per.root.location.x, per.root.location.y)
            if abs(per.root.location.z - (g - (0.12 if sh != 'shore' else 0.0))) > 0.05: bad.append((f, sh, 'float:' + per.name, 0))
        prev = p.copy(); prevshot = sh
    return bad

# ================================================================== main
if __name__ == '__main__' and not os.environ.get('NORUN'):
    out = ARGS[0] if ARGS else '/tmp/fpom2/'
    a = int(ARGS[1]) if len(ARGS) > 1 else int(STRA[0] * FPS); b = int(ARGS[2]) if len(ARGS) > 2 else int(SHORE[1] * FPS)
    step = int(ARGS[3]) if len(ARGS) > 3 else 1
    os.makedirs(out, exist_ok=True)
    if os.environ.get('MP4'):
        _last = [None]
        def _h(scene, *args):
            NOWV[0] = scene.frame_current / FPS; v = W(NOWV[0])
            if shot_of(v): animate2(v); set_cam(v); _last[0] = v
            elif _last[0] is not None: animate2(_last[0]); set_cam(_last[0])
            else: animate2(STRA[0]); set_cam(STRA[0])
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
        bad = check2(frames)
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
        animate2(v); set_cam(v)
        S.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        print('FRAME', f, round(time.time() - t0, 2), flush=True)
