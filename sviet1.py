"""POV Vietnam — Part 1: Sgt. Danny Reyes (POV, 22) and his squad on the first
night of Tet, January 30, 1968. A dawn firebase at ease (Kowalski the point man,
Bishop the kid with the harmonica and a daughter coming, Hart the old hand,
Delgado and Ruiz on the flank, Lt. Pryce with the orders), then the patrol:
the wire, the trap that takes Delgado (implied — a snap, the birds going up,
an empty space in the formation), and the ambush that silences Ruiz's radio.
Ends on the vote (compositor): push on to the LZ, or dig in and hold.
Usage: blender -b --factory-startup -P sviet1.py -- OUTDIR START END [STEP]
  (env ENGINE, RES, CHECK, MP4, NORUN, STILLS)
Modeled strictly on spom3.py: same exec of spom.py, same rig calls, set grammar
and camera grammar. Lines/warp are overridden from pviet1lines.json /
pviet1warp.json right after the exec (the snk1.py pattern — never inherit
Pompeii's pp1 files). PACING: authored against STYLE-SPEC-72HOURS.md — the
in-story span is 22 SEPARATE SETUPS (SEGS) so the finish HARD CUTS every
~2.5-3.5 s; every setup travels, look targets reframe inside every line, and
snap/look-back bursts are keyed into the look tables. Story 0..82 s; the render
span ends at the vote card (story 74.0 -> output 66.35, frames 138..1990).
Deaths are implied, never shown: no bodies, no wounds, no enemy figures —
muzzle flashes in a treeline are the only sign of the other side.
"""
import os
os.environ['PART'] = '1'
_herev = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_herev, 'spom.py')).read()
_src = _src.replace("\nfinalize_batches()\n", "\n").split("# ================================================================== collision check")[0]
__file__ = os.path.join(_herev, 'spom.py')
exec(_src)
HERE = _herev

# ---- Vietnam Part 1 dialogue + warp (override the Pompeii pp1 tables pombase loaded)
LINES = json.load(open(os.path.join(HERE, 'pviet1lines.json')))
WARP = json.load(open(os.path.join(HERE, 'pviet1warp.json')))

BASE, TRAIL, AMBUSH = (4.6, 30.0), (31.4, 58.0), (59.4, 74.0)
JX, JY = -4200.0, -1500.0          # the firebase (far west of the Pompeii world)
GZ = 0.0
AX, AY = JX + 4.5, JY + 88.0       # the ditch / stream crossing at the trail's end
TREES_POS = []   # (x, y, trunk radius) of every placed tree + fixed prop — checkv tests characters + camera against these
BRUSH_POS = []   # (x, y, radius) of every placed brush blob + stone — checkv tests characters against these
# placement corridor: the actual camera-key polylines of every trail and
# ambush setup (the squad is anchored to the camera path by rel() offsets,
# up to 1.7 to the side and 8.5 along it) plus the LZ sightline — trees and
# brush are pushed clear of it, so no character or camera path can clip
# foliage (Dillon note 2026-12-02: the squad was glitching through the trees)
CORR = [[(JX + a, JY + b) for a, b in poly] for poly in (
    ((0, 28), (0.5, 31), (1, 34.5)), ((1.2, 38), (0.8, 41), (0.4, 44)),
    ((0.2, 47), (-0.2, 50), (-0.4, 52.5)), ((-0.3, 53), (0, 55), (0.2, 56.5)),
    ((0.2, 56.5), (0.4, 59), (0.6, 61.5)), ((0.6, 61.5), (0.9, 64), (1.2, 66.5)),
    ((1.2, 66.5), (1.6, 69.5), (2, 72)), ((2, 72), (2.4, 74.5), (2.8, 77)),
    ((2.8, 77), (3.4, 80), (4, 83)), ((-1.8, 84), (1, 86.5), (3, 88.5)),
    ((3, 88.5), (3.9, 90), (4.8, 91.5)), ((4.8, 91.5), (5.6, 93), (6.2, 94.2)),
    ((6.2, 94.2), (6.8, 95.4), (7.4, 96.6)), ((7.4, 96.6), (8, 98), (8.6, 99.4)),
    ((8.6, 99.4), (14.5, 120)))]
def push_out(x, y, r):
    for _ in range(24):
        rr = r * (1.0 + 0.05 * max(0, _ - 7))   # escalate if two segments wedge the point
        best = None
        for poly in CORR:
            for (ax, ay), (bx, by) in zip(poly, poly[1:]):
                dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
                u = 0.0 if L2 == 0 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / L2))
                px, py = ax + u * dx, ay + u * dy
                d = math.hypot(x - px, y - py)
                if best is None or d < best[2]: best = (px, py, d)
        if best is None or best[2] >= rr: return x, y
        px, py, d = best
        if d < 1e-4: x, y = px + rr, py
        else: x, y = px + (x - px) / d * rr, py + (y - py) / d * rr
    return x, y

# ================================================================== the firebase
tb('vfloor', (560, 760, 0.2), (JX, JY + 170, -0.1), '#ffffff', 'pom_grass.png', 7.0)
tb('vclear', (64, 46, 0.06), (JX, JY, -0.03), '#8a6f4d', rough=1.0)
def hooch(x, y, yaw=0.0):
    c, s = math.cos(yaw), math.sin(yaw)
    def P(dx, dy): return (x + dx * c - dy * s, y + dx * s + dy * c)
    for dx, dy in ((-3.2, -2.2), (3.2, -2.2), (-3.2, 2.2), (3.2, 2.2)):
        px, py = P(dx, dy); cyl('hpost', 0.07, 2.3, (px, py, 1.15), '#4a3a26', verts=8)
    bx, by = P(0, -2.3); tb('hwall', (6.8, 0.12, 2.0), (bx, by, 1.0), '#6a7a52', rough=1.0, rot=(0, 0, yaw))
    for sx in (-1, 1):
        wx, wy = P(sx * 3.3, 0); tb('hwall', (0.12, 4.6, 2.0), (wx, wy, 1.0), '#6a7a52', rough=1.0, rot=(0, 0, yaw))
    rx, ry = P(0, 0); tb('hroof', (7.6, 5.6, 0.14), (rx, ry, 2.55), '#7a6a44', rough=1.0, rot=(0.1, 0, yaw))
    fx, fy = P(0, 0.5); tb('hfloor', (6.6, 4.4, 0.1), (fx, fy, 0.05), '#7a5c3a', rough=1.0)
hooch(JX - 11, JY + 9, 0.3); hooch(JX + 11, JY + 8, -0.2); hooch(JX - 10, JY - 9, 2.8); hooch(JX + 12, JY - 8, 3.3)
# watch tower
for dx, dy in ((-1.6, -1.6), (1.6, -1.6), (-1.6, 1.6), (1.6, 1.6)):
    cyl('tleg', 0.09, 6.4, (JX - 17 + dx, JY + 15 + dy, 3.2), '#4a3a26', verts=8)
tb('tplat', (4.2, 4.2, 0.18), (JX - 17, JY + 15, 6.5), '#6b4a2c', rough=0.95)
tb('troof', (4.8, 4.8, 0.12), (JX - 17, JY + 15, 8.6), '#7a6a44', rough=1.0)
for k in range(5): box('tbag', (0.85, 0.3, 0.26), (JX - 18.8 + k * 0.9, JY + 16.9, 6.85), '#7a6f4f', rough=1.0)
# sandbag perimeter (gate gap on the north side, toward the trail)
for k in range(118):
    a = math.radians(-160 + k * 2.62)
    if -0.42 < a < 0.42: continue
    x, y = JX + 25 * math.sin(a), JY + 25 * math.cos(a)
    for lvl in range(3):
        box('sbag', (0.95, 0.34, 0.26), (x + (0.12 if lvl % 2 else -0.06), y, 0.14 + lvl * 0.25), '#7a6f4f', rough=1.0, rot=(0, 0, -a))
# crates, drums, the supply trailer
for k in range(9): box('vcrate', (0.8, 0.8, 0.62), (JX + 6 + (k % 3) * 0.9, JY - 4 + (k // 3) * 0.9, 0.31 + (0.62 if k > 6 else 0)), '#5f5138', bevel=0.03)
for k in range(5): cyl('vdrum', 0.3, 0.9, (JX - 7 + k * 0.75, JY - 6, 0.45), '#4c5638', verts=12)
tb('vtrailer', (4.4, 2.0, 0.5), (JX + 15, JY + 2, 0.75), '#55603f', rough=0.8)
for sx in (-1, 1): cyl('vwheel', 0.42, 0.18, (JX + 15 + sx * 1.4, JY + 3.05, 0.42), '#24231f', rot=(math.pi / 2, 0, 0), verts=14)
# radio mast + crossbars
cyl('vmast', 0.06, 11.0, (JX + 13, JY - 4, 5.5), '#3a3a38', verts=8)
box('vmastx', (1.6, 0.05, 0.05), (JX + 13, JY - 4, 10.2), '#3a3a38')
box('vmastx', (1.1, 0.05, 0.05), (JX + 13, JY - 4, 9.2), '#3a3a38')
# cook fire (the squad's ease spot is beside it)
for k in range(6): box('flog', (1.0, 0.12, 0.12), (JX - 4, JY + 3, 0.08), '#3a2416', rot=(0, 0, k * 0.5))
VFIRE = sphere('vfire', (0.4, 0.4, 0.5), (JX - 4, JY + 3, 0.4), '#ff8a30', emit=6.0, dyn=True, static=False)
SMK = [sphere('vsmoke', (0.5, 0.5, 0.5), (0, 0, -100), '#9a958c', dyn=True, static=False, seg=8, ring=5, rough=1.0) for k in range(8)]
if ENGINE != 'WORKBENCH':
    bpy.ops.object.light_add(type='POINT', location=(JX - 4, JY + 3, 1.3)); _fl = bpy.context.object
    _fl.data.energy = 160; _fl.data.color = (1.0, 0.55, 0.25); _fl.data.shadow_soft_size = 0.6
# trees around the camp
for k in range(26):
    a = R.uniform(0, 6.28); dd = R.uniform(32, 62)
    _x, _y = JX + math.cos(a) * dd, JY + math.sin(a) * dd; _s = R.uniform(1.7, 2.6)
    _x, _y = push_out(_x, _y, 0.25 * _s + 3.1)
    TREES_POS.append((_x, _y, 0.25 * _s)); pine(_x, _y, _s)
def canopy(x, y, s=1.0):
    cyl('ctrun', 0.16 * s, 3.4 * s, (x, y, 1.7 * s), '#4a3a28', verts=7)
    sphere('ccan', (2.6 * s, 2.6 * s, 1.5 * s), (x, y, 4.1 * s), '#33502a', seg=10, ring=6, rough=1.0)
    sphere('ccan', (1.9 * s, 1.9 * s, 1.2 * s), (x + 1.4 * s, y + 0.6 * s, 3.4 * s), '#3c5a2c', seg=9, ring=5, rough=1.0)
for k in range(14):
    a = R.uniform(0, 6.28); dd = R.uniform(34, 70)
    _x, _y = JX + math.cos(a) * dd, JY + math.sin(a) * dd; _s = R.uniform(1.2, 2.0)
    _x, _y = push_out(_x, _y, 0.16 * _s + 3.1)
    TREES_POS.append((_x, _y, 0.16 * _s)); canopy(_x, _y, _s)

# gate signboard + a crossed-picket line outside the sandbags — the base
# reads as a marked firebase the moment the patrol steps out
for sx in (-0.95, 0.95):
    cyl('signp', 0.05, 1.7, (JX + 3.4 + sx, JY + 24.6, 0.85), '#4a3a26', verts=8)
    TREES_POS.append((JX + 3.4 + sx, JY + 24.6, 0.08))
tb('signb', (2.3, 0.07, 0.75), (JX + 3.4, JY + 24.6, 1.35), '#6b4a2c', rough=0.95)
box('signs', (2.3, 0.08, 0.2), (JX + 3.4, JY + 24.6, 1.42), '#c8b088', rough=0.9)
for k in range(44):
    a = math.radians(-168 + k * 7.6)
    if -0.35 < a < 0.35: continue
    x, y = JX + 27.6 * math.sin(a), JY + 27.6 * math.cos(a)
    cyl('picket', 0.028, 1.15, (x, y, 0.5), '#5a4632', rot=(0.55, 0, -a), verts=6)
    cyl('picket', 0.028, 1.15, (x, y, 0.5), '#5a4632', rot=(-0.55, 0, -a), verts=6)

# ================================================================== the trail north + the ditch
TPATH = [(JX, JY + 26), (JX + 1, JY + 48), (JX - 1, JY + 66), (JX + 3, JY + 84), (AX, AY)]
for (x0, y0), (x1, y1) in zip(TPATH, TPATH[1:]):
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2; ln = math.hypot(x1 - x0, y1 - y0)
    tb('tpath', (3.2, ln + 2.0, 0.05), (mx, my, -0.015), '#77613f', rough=1.0, rot=(0, 0, math.atan2(x1 - x0, y1 - y0)))
for k in range(120):
    tt_ = R.uniform(0.03, 0.97); seg = min(3, int(tt_ * 4)); uu = tt_ * 4 - seg
    bx = L(TPATH[seg][0], TPATH[seg + 1][0], uu); by = L(TPATH[seg][1], TPATH[seg + 1][1], uu)
    side = R.choice([-1, 1]); off = R.uniform(3.2, 15)
    x, y = bx + side * off, by + R.uniform(-3, 3)
    if R.random() < 0.45:
        _s = R.uniform(1.6, 2.8); _tr = 0.25 * _s
        x, y = push_out(x, y, _tr + 3.1); TREES_POS.append((x, y, _tr)); pine(x, y, _s)
    else:
        _s = R.uniform(1.1, 2.1); _tr = 0.16 * _s
        x, y = push_out(x, y, _tr + 3.1); TREES_POS.append((x, y, _tr)); canopy(x, y, _s)
for k in range(130):
    tt_ = R.uniform(0.02, 0.98); seg = min(3, int(tt_ * 4)); uu = tt_ * 4 - seg
    bx = L(TPATH[seg][0], TPATH[seg + 1][0], uu); by = L(TPATH[seg][1], TPATH[seg + 1][1], uu)
    x, y = bx + R.choice([-1, 1]) * R.uniform(1.9, 12), by + R.uniform(-2.5, 2.5)
    _r = (R.uniform(0.4, 1.1), R.uniform(0.4, 1.1), R.uniform(0.3, 0.7))
    x, y = push_out(x, y, max(_r[0], _r[1]) + 3.3); BRUSH_POS.append((x, y, max(_r[0], _r[1])))
    sphere('brush', _r, (x, y, 0.25), R.choice(['#33502a', '#3c5a2c', '#2c4624']), seg=8, ring=5, rough=1.0)
# trail dressing: blaze posts marking the route, a stream crossing, a
# fallen trunk, a bamboo stand, the trap patch — the route reads as a route
for k in range(11):
    tt_ = 0.06 + k * 0.088; seg = min(3, int(tt_ * 4)); uu = tt_ * 4 - seg
    bx = L(TPATH[seg][0], TPATH[seg + 1][0], uu); by = L(TPATH[seg][1], TPATH[seg + 1][1], uu)
    sd = 1 if k % 2 == 0 else -1
    px, py = push_out(bx + sd * 2.35, by, 2.6)
    cyl('blaze', 0.05, 1.3, (px, py, 0.65), '#5a4632', verts=7)
    box('blazem', (0.34, 0.05, 0.24), (px - sd * 0.07, py, 1.08), '#d8c690', rot=(0, 0, math.atan2(bx - px, by - py)), rough=0.9)
    TREES_POS.append((px, py, 0.07))
tb('stream', (5.6, 2.8, 0.04), (JX - 0.1, JY + 70, 0.005), '#4a3d2a', rough=0.35)
tb('streamb', (5.6, 0.55, 0.03), (JX - 0.1, JY + 68.5, 0.0), '#3f3423', rough=1.0)
tb('streamb', (5.6, 0.55, 0.03), (JX - 0.1, JY + 71.5, 0.0), '#3f3423', rough=1.0)
sphere('stone', (0.5, 0.45, 0.1), (JX - 2.8, JY + 69.6, 0.04), '#7a7a72', seg=9, ring=5, rough=1.0)
sphere('stone', (0.45, 0.4, 0.09), (JX - 3.2, JY + 70.9, 0.035), '#6e6e66', seg=9, ring=5, rough=1.0)
BRUSH_POS.append((JX - 2.8, JY + 69.6, 0.5)); BRUSH_POS.append((JX - 3.2, JY + 70.9, 0.45))
cyl('falltrunk', 0.17, 3.6, (JX - 3.6, JY + 52, 0.17), '#4a3a28', rot=(math.pi / 2, 0, 0.35), verts=9)
cyl('stump', 0.21, 0.75, (JX - 4.4, JY + 50.6, 0.37), '#5a4632', verts=9)
TREES_POS.append((JX - 3.6, JY + 51.0, 0.35)); TREES_POS.append((JX - 3.6, JY + 53.0, 0.35)); TREES_POS.append((JX - 4.4, JY + 50.6, 0.21))
for dx, dy in ((0, 0), (0.7, 0.4), (-0.6, 0.5), (0.4, -0.6), (-0.5, -0.4), (0.9, -0.2), (-0.2, 0.9)):
    cyl('bamboo', 0.05, 5.6, (JX + 7.6 + dx, JY + 63 + dy, 2.8), '#6a7a44', verts=7)
TREES_POS.append((JX + 7.6, JY + 63, 1.3))
tb('pitpatch', (1.15, 1.45, 0.03), (JX + 2.0, JY + 56.5, 0.004), '#3a2f1e', rough=1.0)
for dx, dy, rz in ((-0.4, -0.5, 0.3), (0.1, -0.55, -0.2), (0.45, -0.4, 0.5)):
    cyl('punji', 0.018, 0.45, (JX + 2.0 + dx, JY + 56.5 + dy, 0.16), '#6a5638', rot=(0.25, 0, rz), verts=5)
# the tripwire (story 40-50): two stakes, a hair of wire, a can on the right stake
WIRE = (JX + 0.2, JY + 58)
cyl('wstake', 0.02, 0.5, (WIRE[0] - 1.3, WIRE[1], 0.22), '#4a3a28', rot=(0.2, 0, 0), verts=6)
cyl('wstake', 0.02, 0.5, (WIRE[0] + 1.3, WIRE[1], 0.22), '#4a3a28', rot=(-0.2, 0, 0), verts=6)
cyl('wire', 0.008, 2.6, (WIRE[0], WIRE[1], 0.3), '#8a8a86', rot=(0, math.pi / 2, math.pi / 2), verts=5)
box('wcan', (0.09, 0.09, 0.14), (WIRE[0] + 1.3, WIRE[1], 0.42), '#5a5a48')
# the ditch: banks + a dark wet floor + the fallen log; the treeline wall west
tb('dchan', (5.2, 26, 0.1), (AX + 0.6, AY + 2, -0.6), '#3f3423', rough=1.0)
tb('dbank', (1.6, 26, 0.85), (AX - 2.6, AY + 2, -0.28), '#5f4f33', rough=1.0)
tb('dbank', (1.6, 26, 0.7), (AX + 3.8, AY + 2, -0.35), '#5f4f33', rough=1.0)
box('dlog', (0.5, 7.0, 0.5), (AX + 1.2, AY + 7, -0.25), '#4a3826', rot=(0.5, 0, 0.2), rough=1.0)
for k in range(16):
    y = AY - 10 + k * 2.2
    if R.random() < 0.5:
        _x = AX - 11 + R.uniform(-1.5, 1.5); _s = R.uniform(1.9, 2.7); TREES_POS.append((_x, y, 0.25 * _s)); pine(_x, y, _s)
    else:
        _x = AX - 11 + R.uniform(-1.5, 1.5); _s = R.uniform(1.4, 2.1); TREES_POS.append((_x, y, 0.16 * _s)); canopy(_x, y, _s)
RADIO_PROP = box('radioprop', (0.32, 0.14, 0.42), (AX - 1.6, AY - 6.5, -0.32), '#3d4531', bevel=0.02)
# ditch dressing: the dropped radio's scatter, shell-scarred trunks on the
# treeline, a second log in the channel, the LZ marker toward the goal
tb('drag', (0.16, 2.3, 0.02), (AX - 1.95, AY - 5.1, -0.53), '#33291a', rough=1.0, rot=(0, 0, 0.14))
tb('drag', (0.16, 2.3, 0.02), (AX - 1.55, AY - 5.1, -0.53), '#33291a', rough=1.0, rot=(0, 0, -0.1))
cyl('antenna', 0.008, 1.15, (AX - 1.45, AY - 6.35, -0.05), '#2e2e2a', rot=(0.3, 0, 0.18), verts=5)
for sx, sy in ((AX - 10.6, AY - 4), (AX - 10.9, AY + 3), (AX - 10.5, AY + 9)):
    cyl('scartrunk', 0.22, 7.5, (sx, sy, 3.75), '#4a3a28', verts=9)
    box('scar', (0.07, 0.5, 0.95), (sx + 0.23, sy, 1.35), '#c9b48a', rough=0.95)
    TREES_POS.append((sx, sy, 0.22))
cyl('snag', 0.13, 6.2, (AX - 10.1, AY + 6, 1.35), '#5a4632', rot=(0, 1.05, 0), verts=8)
TREES_POS.append((AX - 10.1, AY + 6, 0.4))
box('dlog2', (0.45, 4.5, 0.45), (AX + 0.8, AY + 13.5, -0.3), '#4a3826', rot=(0.4, 0, -0.15), rough=1.0)
TREES_POS.append((AX + 0.8, AY + 12.2, 0.35)); TREES_POS.append((AX + 0.8, AY + 14.8, 0.35))
tb('lzpanel', (3.4, 2.2, 0.06), (AX + 11, AY + 30, 0.03), '#b8642e', rough=0.9, rot=(0, 0, 0.3))
cyl('lzpost', 0.04, 0.9, (AX + 9.6, AY + 28.9, 0.45), '#5a4632', verts=6)
cyl('lzpost', 0.04, 0.9, (AX + 12.4, AY + 31.1, 0.45), '#5a4632', verts=6)
sphere('lzsmoke', (1.7, 1.7, 1.4), (AX + 13.5, AY + 33, 2.2), '#8f8a7c', seg=9, ring=6, rough=1.0)
sphere('lzsmoke', (1.25, 1.25, 1.1), (AX + 13.9, AY + 33.4, 4.3), '#9a958c', seg=9, ring=6, rough=1.0)
sphere('lzsmoke', (0.9, 0.9, 0.85), (AX + 14.3, AY + 33.8, 6.1), '#a39e93', seg=8, ring=5, rough=1.0)
# muzzle flashes (the only sign of the other side — no figures, ever)
FLASH = [sphere('flash', (0.16, 0.16, 0.16), (AX - 11 + R.uniform(-1.0, 1.5), AY - 6 + k * 2.4, 1.0 + R.uniform(0, 0.7)), '#ffd9a0', emit=9.0, dyn=True, static=False, seg=7, ring=5) for k in range(10)]
# drifting leaves / motes — something moving in every frame
LEAF = [sphere('leaf', (0.035, 0.035, 0.02), (0, 0, 0), R.choice(['#5a7038', '#6b7a3a', '#8a7a44', '#4a6030']), dyn=True, seg=6, ring=4) for k in range(110)]
LEAFP = [(R.uniform(-7, 7), R.uniform(-3, 16), R.uniform(0, 1), R.uniform(0.5, 1.1)) for k in range(110)]

# ================================================================== people
OLIVE = '#4a5238'; OLIVE2 = '#55603f'; TROU = '#454f36'
KOWALSKI = Person('kowalski', skin=SKINS[2], top=OLIVE, legs=TROU, hair='#2a1b12', h=0.99, w=1.05, helmet=True, bag=True, belt='#3a2f22')
BISHOP = Person('bishop', skin=SKINS[0], top=OLIVE2, legs=TROU, hair='#5b3a22', h=0.94, w=0.95, helmet=True, bag=True, belt='#3a2f22')
HART = Person('hart', skin=SKINS[3], top=OLIVE, legs='#3f4a34', hair='#6b6b6b', h=1.0, w=1.1, helmet=True, belt='#3a2f22', beard='#6b6b6b')
DELGADO = Person('delgado', skin=SKINS[4], top=OLIVE2, legs=TROU, hair='#1a1410', h=0.97, helmet=True, bag=True, belt='#3a2f22')
RUIZ = Person('ruiz', skin=SKINS[1], top=OLIVE, legs=TROU, hair='#2a1b12', h=0.96, helmet=True, bag=True, belt='#3a2f22')
PRYCE = Person('pryce', skin=SKINS[0], top='#424e33', legs=TROU, hair='#3d2617', h=1.01, w=1.02, belt='#3a2f22')
for _p, _w in ((KOWALSKI, 'KOWALSKI'), (BISHOP, 'BISHOP'), (HART, 'HART'), (DELGADO, 'DELGADO'), (RUIZ, 'RUIZ'), (PRYCE, 'PRYCE')): _p.who = _w
HARM = box('harm', (0.16, 0.05, 0.035), (0, 0, 0), '#8a8f96', BISHOP.hand, bevel=0.008)
box('radioset', (0.3, 0.13, 0.4), (0, 0.26, 0.28), '#3d4531', RUIZ.torso, bevel=0.02)
EXTRAS = []
for i in range(6):
    e = Person('vex%d' % i, skin=SKINS[i % len(SKINS)], top=R.choice([OLIVE, OLIVE2]), legs=TROU, hair=HAIRS[i % len(HAIRS)], h=R.uniform(0.95, 1.02), helmet=(i % 2 == 0), bag=(i % 3 == 0))
    EXTRAS.append(e)
# the POV rifle (rides in the camera's hands on the trail and in the ditch)
RIFLE = empty('rifle', (0.20, -0.52, -0.42), HANDS); RIFLE.rotation_euler = (0.35, 0, 0.15)
box('rbody', (0.07, 0.09, 0.62), (0, 0, 0), '#2e2e2a', RIFLE, static=False, bevel=0.01)
cyl('rbarrel', 0.013, 0.42, (0, 0.01, -0.5), '#242422', RIFLE, rot=(math.pi / 2, 0, 0), verts=8, static=False)
box('rmag', (0.05, 0.16, 0.09), (0, -0.11, -0.05), '#3a3a36', RIFLE, rot=(0.35, 0, 0), static=False)
box('rstock', (0.06, 0.11, 0.24), (0, -0.02, 0.4), '#4a3a26', RIFLE, static=False, bevel=0.01)
finalize_batches()


# ================================================================== camera: 22 setups (STYLE-SPEC-72HOURS.md)
def S_(name, t0, t1, keys, look, lens=21, z=1.52):
    return dict(name=name, t0=t0, t1=t1, keys=keys, look=look, lens=lens, z=z)
SEGS = [
    S_('B1', 4.6, 7.9, [(4.6, JX - 9, JY - 3), (6.2, JX - 5.5, JY + 0.5), (7.9, JX - 3.2, JY + 2.6)],
       [(0, (JX + 1.5, JY + 4.5, 1.55)), (7.3, (JX - 0.5, JY + 2.2, 1.3))]),
    S_('B2', 7.9, 11.0, [(7.9, JX - 2.6, JY + 1.2), (9.5, JX - 1.6, JY + 1.9), (11.0, JX - 1.0, JY + 2.4)],
       [(0, (JX + 0.9, JY + 3.8, 1.45)), (10.2, (JX - 0.4, JY + 2.4, 1.3))]),
    S_('B3', 11.0, 14.2, [(11.0, JX - 3.4, JY + 0.8), (12.6, JX - 2.8, JY + 1.6), (14.2, JX - 2.2, JY + 2.2)],
       [(0, (JX - 0.5, JY + 2.2, 1.28))]),
    S_('B4', 14.2, 17.4, [(14.2, JX - 0.8, JY + 0.2), (15.8, JX - 0.2, JY + 1.0), (17.4, JX + 0.4, JY + 1.8)],
       [(0, (JX - 0.5, JY + 2.2, 1.28)), (16.6, (JX - 0.4, JY + 2.1, 0.95))]),
    S_('B5', 17.4, 20.5, [(17.4, JX + 1.8, JY + 0.6), (19.0, JX + 0.6, JY + 2.2), (20.5, JX - 0.6, JY + 3.4)],
       [(0, (JX - 3.2, JY + 4.8, 1.55)), (19.8, (JX - 0.5, JY + 2.2, 1.28))]),
    S_('B6', 20.5, 23.9, [(20.5, JX - 1.8, JY + 3.0), (22.2, JX - 2.2, JY + 3.8), (23.9, JX - 2.4, JY + 4.2)],
       [(0, (JX - 3.2, JY + 4.8, 1.55))], lens=24),
    S_('B7', 23.9, 27.2, [(23.9, JX - 2.0, JY + 2.6), (25.5, JX - 1.2, JY + 2.4), (27.2, JX - 0.4, JY + 2.8)],
       [(0, (JX - 0.5, JY + 2.2, 1.28)), (26.4, (JX + 0.6, JY + 3.4, 1.3))]),
    S_('B8', 27.2, 30.0, [(27.2, JX + 0.2, JY + 3.4), (28.6, JX + 0.8, JY + 6.0), (30.0, JX + 0.6, JY + 9.5)],
       [(0, (JX + 2.8, JY + 6.2, 1.6)), (28.55, (JX - 7, JY - 3, 1.2)), (29.15, (JX, JY + 24, 1.3))]),
    S_('T1', 31.4, 34.6, [(31.4, JX, JY + 28), (33.0, JX + 0.5, JY + 31), (34.6, JX + 1, JY + 34.5)],
       [(0, (JX + 2, JY + 52, 1.2)), (32.8, (JX + 1.6, JY + 41, 1.5))]),
    S_('T2', 34.6, 37.6, [(34.6, JX + 1.2, JY + 38), (36.1, JX + 0.8, JY + 41), (37.6, JX + 0.4, JY + 44)],
       [(0, (JX + 1, JY + 55, 1.2)), (36.35, (JX - 0.6, JY + 36.5, 1.4)), (37.15, (JX + 0.6, JY + 52, 1.2))]),
    S_('T3', 37.6, 40.6, [(37.6, JX + 0.2, JY + 47), (39.1, JX - 0.2, JY + 50), (40.6, JX - 0.4, JY + 52.5)],
       [(0, (JX, JY + 62, 1.1)), (39.45, (JX + 0.2, JY + 58, 0.2))]),
    S_('T4', 40.6, 43.6, [(40.6, JX - 0.3, JY + 53), (42.1, JX, JY + 55), (43.6, JX + 0.2, JY + 56.5)],
       [(0, (JX + 0.2, JY + 58, 0.28)), (42.9, (JX + 0.6, JY + 57.6, 0.1))], lens=24, z=1.02),
    S_('T5', 43.6, 46.8, [(43.6, JX + 0.2, JY + 56.5), (45.2, JX + 0.4, JY + 59), (46.8, JX + 0.6, JY + 61.5)],
       [(0, (JX + 1.0, JY + 62.5, 1.5)), (45.8, (JX + 1.0, JY + 63, 1.5))]),
    S_('T6', 46.8, 49.9, [(46.8, JX + 0.6, JY + 61.5), (48.3, JX + 0.9, JY + 64), (49.9, JX + 1.2, JY + 66.5)],
       [(0, (JX + 1.4, JY + 68, 1.5)), (47.6, (JX + 1.0, JY + 67.8, 0.05)), (49.2, (JX + 1.6, JY + 74, 1.2))]),
    S_('T7', 49.9, 52.9, [(49.9, JX + 1.2, JY + 66.5), (51.4, JX + 1.6, JY + 69.5), (52.9, JX + 2.0, JY + 72)],
       [(0, (JX + 2.2, JY + 80, 1.2)), (50.82, (JX + 0.2, JY + 62.5, 1.2)), (52.3, (JX + 2.4, JY + 80, 1.2))]),
    S_('T8', 52.9, 55.7, [(52.9, JX + 2.0, JY + 72), (54.3, JX + 2.4, JY + 74.5), (55.7, JX + 2.8, JY + 77)],
       [(0, (JX + 3.7, JY + 73.2, 1.45))]),
    S_('T9', 55.7, 58.0, [(55.7, JX + 2.8, JY + 77), (56.8, JX + 3.4, JY + 80), (58.0, JX + 4.0, JY + 83)],
       [(0, (JX + 5, JY + 95, 1.1)), (57.2, (JX + 5.5, JY + 92, 1.15))]),
    S_('A1', 59.4, 62.4, [(59.4, AX - 6.3, AY - 4), (60.9, AX - 3.5, AY - 1.5), (62.4, AX - 1.5, AY + 0.5)],
       [(0, (AX + 2, AY + 16, 1.2)), (60.42, (AX - 11, AY + 2, 1.3))]),
    S_('A2', 62.4, 65.4, [(62.4, AX - 1.5, AY + 0.5), (63.9, AX - 0.6, AY + 2), (65.4, AX + 0.3, AY + 3.5)],
       [(0, (AX - 3.2, AY - 7.5, 0.7)), (64.9, (AX - 1.6, AY - 6.5, -0.3))], z=0.85),
    S_('A3', 65.4, 68.4, [(65.4, AX + 0.3, AY + 3.5), (66.9, AX + 1.1, AY + 5), (68.4, AX + 1.7, AY + 6.2)],
       [(0, (AX + 2.6, AY + 4.6, 1.05))], z=0.88),
    S_('A4', 68.4, 71.4, [(68.4, AX + 1.7, AY + 6.2), (69.9, AX + 2.3, AY + 7.4), (71.4, AX + 2.9, AY + 8.6)],
       [(0, (AX - 11, AY + 8, 1.3)), (69.25, (AX + 14, AY - 2, 1.3)), (69.95, (AX + 9, AY + 30, 1.2))], z=0.88),
    S_('A5', 71.4, 74.0, [(71.4, AX + 2.9, AY + 8.6), (72.7, AX + 3.5, AY + 10), (74.0, AX + 4.1, AY + 11.4)],
       [(0, (AX + 3.4, AY + 9.2, 1.0)), (72.5, (AX + 10, AY + 32, 1.3))], z=0.9),
]
def seg_of(v):
    for s in SEGS:
        if s['t0'] <= v < s['t1']: return s
    return None
def shot_of(v):
    for a, b, n in ((BASE[0], BASE[1], 'base'), (TRAIL[0], TRAIL[1], 'trail'), (AMBUSH[0], AMBUSH[1], 'ambush')):
        if a <= v < b: return n
    return None
def path_of(v):
    s = seg_of(v)
    return s['keys'] if s else SEGS[0]['keys']
def fwd_dir(v):
    p = path_of(v); a = spath(p, v); b = spath(p, v + 0.25)
    d = Vector((b[0] - a[0], b[1] - a[1], 0))
    return d.normalized() if d.length > 1e-3 else Vector((0, 1, 0))
def camV(v):
    s = seg_of(v); x, y = spath(s['keys'], v)
    creep = s['name'] == 'T4'
    bob = 0.008 * math.sin(v * 1.5) if creep else 0.026 * math.sin(v * 2 * math.pi * 1.9) + 0.006 * math.sin(v * 2 * math.pi * 0.9 + 1.0)
    z = s['z'] + bob
    if s['name'] == 'A1': z = L(1.52, 0.85, ss(60.4, 61.2, v)) + bob * 0.4     # the dive into the ditch
    s1 = shake(v, 50.8, 0.9, 0.05, 14) if s['name'] == 'T7' else (shake(v, 60.4, 1.6, 0.05, 12) if s['name'] == 'A1' else (0, 0, 0))
    return dict(loc=(x + s1[0], y + s1[1], z + s1[2]), look=looks(v, s['look']), lens=s['lens'])
def set_camV(v):
    c = camV(v); nw = NOWV[0] or 0
    CAM.location = (c['loc'][0] + 0.016 * math.sin(nw * 2.1), c['loc'][1] + 0.013 * math.sin(nw * 1.7 + 1), c['loc'][2] + 0.010 * math.sin(nw * 2.9 + 2))
    lk = (c['look'][0] + 0.07 * math.sin(nw * 0.9 + 0.5), c['look'][1] + 0.07 * math.sin(nw * 0.75 + 2.0), c['look'][2] + 0.035 * math.sin(nw * 1.15 + 1.0))
    CAM.rotation_euler = look_at(c['loc'], lk); CAM.data.lens = c['lens']; return c
def rel(v, side, fwd, dz=0.0):
    x, y = spath(path_of(v), v); fd = fwd_dir(v); left = Vector((-fd.y, fd.x, 0))
    p = Vector((x, y, 0)) + fd * fwd + left * side
    return p.x, p.y

# ================================================================== per-frame animation
def animateV(v):
    sh = shot_of(v)
    for o, *_ in COL: o.hide_render = True
    for o, *_ in UMB: o.hide_render = True
    if ENGINE != 'WORKBENCH':
        if sh == 'base': SUN.data.energy = 1.15; SUN.data.color = (1.0, 0.82, 0.62); BGN.inputs[1].default_value = 1.0
        elif sh == 'trail': SUN.data.energy = 0.6; SUN.data.color = (0.95, 0.85, 0.66); BGN.inputs[1].default_value = 0.75
        elif sh == 'ambush': SUN.data.energy = 0.55; SUN.data.color = (1.0, 0.8, 0.6); BGN.inputs[1].default_value = 0.7
    cx, cy = spath(path_of(v), v); fd = fwd_dir(v); left = Vector((-fd.y, fd.x, 0))
    face = math.atan2(fd.x, -fd.y)
    # leaves drift around the camera in every outdoor frame
    for o, (ox, oy, ph, spd) in zip(LEAF, LEAFP):
        h = 7.0; z = (h - ((v * spd + ph * h) % h))
        p = Vector((cx, cy, 0)) + left * ox + fd * oy
        o.location = (p.x, p.y, z - 0.4); o.hide_render = False
    # muzzle flashes: the fight is flashes in a treeline, nothing more
    for k, o in enumerate(FLASH):
        on = (sh == 'ambush' and v >= 60.4 and math.sin(v * 31.7 + k * 17.3) * math.sin(v * 7.9 + k * 3.1) > 0.86)
        o.hide_render = not on
        if on: o.scale = (1.4, 1.4, 1.4)
    # the cook fire + its smoke (base only)
    VFIRE.hide_render = sh != 'base'
    if sh == 'base':
        VFIRE.scale = (1 + 0.12 * math.sin(v * 9.1), 1 + 0.1 * math.sin(v * 7.3 + 1), 1 + 0.16 * math.sin(v * 11.7))
        for k, o in enumerate(SMK):
            fr = ((v * 0.45 + k * 0.9) % 3.2) / 3.2
            o.location = (JX - 4 + fr * 1.1, JY + 3 + fr * 0.4, 0.9 + fr * 3.2); o.scale = (0.6 + fr * 1.5,) * 3; o.hide_render = False
    else:
        for o in SMK: o.hide_render = True
    HARM.hide_render = sh != 'base'
    if sh == 'base':
        KOWALSKI.pose(v, JX + 1.5, JY + 4.5, yaw_to(-4.7, -2.0), z=GZ,
                      point=sched(v, [(0, 0.0), (5.9, 0.85), (6.9, 0.0)], 0.18))
        BISHOP.pose(v, JX - 0.5, JY + 2.2, yaw_to(2.0, 2.3), z=GZ, sit=True,
                    phone=sched(v, [(0, 0.75), (12.55, 0.0), (16.2, 0.75), (19.9, 0.0)], 0.3),
                    shrug=sched(v, [(0, 0.0), (13.3, 0.7), (14.3, 0.0)], 0.18))
        HART.pose(v, JX - 3.2, JY + 4.8, yaw_to(1.5, -0.5), z=GZ,
                  point=sched(v, [(0, 0.0), (20.9, 0.7), (21.9, 0.0)], 0.18))
        DELGADO.pose(v, JX - 6.5, JY + 0.5, yaw_to(0.9, 0.8), z=GZ)
        RUIZ.pose(v, JX - 5.6, JY + 1.3, yaw_to(-0.9, -0.8), z=GZ,
                  wave=sched(v, [(0, 0.0), (11.0, 0.6), (12.2, 0.0)], 0.3))
        if v < 27.2:
            PRYCE.pose(v, JX + 9, JY - 3, yaw_to(-6, -6), z=GZ)
        elif v < 29.9:
            pp = spath([(27.2, JX + 9, JY - 3), (29.9, JX + 2.8, JY + 6.2)], v)
            PRYCE.pose(v, pp[0], pp[1], yaw_to(-6.2, 9.2), z=GZ, mode='walk', speed=1.1,
                       wave=sched(v, [(0, 0.0), (28.25, 0.85), (29.15, 0.0)], 0.18))
        else:
            PRYCE.pose(v, JX + 2.8, JY + 6.2, yaw_to(-6.2, 9.2), z=GZ,
                       wave=sched(v, [(0, 0.0), (28.25, 0.85), (29.15, 0.0)], 0.18))
        e0 = spath([(4.6, JX - 14, JY - 6), (17.0, JX + 12, JY - 2), (30.0, JX - 14, JY - 6)], v)
        EXTRAS[0].pose(v, e0[0], e0[1], yaw_to(1, 0.2), z=GZ, mode='walk', speed=0.9)
        e1 = spath([(4.6, JX + 14, JY + 12), (30.0, JX - 12, JY + 14)], v)
        EXTRAS[1].pose(v, e1[0], e1[1], yaw_to(-1, 0.1), z=GZ, mode='walk', speed=0.85)
        EXTRAS[2].pose(v, JX + 6.8, JY - 3.2, yaw_to(-0.5, -1), z=GZ,
                       bend=sched(v, [(0, 0.0), (8.0, 0.6), (10.0, 0.0), (18.0, 0.6), (20.0, 0.0), (26.0, 0.6), (28.0, 0.0)], 0.5))
        EXTRAS[3].pose(v, JX - 15.5, JY + 12.5, yaw_to(0.3, 1), z=GZ, look=0.5)
        EXTRAS[4].pose(v, JX - 4.8, JY + 4.3, yaw_to(0.8, -1.3), z=GZ, sit=True)
        e5 = spath([(4.6, JX + 16, JY - 6), (30.0, JX + 16, JY + 16)], v)
        EXTRAS[5].pose(v, e5[0], e5[1], yaw_to(0, 1), z=GZ, mode='walk', speed=0.8, carry=0.7)
    elif sh == 'trail':
        freeze = 42.8 <= v < 49.6
        mode = 'idle' if freeze else 'walk'
        kf = 8.5 if v < 37.6 else (2.4 if v < 49.9 else 5.5)
        kx, ky = rel(v, 0.4, kf)
        KOWALSKI.pose(v, kx, ky, face, z=ground_zv(kx, ky), mode=mode, speed=1.15, crouch=0.45 if freeze else 0.0,
                      point=max(sched(v, [(0, 0.0), (33.05, 0.9), (34.05, 0.0)], 0.18), sched(v, [(0, 0.0), (49.0, 0.8), (49.85, 0.0)], 0.18)),
                      wave=sched(v, [(0, 0.0), (46.9, 0.7), (48.4, 0.0)], 0.3))
        bs, bf = (1.7, -1.3) if v >= 52.9 else (-1.0, -2.2)
        bx, by = rel(v, bs, bf)
        BISHOP.pose(v, bx, by, face, z=ground_zv(bx, by), mode=mode, speed=1.15,
                    point=sched(v, [(0, 0.0), (40.15, 0.85), (41.15, 0.0)], 0.18),
                    panic=max(sched(v, [(0, 0.0), (52.95, 0.8), (54.55, 0.0)], 0.25), sched(v, [(0, 0.0), (50.85, 0.45), (51.6, 0.0)], 0.2)))
        hx, hy = rel(v, 1.5, -3.4)
        HART.pose(v, hx, hy, face + sched(v, [(0, 0.0), (51.0, 0.9), (52.6, 0.0)], 0.3, True), z=ground_zv(hx, hy), mode=mode, speed=1.15,
                  panic=sched(v, [(0, 0.0), (50.85, 0.4), (51.6, 0.0)], 0.2))
        if v < 50.8:
            dx, dy = rel(v, 0.7, -5.5)
            DELGADO.pose(v, dx, dy, face, z=ground_zv(dx, dy), mode=mode, speed=1.15)
        else:
            DELGADO.pose(v, 0, 4200, 0)
        rx, ry = rel(v, -1.7, -8.2)
        RUIZ.pose(v, rx, ry, face, z=ground_zv(rx, ry), mode=mode, speed=1.15)
        PRYCE.pose(v, 0, 4250, 0)
        for i, e in enumerate(EXTRAS): e.pose(v, 0, 4300 + i * 10, 0)
    elif sh == 'ambush':
        cr = 0.85 * ss(60.4, 61.2, v)
        walking = v < 60.4
        kx, ky = rel(v, -1.2, 1.5)
        KOWALSKI.pose(v, kx, ky, face, z=ground_zv(kx, ky), mode='walk' if walking else 'idle', speed=1.2, crouch=cr,
                      point=sched(v, [(0, 0.0), (60.5, 0.9), (61.5, 0.0)], 0.15))
        bx, by = rel(v, 0.9, -1.0)
        BISHOP.pose(v, bx, by, face, z=ground_zv(bx, by), mode='walk' if walking else 'idle', speed=1.2, crouch=cr,
                    panic=0.5 * (1 - ss(63.0, 66.0, v)) + 0.15)
        hx, hy = rel(v, 1.6, 0.6)
        HART.pose(v, hx, hy, face - 1.1, z=ground_zv(hx, hy), mode='walk' if walking else 'idle', speed=1.2, crouch=cr,
                  point=sched(v, [(0, 0.0), (67.35, 0.8), (68.35, 0.0)], 0.18))
        DELGADO.pose(v, 0, 4200, 0); RUIZ.pose(v, 0, 4300, 0); PRYCE.pose(v, 0, 4250, 0)
        for i, e in enumerate(EXTRAS): e.pose(v, 0, 4400 + i * 10, 0)
    else:
        for p in (KOWALSKI, BISHOP, HART, DELGADO, RUIZ, PRYCE): p.pose(v, 0, 4200, 0)
        for i, e in enumerate(EXTRAS): e.pose(v, 0, 4500 + i * 10, 0)
    # ---- the Pompeii cast stays parked, far from this war
    JULIA.pose(v, 30, 3400, 0); LIVIA.pose(v, 30, 3410, 0); SECUNDUS.pose(v, 30, 3420, 0)
    AURELIA.pose(v, 30, 3430, 0); GAIUS.pose(v, 30, 3440, 0)
    FELIX.z = 0.0; FELIX.pose(v, 30, 3600, 0)
    DONKEY.pose(v, 30, 3500, 0)
    for (g, m), *_ in CARTS: g.location = (0, 3600, 0)
    _handsV(v, sh)

def _handsV(v, sh):
    TABLET_H.hide_render = True; hide_tree(PEEL, True); hide_tree(LOAF_H, True)
    for o_ in (TABLET_T, JAR): o_.hide_render = True
    hide_tree(LOAF_A, True)
    for o_ in DUST + PUMICE: o_.hide_render = True
    hide_tree(RIFLE, sh == 'base' or sh is None)
    R = (0.26, -0.56, -0.44), (0.45, 0, 0.5)
    if sh == 'base':
        if 16.9 < v < 17.9:      # "Check your straps" — point at Bishop
            place_arm(ARM_R, FING_R, True, (-0.05, -0.34, -0.52), (1.3, 0, -0.1), curl=0.1)
        else:
            place_arm(ARM_R, FING_R, True, R[0], R[1], curl=0.9)
        if 24.7 < v < 25.7:      # "we walk him home" — reach toward the kid
            place_arm(ARM_L, FING_L, True, (-0.18, -0.34, -0.5), (1.1, 0, -0.2), curl=0.3)
        else:
            place_arm(ARM_L, FING_L, True, (-0.14, -0.22, -0.50), (1.25, 0, -0.2), curl=0.35)
    elif sh in ('trail', 'ambush'):
        # both hands on the rifle, except the authored gesture windows
        place_arm(ARM_R, FING_R, True, (0.24, -0.52, -0.40), (0.55, 0, 0.35), curl=0.7)
        place_arm(ARM_L, FING_L, True, (-0.05, -0.55, -0.55), (0.9, 0, -0.1), curl=0.5)
        if 36.6 < v < 37.4:      # "Spacing" — right arm sweeps the line out
            place_arm(ARM_R, FING_R, True, (0.34, -0.40, -0.50), (0.2, 0, 0.9), curl=0.2)
        elif 43.0 < v < 44.2:    # "Nobody move" — palm up, stop
            place_arm(ARM_R, FING_R, True, (0.20, -0.35, -0.55), (1.5, 0, 0.2), curl=0.05)
        elif 47.2 < v < 48.2:    # step where I step — left hand points at the footprints
            place_arm(ARM_L, FING_L, True, (-0.10, -0.38, -0.55), (1.45, 0, -0.1), curl=0.1)
        elif 56.0 < v < 56.9:    # "Move" — point up the trail
            place_arm(ARM_R, FING_R, True, (0.10, -0.36, -0.55), (1.35, 0, 0.1), curl=0.1)
        elif 63.8 < v < 66.0:    # calling Ruiz — right hand at the shoulder set
            place_arm(ARM_R, FING_R, True, (0.30, -0.25, -0.25), (2.4, 0, 0.6), curl=0.8)
        elif 71.0 < v < 71.8:    # "LZ ahead" — point
            place_arm(ARM_R, FING_R, True, (0.10, -0.36, -0.55), (1.35, 0, 0.1), curl=0.1)
        elif 72.6 < v < 73.4:    # "or we dig in" — palm down
            place_arm(ARM_R, FING_R, True, (0.16, -0.42, -0.52), (1.1, 0, 0.1), curl=0.25)
    else:
        place_arm(ARM_R, FING_R, True, R[0], R[1], curl=0.9)
        place_arm(ARM_L, FING_L, True, (-0.14, -0.22, -0.50), (1.25, 0, -0.2), curl=0.35)

# ================================================================== collision check
_BVHv = None
def bvhv():
    global _BVHv
    if _BVHv is None:
        dg = bpy.context.evaluated_depsgraph_get(); verts = []; polys = []
        for o in STATIC:
            if o.type != 'MESH' or o.hide_render or o.dimensions.length > 3000: continue
            oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = o.matrix_world; off = len(verts)
            verts += [mw @ vv.co for vv in me.vertices]; polys += [[off + i for i in p.vertices] for p in me.polygons]
            oe.to_mesh_clear()
        _BVHv = BVHTree.FromPolygons(verts, polys)
    return _BVHv
CHARSv = [KOWALSKI, BISHOP, HART, DELGADO, RUIZ, PRYCE]
def ground_zv(x, y):
    """the ditch cross-section (matches the built geometry): west bank top
    0.145, channel floor -0.55, east bank top 0.0, flat 0.0 elsewhere"""
    if AY - 11 < y < AY + 15:
        if AX - 3.4 < x <= AX - 2.0: return 0.145
        if AX - 2.0 < x < AX + 3.0: return -0.55
        if AX + 3.0 <= x < AX + 4.6: return 0.0
    return GZ
def checkv(frames):
    bad = []; prev = None; prevseg = None
    for f in frames:
        NOWV[0] = f / FPS; v = W(NOWV[0]); sg = seg_of(v)
        if not sg: prev = None; continue
        animateV(v); set_camV(v); bpy.context.view_layer.update()
        p = CAM.matrix_world.translation.copy(); tr = bvhv()
        hit = tr.find_nearest(p)
        if hit[0] is not None and hit[3] < 0.12: bad.append((f, sg['name'], 'near', round(hit[3], 3)))
        if prev is not None and prevseg == sg['name']:
            d = p - prev
            if d.length > 1e-4:
                h = tr.ray_cast(prev, d.normalized(), d.length)
                if h[0] is not None: bad.append((f, sg['name'], 'cross', round(h[3], 3)))
        for per in CHARSv + EXTRAS:
            for part in (per.head, per.torso, per.hip):
                if (part.matrix_world.translation - p).length < 0.32: bad.append((f, sg['name'], 'body:' + per.name, round((part.matrix_world.translation - p).length, 2)))
        for per in CHARSv:
            if per.root.location.x < -3000 or per.root.location.x > 2000 and per.root.location.y > 3000: pass
            if per.root.location.y > 3000: continue
            g = ground_zv(per.root.location.x, per.root.location.y)
            if abs(per.root.location.z - g) > 0.05: bad.append((f, sg['name'], 'float:' + per.name, round(per.root.location.z - g, 3)))
        for per in CHARSv:
            if per.root.location.y > 3000: continue
            for tx, ty, tr_ in TREES_POS:
                d2 = (per.root.location.x - tx) ** 2 + (per.root.location.y - ty) ** 2
                if d2 < (tr_ + 0.38) ** 2: bad.append((f, sg['name'], 'tree:' + per.name, round(math.sqrt(d2) - tr_, 2)))
            for bx, by, br_ in BRUSH_POS:
                d2 = (per.root.location.x - bx) ** 2 + (per.root.location.y - by) ** 2
                if d2 < (br_ + 0.38) ** 2: bad.append((f, sg['name'], 'brush:' + per.name, round(math.sqrt(d2) - br_, 2)))
        for tx, ty, tr_ in TREES_POS:
            d2 = (p.x - tx) ** 2 + (p.y - ty) ** 2
            if d2 < (tr_ + 0.10) ** 2: bad.append((f, sg['name'], 'tree:cam', round(math.sqrt(d2) - tr_, 2)))
        prev = p.copy(); prevseg = sg['name']
    return bad

# ================================================================== main
if __name__ == '__main__' and not os.environ.get('NORUN'):
    out = ARGS[0] if ARGS else '/tmp/fviet1/'
    a = int(ARGS[1]) if len(ARGS) > 1 else int(Winv(BASE[0]) * FPS); b = int(ARGS[2]) if len(ARGS) > 2 else int(Winv(AMBUSH[1]) * FPS) + 1
    step = int(ARGS[3]) if len(ARGS) > 3 else 1
    os.makedirs(out, exist_ok=True)
    if os.environ.get('MP4'):
        _last = [None]
        def _h(scene, *args):
            NOWV[0] = scene.frame_current / FPS; v = W(NOWV[0])
            if seg_of(v): animateV(v); set_camV(v); _last[0] = v
            elif _last[0] is not None: animateV(_last[0]); set_camV(_last[0])
            else: animateV(BASE[0]); set_camV(BASE[0])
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
        frames = [f for f in frames if seg_of(W(f / FPS))]
    else:
        frames = [f for f in range(a, b, step) if seg_of(W(f / FPS))]
    if os.environ.get('CHECK'):
        bad = checkv(frames)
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
        animateV(v); set_camV(v)
        S.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        print('FRAME', f, round(time.time() - t0, 2), flush=True)
