"""povworld.py — PovInTime WORLD LAYER for the Chernobyl-kit fork (pombase.py + chcore.py).
Fixes the four 'empty world' defects in one module:
  1. LIFE      — background people that actually walk (lanes, loops, ping-pong, dwell stops), idlers that
                 chat/work/gesture, herds that graze and wander, flags/cloth that flutter, smoke, birds,
                 flickering lamps. Collision-free BY CONSTRUCTION (equal-speed lanes, fixed spacing) and
                 deterministic in t (pure function of time -> never teleports, safe for frame-by-frame renders).
  2. BUILDINGS — house()/street_row(): textured walls, plinth, parapet, protruding roof beams, real-looking
                 doors + frames + steps, framed windows (lit at night), awnings, stairs to the roof,
                 roof clutter, jars, hanging rugs, lamp niches. Seeded variation, never two alike.
  3. LANDMARKS — inn(), checkpoint(), market(), well(), trees, field walls, sheepfold, cave_stable(),
                 milestone(), far_town(): set pieces that make a location readable in one glance.
  4. HORIZON   — horizon(): rolling ground that never ends, three hill rings with aerial-perspective
                 colour, far ridges, and transparent haze bands that melt the land into the sky dome.

Usage inside an episode script (after chcore.py, before post_build):
    exec(open(os.path.join(_D, 'povworld.py')).read())
    horizon(SX, 0, mood='dusk')                       # per set
    doors = street_row(SX - 30, 6.0, SX + 30, side=+1, seed=4, night=False)
    LIFE.lane('bstreet', [(SX - 28, 2.4), (SX + 28, 2.4)], n=6, two_way=True, speed=1.05, seed=5, shot='S3')
    ...
    def animate(t):
        LIFE.update(t, shot_of(t))                    # one call drives every background system
        ...
    SETCHARS[...] += LIFE.people(shot)                # so the NPCCHECK collision gate covers them
Requires textures from mktex_world.py in tex/ (nat_*.png)."""
import math, random
from mathutils import Vector, Matrix, Euler

# ------------------------------------------------------------------ palettes (toon, period-appropriate)
WALLS = {'mud': ('#cfa77a', 'nat_mud.png'), 'lime': ('#e8dcc4', 'nat_lime.png'), 'stone': ('#c9b28c', 'nat_stone.png'),
         'field': ('#a89676', 'nat_fieldstone.png')}
WOOD = '#7a5434'; WOOD_D = '#5a3c24'; DARK = '#1a120c'; GLOW = '#ffb35a'
CLOTH = ['#a8352c', '#2f5d8a', '#c99a2e', '#5f7d3a', '#7a3f6e', '#d2c3a2', '#8a5a2e', '#3f6f6a']
TUNICS = ['#b9a27e', '#8a6a48', '#6d5a44', '#a07850', '#c8b896', '#5e6a52', '#7a4a3a', '#4f5a6a', '#9a8a6a', '#6a4a5a']
HEADW = ['#d8ccb0', '#c2b090', '#8a2c2c', '#3a4a6a', '#e0d8c8', '#6a5a3a']
MOODS = {   # ground, hill, haze, far ridge — haze colour should match the bottom of the sky texture used by dome()
    'day':   ('#b89c6e', '#9c8a5e', '#d8d2c0', '#a8a89c'),
    'dusk':  ('#9a7a58', '#7a5e4a', '#e09a6a', '#8a6070'),
    'night': ('#2a2c34', '#1e2230', '#2a3450', '#161c2c'),
    'dawn':  ('#a88a6a', '#8a6e60', '#e8b89a', '#9a8090'),
}

def _rot2(x, y, a): c, s = math.cos(a), math.sin(a); return x * c - y * s, x * s + y * c
def _lerpc(a, b, u):
    a = a.lstrip('#'); b = b.lstrip('#')
    ca = [int(a[i:i + 2], 16) for i in (0, 2, 4)]; cb = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return '#%02x%02x%02x' % tuple(int(L(x, y, u)) for x, y in zip(ca, cb))
def _shade(c, k): return _lerpc(c, '#000000', k) if k > 0 else _lerpc(c, '#ffffff', -k)

class Frame:
    """local building frame: origin (x,y), yaw. All builders place geometry through this, so any piece rotates."""
    def __init__(s, x, y, yaw=0.0): s.x, s.y, s.yaw = x, y, yaw
    def w(s, lx, ly, lz=0.0):
        rx, ry = _rot2(lx, ly, s.yaw); return (s.x + rx, s.y + ry, lz)
    def box(s, name, size, l, col, rot=(0, 0, 0), **mk):
        return box(name, size, s.w(*l), col, rot=(rot[0], rot[1], rot[2] + s.yaw), **mk)
    def cyl(s, name, r, depth, l, col, rot=(0, 0, 0), **mk):
        # rotations about local x/y must be re-expressed after yaw: build the full matrix
        R_ = (Matrix.Rotation(s.yaw, 3, 'Z') @ Euler(rot).to_matrix()).to_euler()
        return cyl(name, r, depth, s.w(*l), col, rot=tuple(R_), **mk)
    def sph(s, name, r, l, col, **mk): return sphere(name, r, s.w(*l), col, **mk)

# ================================================================== 2. BUILDINGS
def house(x, y, w, d, h, yaw=0.0, style='mud', col=None, door=True, night=False, seed=1, floors=None, glow=0.35,
          awning=None, stair=None, clutter=True, rug=None, jars=True, beams=True, open_door=False):
    """Flat-roofed Levantine house. Front face is local -y (yaw=0 -> faces -Y, the default camera side).
    Returns dict(door=(x,y) world point 0.8 m in front of the door, front=world centre of the facade, top=h)."""
    r = random.Random(seed); F = Frame(x, y, yaw)
    base, img = WALLS[style]; col = col or _shade(base, r.uniform(-0.12, 0.10))
    floors = floors or (2 if h > 4.6 else 1)
    # body + darker splash plinth + parapet + roof slab
    if open_door and door:
        dw = 1.0; dx = r.uniform(-w * 0.2, w * 0.2)
        F.box('hbody', (w, d - 0.3, h), (0, 0.15, h / 2), col, img=img, tile=2.5)
        F.box('hfrontL', ((w / 2 + dx - dw / 2), 0.3, h), ((-w / 2 + dx - dw / 2) / 2, -d / 2 + 0.15, h / 2), col, img=img, tile=2.5)
        F.box('hfrontR', ((w / 2 - dx - dw / 2), 0.3, h), ((w / 2 + dx + dw / 2) / 2, -d / 2 + 0.15, h / 2), col, img=img, tile=2.5)
        F.box('hfrontT', (dw, 0.3, h - 2.0), (dx, -d / 2 + 0.15, 2.0 + (h - 2.0) / 2), col, img=img, tile=2.5)
        F.box('hdark', (dw, 0.2, 2.0), (dx, -d / 2 + 0.5, 1.0), DARK)
    else:
        F.box('hbody', (w, d, h), (0, 0, h / 2), col, img=img, tile=2.5)
        dx = r.uniform(-w * 0.2, w * 0.2)
    F.box('hplinth', (w + 0.06, d + 0.06, 0.38), (0, 0, 0.19), _shade(col, 0.28), img=img, tile=2.0)
    F.box('hroof', (w - 0.1, d - 0.1, 0.12), (0, 0, h + 0.02), '#a08a62', img='nat_reed.png', tile=1.5)
    ph = 0.45 + r.uniform(-0.1, 0.15); pt = 0.2
    for sx in (-1, 1): F.box('hpar', (pt, d, ph), (sx * (w / 2 - pt / 2), 0, h + ph / 2), col, img=img, tile=2.5)
    for sy in (-1, 1): F.box('hpar', (w, pt, ph), (0, sy * (d / 2 - pt / 2), h + ph / 2), col, img=img, tile=2.5)
    F.box('hcap', (w + 0.08, 0.26, 0.06), (0, -d / 2 + 0.1, h + ph + 0.03), _shade(col, 0.12))
    # protruding roof beams (vigas) along the front, one row per floor
    if beams:
        n = max(3, int(w / 0.7))
        for fl in range(floors):
            zb = (h / floors) * (fl + 1) - 0.28
            for k in range(n):
                bx = -w / 2 + (k + 0.5) * w / n
                F.cyl('hviga', 0.07, 0.42, (bx, -d / 2 - 0.16, zb), WOOD_D, rot=(math.pi / 2, 0, 0), verts=8)
    # door: frame, lintel, leaf (ajar), threshold step
    out = {'front': F.w(0, -d / 2 - 0.2), 'top': h}
    if door:
        dw, dh = 1.0, 1.95
        if not open_door: F.box('hdoorhole', (dw, 0.06, dh), (dx, -d / 2 - 0.01, dh / 2 + 0.05), DARK)
        F.box('hlintel', (dw + 0.5, 0.26, 0.2), (dx, -d / 2 - 0.08, dh + 0.15), WOOD, img='nat_wood.png', tile=0.8)
        for sx in (-1, 1): F.box('hjamb', (0.14, 0.18, dh), (dx + sx * (dw / 2 + 0.05), -d / 2 - 0.05, dh / 2 + 0.05), WOOD_D, img='nat_wood.png', tile=0.8)
        if not open_door:
            aj = r.choice([0.0, 0.0, 0.35, 0.6])
            F.box('hleaf', (dw * 0.5, 0.07, dh - 0.05), (dx - dw * 0.25 + 0.0, -d / 2 - 0.05 - aj * 0.22, dh / 2 + 0.05), WOOD, img='nat_wood.png', tile=0.6, rot=(0, 0, -aj))
        F.box('hstep', (dw + 0.4, 0.45, 0.14), (dx, -d / 2 - 0.25, 0.07), _shade(col, 0.35), img='nat_fieldstone.png', tile=0.8)
        out['door'] = F.w(dx, -d / 2 - 0.9)
        if night or r.random() < 0.5:
            F.box('hniche', (0.22, 0.05, 0.26), (dx + dw / 2 + 0.45, -d / 2 - 0.02, 2.05), GLOW if night else DARK, emit=4.0 if night else 0.0)
    # windows: small, deep, framed; some lit at night
    for fl in range(floors):
        zc = (h / floors) * fl + min(1.9, h / floors * 0.62)
        nwin = max(1, int(w / 2.4))
        for k in range(nwin):
            wx = -w / 2 + (k + 0.5) * w / nwin
            if door and fl == 0 and abs(wx - dx) < 1.1: continue
            ww, wh = r.choice([(0.45, 0.55), (0.55, 0.65), (0.35, 0.8)])
            lit = night and r.random() < glow
            F.box('hwin', (ww, 0.06, wh), (wx, -d / 2 - 0.01, zc), GLOW if lit else DARK, emit=3.5 if lit else 0.0)
            F.box('hwsill', (ww + 0.18, 0.16, 0.07), (wx, -d / 2 - 0.07, zc - wh / 2 - 0.03), _shade(col, 0.2))
            F.box('hwlin', (ww + 0.22, 0.14, 0.08), (wx, -d / 2 - 0.06, zc + wh / 2 + 0.04), WOOD_D)
            if r.random() < 0.4:   # one open shutter
                F.box('hshut', (ww * 0.55, 0.05, wh), (wx - ww * 0.55, -d / 2 - 0.05, zc), r.choice([WOOD, '#4a6a7a', '#6a4a3a']), img='nat_wood.png', tile=0.5, rot=(0, 0, 0.9))
        # side windows too, so houses read from an angle
        if r.random() < 0.7:
            for sx in (-1, 1):
                if r.random() < 0.5: continue
                lit = night and r.random() < glow
                F.box('hwinS', (0.06, 0.45, 0.55), (sx * (w / 2 + 0.01), r.uniform(-d / 4, d / 4), zc), GLOW if lit else DARK, emit=3.5 if lit else 0.0)
    # awning over door (striped cloth on two poles)
    if door and (awning or (awning is None and r.random() < 0.45)):
        ac = awning if isinstance(awning, str) else r.choice(CLOTH)
        F.box('hawn', (dw + 1.4, 1.05, 0.05), (dx, -d / 2 - 0.5, 2.35), ac, img='nat_stripe.png', tile=0.8, rot=(-0.28, 0, 0))
        for sx in (-1, 1): F.cyl('hapole', 0.035, 2.25, (dx + sx * (dw / 2 + 0.6), -d / 2 - 0.95, 1.12), WOOD_D, verts=6)
    # outside stair to the roof along one side wall
    if stair or (stair is None and r.random() < 0.35 and floors == 1):
        sx = r.choice([-1, 1]); n = int(h / 0.32)
        for k in range(n):
            F.box('hstair', (0.75, 0.36, 0.32 * (k + 1)), (sx * (w / 2 + 0.38), -d / 2 + 0.5 + k * 0.36 * (d - 0.8) / (n * 0.36), 0.16 * (k + 1)), _shade(col, 0.08), img=img, tile=2.0)
    # jars + baskets by the door
    if door and jars:
        for k in range(r.randint(1, 3)):
            jx = dx + (dw / 2 + 0.55 + k * 0.42) * r.choice([-1, 1])
            F.sph('hjar', (0.2, 0.2, 0.26), (jx, -d / 2 - 0.35, 0.26), r.choice(['#b06a3e', '#9a5a34', '#c8885a']))
            F.cyl('hjarn', 0.09, 0.12, (jx, -d / 2 - 0.35, 0.55), '#8a4a2a', verts=8)
    # roof clutter: firewood, a jar, drying cloth hung over the parapet
    if clutter:
        if r.random() < 0.6:
            for k in range(4): F.cyl('hwood', 0.06, 1.1, (w / 4 + k * 0.13, d / 4, h + 0.15 + (k % 2) * 0.1), WOOD_D, rot=(0, math.pi / 2, 0), verts=6)
        if r.random() < 0.5: F.sph('hrjar', (0.22, 0.22, 0.3), (-w / 4, d / 5, h + 0.3), '#b06a3e')
    if rug or (rug is None and r.random() < 0.4):
        rc = rug if isinstance(rug, str) else r.choice(CLOTH)
        F.box('hrug', (r.uniform(0.9, 1.6), 0.04, r.uniform(0.9, 1.4)), (r.uniform(-w / 4, w / 4), -d / 2 - 0.03, h + ph - 0.55), rc, img='nat_weave.png', tile=0.3)
    return out

def street_row(x0, y, x1, side=+1, depth=(5, 8), height=(3.2, 6.2), gap=(0.0, 1.6), seed=1, night=False, styles=('mud', 'mud', 'lime', 'stone'), **kw):
    """Pack houses along y=const from x0..x1. side=+1 -> houses on the +y side facing -y (towards a street at y);
    side=-1 -> houses on the -y side facing +y. Alley gaps between some houses add depth.
    Returns list of door points (world) — use them as walker dwell targets / idler spots."""
    r = random.Random(seed); x = x0; doors = []
    while x < x1 - 2.5:
        w = r.uniform(4.0, 7.5); w = min(w, x1 - x); d = r.uniform(*depth); h = r.uniform(*height)
        cx = x + w / 2; cy = y + side * d / 2
        o = house(cx, cy, w, d, h, yaw=0.0 if side > 0 else math.pi, style=r.choice(styles), night=night, seed=r.randint(0, 10 ** 6), **kw)
        if 'door' in o: doors.append(o['door'])
        x += w + (r.uniform(*gap) if r.random() < 0.45 else 0.0)
    return doors

def ground_strip(x0, y0, x1, y1, img='nat_road.png', col='#b89c74', tile=3.0, z=0.0):
    """textured street / road surface (sits 1 cm above the set ground so it wins z-fight)"""
    box('gstrip', (abs(x1 - x0), abs(y1 - y0), 0.04), ((x0 + x1) / 2, (y0 + y1) / 2, z + 0.01), col, img=img, tile=tile)

# ================================================================== 3. LANDMARKS (read-at-a-glance set pieces)
def inn(x, y, yaw=0.0, night=False, seed=11):
    """Bethlehem inn / caravanserai: two-storey block behind a courtyard wall with a big open gate, upper gallery
    with railing, lanterns either side of the gate, a hanging sign board (painted jar + bed-roll icon, no text),
    tethering rail with a trough, piled baggage. Returns dict(gate=(x,y) world point just outside the gate,
    keeper=(x,y,face) where the innkeeper stands in the gateway, lights=[...])."""
    F = Frame(x, y, yaw); r = random.Random(seed); col = '#d9c39c'
    # main block behind the courtyard
    F.box('inn_main', (14, 6, 6.4), (0, 9, 3.2), col, img='nat_stone.png', tile=2.6)
    F.box('inn_roof', (14.4, 6.4, 0.25), (0, 9, 6.5), '#8a6a44', img='nat_reed.png', tile=1.5)
    # upper gallery on posts facing the courtyard
    F.box('inn_gal', (13, 1.6, 0.18), (0, 5.2, 3.3), WOOD, img='nat_wood.png', tile=1.0)
    for k in range(7):
        gx = -6 + k * 2
        F.cyl('inn_post', 0.11, 3.3, (gx, 4.5, 1.65), WOOD_D, verts=8)
        F.box('inn_rail', (2.0, 0.06, 0.08), (gx + 1 if k < 6 else gx, 4.45, 4.25), WOOD_D)
        for q in range(4): F.box('inn_bal', (0.05, 0.05, 0.85), (gx + 0.4 * q, 4.45, 3.82), WOOD_D)
    for k in range(6):   # upper + lower doorways along the block
        gx = -5 + k * 2
        F.box('inn_d', (0.9, 0.06, 1.9), (gx, 5.97, 1.0), DARK); F.box('inn_d2', (0.8, 0.06, 1.7), (gx, 5.97, 4.35), GLOW if (night and k % 2) else DARK, emit=3.0 if (night and k % 2) else 0)
    # courtyard wall with an open gate (real gap — people walk through it)
    wh = 3.2; gw = 3.2
    F.box('inn_wallL', (7 - gw / 2, 0.5, wh), (-(7 + gw / 2) / 2, 0, wh / 2), col, img='nat_stone.png', tile=2.6)
    F.box('inn_wallR', (7 - gw / 2, 0.5, wh), ((7 + gw / 2) / 2, 0, wh / 2), col, img='nat_stone.png', tile=2.6)
    for sx in (-1, 1): F.box('inn_wallS', (0.5, 6, wh), (sx * 6.75, 3, wh / 2), col, img='nat_stone.png', tile=2.6)
    F.box('inn_arch', (gw + 1.4, 0.7, 0.9), (0, 0, wh + 0.45), _shade(col, 0.1), img='nat_stone.png', tile=1.5)
    for sx in (-1, 1): F.box('inn_pier', (0.7, 0.7, wh + 0.9), (sx * (gw / 2 + 0.35), 0, (wh + 0.9) / 2), _shade(col, 0.1), img='nat_stone.png', tile=1.5)
    F.box('inn_court', (13, 5.5, 0.03), (0, 3, 0.012), '#b89c74', img='nat_cobble.png', tile=1.2)
    # lanterns (emissive + real light at night)
    lights = []
    for sx in (-1, 1):
        lp = F.w(sx * (gw / 2 + 0.75), -0.45, 2.7)
        F.box('inn_lbr', (0.06, 0.4, 0.06), (sx * (gw / 2 + 0.75), -0.25, 2.95), '#2a2018')
        sphere('inn_lamp', (0.13, 0.13, 0.17), lp, GLOW, emit=6.0 if night else 1.4)
        if night: lights.append(point('inn_pl', lp, '#ffb060', 60.0, radius=0.25))
    # hanging sign: board with painted jar + bedroll icon
    sb = F.w(gw / 2 + 1.7, -0.6, 3.35)
    F.box('inn_sbar', (0.06, 0.9, 0.06), (gw / 2 + 1.7, -0.25, 3.75), '#2a2018')
    F.box('inn_sign', (1.0, 0.06, 0.7), (gw / 2 + 1.7, -0.7, 3.3), '#e8d8b0', img='nat_wood.png', tile=0.6)
    F.sph('inn_sjar', (0.13, 0.03, 0.2), (gw / 2 + 1.5, -0.74, 3.3), '#a8352c')
    F.cyl('inn_sbed', 0.08, 0.36, (gw / 2 + 1.92, -0.74, 3.22), '#2f5d8a', rot=(0, math.pi / 2, 0), verts=8)
    # tethering rail + trough + baggage
    F.box('inn_rail2', (3.2, 0.1, 0.1), (-gw / 2 - 2.7, -1.4, 1.0), WOOD_D)
    for sx in (-1, 1): F.cyl('inn_rp', 0.07, 1.05, (-gw / 2 - 2.7 + sx * 1.5, -1.4, 0.52), WOOD_D, verts=6)
    F.box('inn_trough', (1.8, 0.6, 0.5), (-gw / 2 - 2.6, -2.1, 0.25), '#8a8070', img='nat_fieldstone.png', tile=0.8)
    F.box('inn_water', (1.6, 0.45, 0.02), (-gw / 2 - 2.6, -2.1, 0.46), '#4a6a7a', emit=0.6)
    for k in range(5):
        F.box('inn_bag', (r.uniform(0.5, 0.8), 0.45, r.uniform(0.35, 0.55)), (gw / 2 + 1.2 + k * 0.7, -1.3 - 0.2 * (k % 2), 0.25), r.choice(CLOTH + ['#8a7a5a', '#6a5a3a']), img='nat_weave.png', tile=0.4)
    return {'gate': F.w(0, -1.4), 'keeper': (*F.w(0, 0.4)[:2], yaw), 'lights': lights, 'court': F.w(0, 3.0)}

def checkpoint(x, y, yaw=0.0, night=False, seed=21):
    """Roman census checkpoint on the road: barrier pole on trestles across the road (gap to pass on one side),
    two red vexilla banners (flutter), gold eagle standard, leather tent, brazier, scribe's table with scrolls +
    counting tablets, stacked red rectangular shields, rope-and-post queue lane. Returns dict(queue=[pts], table=(x,y),
    barrier_gap=(x,y), flags=[objs], fire=(x,y,z))."""
    F = Frame(x, y, yaw); r = random.Random(seed)
    # barrier across the road (road runs along local y); gap on the +x side for the queue
    for sx in (-2.6, 0.4):
        for k in (-0.35, 0.35): F.box('cp_tres', (0.08, 0.08, 1.2), (sx + k, 0, 0.55), WOOD_D, rot=(0, k * 0.5, 0))
    F.cyl('cp_pole', 0.07, 3.6, (-1.1, 0, 1.0), '#c8b896', rot=(0, math.pi / 2, 0), verts=8)
    for k in range(5): F.cyl('cp_band', 0.075, 0.25, (-2.6 + k * 0.75, 0, 1.0), '#a8221c', rot=(0, math.pi / 2, 0), verts=8)
    # queue lane: posts + rope leading to the table
    q = []
    for k in range(6):
        F.cyl('cp_qpost', 0.05, 1.0, (2.2, -1.5 - k * 1.3, 0.5), WOOD_D, verts=6)
        if k: F.cyl('cp_rope', 0.015, 1.3, (2.2, -1.5 - k * 1.3 + 0.65, 0.92), '#c8b080', rot=(math.pi / 2, 0, 0), verts=5)
        q.append(F.w(1.4, -1.5 - k * 1.3))
    # scribe's table + stool + scrolls + tablets
    F.box('cp_table', (1.8, 0.8, 0.08), (1.6, 0.9, 0.78), WOOD, img='nat_wood.png', tile=0.6)
    for sx in (-1, 1):
        for sy in (-1, 1): F.box('cp_leg', (0.07, 0.07, 0.76), (1.6 + sx * 0.8, 0.9 + sy * 0.32, 0.38), WOOD_D)
    for k in range(3): F.cyl('cp_scroll', 0.05, 0.4, (1.1 + k * 0.25, 0.85, 0.87), '#e8dcc0', rot=(0, math.pi / 2, 0.3 * k), verts=8)
    F.box('cp_tab', (0.35, 0.25, 0.03), (2.1, 0.8, 0.84), '#6a5038'); F.box('cp_ink', (0.08, 0.08, 0.1), (1.9, 1.05, 0.87), '#1a1a1a')
    F.box('cp_stool', (0.4, 0.4, 0.45), (1.6, 1.55, 0.22), WOOD_D)
    # tent (A-frame) behind
    for sx in (-1, 1): F.box('cp_tent', (2.6, 3.0, 0.06), (-3.8 + sx * 0.9, 3.4, 1.15), '#8a7050', img='nat_weave.png', tile=0.7, rot=(0, sx * 0.85, 0))
    F.box('cp_tentdoor', (0.9, 0.05, 1.5), (-3.8, 1.88, 0.75), DARK)
    # vexilla + eagle
    flags = []
    for k, fx in enumerate((-3.2, 3.4)):
        F.cyl('cp_fpole', 0.045, 4.2, (fx, 1.2, 2.1), WOOD_D, verts=6)
        F.box('cp_fbar', (1.1, 0.05, 0.05), (fx, 1.2, 4.0), '#c8a040')
        fp = F.w(fx, 1.17, 3.35)
        fo = box('cp_flag', (1.0, 0.04, 1.2), fp, '#a8221c', rot=(0, 0, yaw), dyn=True, static=False)
        flags.append(fo)
        F.box('cp_fgold', (0.7, 0.05, 0.12), (fx, 1.14, 3.6), '#d8b040', emit=1.2)
    F.cyl('cp_aquila', 0.05, 3.6, (-1.9, 1.6, 1.8), WOOD_D, verts=6)
    F.sph('cp_eagle', (0.22, 0.12, 0.2), (-1.9, 1.6, 3.75), '#d8b040', emit=1.5)
    for sx in (-1, 1): F.box('cp_wing', (0.35, 0.05, 0.14), (-1.9 + sx * 0.28, 1.6, 3.85), '#d8b040', emit=1.5, rot=(0, -sx * 0.5, 0))
    F.box('cp_wreath', (0.5, 0.05, 0.5), (-1.9, 1.58, 3.3), '#d8b040', emit=1.2)
    # shields leaning on a rack
    for k in range(4):
        F.box('cp_shield', (0.65, 0.12, 1.05), (-4.8 + k * 0.55, -0.4, 0.55), '#a8221c', rot=(0.25, 0, 0))
        F.box('cp_boss', (0.18, 0.06, 0.18), (-4.8 + k * 0.55, -0.48, 0.58), '#d8b040', rot=(0.25, 0, 0))
    # brazier
    fz = F.w(3.6, -0.6, 1.05)
    F.cyl('cp_braz', 0.32, 0.25, (3.6, -0.6, 0.9), '#3a3028', verts=10)
    for k in range(3): F.box('cp_brleg', (0.05, 0.05, 0.8), (3.6 + 0.25 * math.cos(k * 2.1), -0.6 + 0.25 * math.sin(k * 2.1), 0.4), '#2a2018')
    sphere('cp_coal', (0.26, 0.26, 0.08), fz, '#ff7a2a', emit=8.0)
    return {'queue': q, 'table': F.w(1.6, 1.55), 'barrier_gap': F.w(1.4, 0), 'flags': flags, 'fire': fz}

def legionary(name, seed=0):
    """Roman soldier on the Person rig: red tunic, bronze helmet + crest, armour band, sword."""
    r = random.Random(seed)
    P = Person(name, skin=r.choice(SKINS[:5]), top='#a8221c', legs='#6a4a32', shoes='#3a2a1a', hair='#2a1b12',
               hairstyle='short', tunic=True, belt='#3a2a1a', beard=None if r.random() < 0.6 else '#2a1b12')
    sphere(name + 'helm', (0.2, 0.22, 0.17), (0, 0.0, 0.1), '#b08a3a', P.head, metal=0.5, rough=0.4)
    box(name + 'crest', (0.05, 0.3, 0.12), (0, 0.0, 0.3), '#c82a22', P.head)
    box(name + 'armour', (0.44, 0.27, 0.22), (0, 0, 0.45), '#8a8a90', P.torso, metal=0.5, rough=0.4)
    box(name + 'sword', (0.05, 0.05, 0.5), (0.25, 0.02, -0.05), '#5a4a3a', P.torso)
    return P

def market(x, y, yaw=0.0, n=3, seed=31, night=False):
    """row of market stalls (striped canopies, produce baskets, pottery stacks). Customers stand on the local +y side;
    returns vendor spots [(x,y,face)] behind each counter (local -y), facing the customers."""
    F = Frame(x, y, yaw); r = random.Random(seed); spots = []
    for k in range(n):
        sx = (k - (n - 1) / 2) * 3.2; c = r.choice(CLOTH)
        F.box('mk_counter', (2.4, 0.8, 0.85), (sx, 0, 0.42), WOOD, img='nat_wood.png', tile=0.6)
        for px in (-1.15, 1.15):
            for py in (-0.45, 0.6): F.cyl('mk_pole', 0.04, 2.3, (sx + px, py, 1.15), WOOD_D, verts=6)
        F.box('mk_canopy', (2.7, 1.5, 0.05), (sx, 0.05, 2.35), c, img='nat_stripe.png', tile=0.6, rot=(-0.12, 0, 0))
        for b in range(3):
            F.cyl('mk_basket', 0.24, 0.22, (sx - 0.75 + b * 0.75, -0.05, 0.96), '#b08a52', verts=10, img='nat_reed.png', tile=0.3)
            fc = r.choice(['#d8a030', '#7a9a3a', '#a8352c', '#6a3a5a', '#e0c070'])
            for q in range(4): F.sph('mk_fruit', (0.07, 0.07, 0.07), (sx - 0.75 + b * 0.75 + 0.08 * math.cos(q * 1.6), -0.05 + 0.08 * math.sin(q * 1.6), 1.1), fc, seg=8, ring=5)
        for q in range(r.randint(2, 4)): F.sph('mk_pot', (0.18, 0.18, 0.22), (sx + r.choice([-1, 1]) * (1.45 + 0.1 * q), 0.1 * q, 0.22), r.choice(['#b06a3e', '#9a5a34', '#c8885a']))
        spots.append((*F.w(sx, -0.9)[:2], yaw + math.pi))   # vendor behind the counter, facing the customers (+local y)
    return spots

def well(x, y, night=False):
    cyl('well_ring', 0.9, 0.8, (x, y, 0.4), '#a89676', img='nat_fieldstone.png', tile=0.8, verts=18)
    cyl('well_water', 0.7, 0.02, (x, y, 0.75), '#1a2a34', verts=18)
    for sx in (-1, 1): box('well_post', (0.12, 0.12, 2.0), (x + sx * 0.8, y, 1.0), WOOD_D)
    box('well_beam', (1.8, 0.12, 0.12), (x, y, 2.0), WOOD_D)
    cyl('well_rope', 0.012, 1.1, (x, y, 1.45), '#c8b080', verts=5)
    cyl('well_bucket', 0.14, 0.2, (x, y, 0.95), WOOD, verts=10)
    return (x, y - 1.4)

def olive(x, y, s=1.0, night=False):
    c = '#3a4a2e' if night else '#6f8a52'
    cyl('ol_trunk', 0.16 * s, 1.6 * s, (x, y, 0.8 * s), '#5a4a3a', rot=(0.15, 0.1, 0), verts=7)
    for k in range(3): sphere('ol_crown', (1.1 * s, 1.1 * s, 0.75 * s), (x + 0.5 * s * math.cos(k * 2.1), y + 0.5 * s * math.sin(k * 2.1), 2.0 * s + 0.2 * k), c, seg=9, ring=6)
def palm(x, y, s=1.0, night=False):
    c = '#2e4030' if night else '#5f8a48'
    for k in range(6): cyl('pa_trunk', 0.16 * s, 0.9 * s, (x + 0.04 * k * s, y, 0.45 * s + 0.88 * k * s), '#7a6248', verts=7)
    top = (x + 0.24 * s, y, 5.4 * s)
    for k in range(7):
        a = k * 0.9
        box('pa_frond', (2.2 * s, 0.35 * s, 0.04), (top[0] + 0.9 * s * math.cos(a), top[1] + 0.9 * s * math.sin(a), top[2] - 0.25 * s), c, rot=(0, 0.45, a))
def cypress(x, y, s=1.0, night=False):
    sphere('cy', (0.55 * s, 0.55 * s, 2.6 * s), (x, y, 2.5 * s), '#22382a' if night else '#3e5a3a', seg=9, ring=7)

def field_wall(pts, h=0.9, night=False):
    """dry-stone wall along a polyline (fields, terraces, the sheepfold)"""
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        Ln = math.hypot(bx - ax, by - ay)
        box('fwall', (Ln, 0.55, h), ((ax + bx) / 2, (ay + by) / 2, h / 2), '#8a7a62' if not night else '#4a4a52', img='nat_fieldstone.png', tile=0.9, rot=(0, 0, math.atan2(by - ay, bx - ax)))
def sheepfold(x, y, r_=5.0, gap=0.6, night=False):
    n = 18; pts = []
    for k in range(n + 1):
        a = gap / 2 + (2 * math.pi - gap) * k / n
        pts.append((x + r_ * math.cos(a - math.pi / 2), y + r_ * math.sin(a - math.pi / 2)))
    field_wall(pts, 1.0, night)
    return (x, y - r_ - 0.8)   # gate point

def milestone(x, y, night=False):
    cyl('mile', 0.28, 1.4, (x, y, 0.7), '#c8bca0', img='nat_stone.png', tile=0.6, verts=12)
    box('mile_cap', (0.65, 0.65, 0.12), (x, y, 1.44), '#b8ac90')

def cave_stable(x, y, yaw=0.0, night=True, seed=41):
    """the stable: a cave cut into a rock hill (not a barn) — rock mound with a dark mouth, timber lintel, stone
    manger with straw, lamp niche, feed jars, a low wall pen. Interior is the cave mouth zone (local y 0..5).
    Returns dict(manger=(x,y,z) world, mouth=(x,y), lamp=light)."""
    F = Frame(x, y, yaw); r = random.Random(seed); rc = '#8a7a66' if not night else '#4a443e'
    for k in range(9):   # lumpy rock mass around/above the mouth
        a = k / 8 * math.pi
        F.sph('cv_rock', (r.uniform(2.6, 3.8), r.uniform(2.6, 3.5), r.uniform(2.2, 3.4)), (-6 * math.cos(a), 3.2 + 1.5 * math.sin(a), 1.6 + 2.2 * math.sin(a)), rc, seg=10, ring=7, img='nat_rock.png', tile=2.0)
    F.box('cv_back', (8, 1.0, 4.5), (0, 6.0, 2.25), rc, img='nat_rock.png', tile=2.0)
    for sx in (-1, 1): F.box('cv_side', (1.0, 6.0, 3.2), (sx * 3.6, 3.0, 1.6), rc, img='nat_rock.png', tile=2.0)
    F.box('cv_ceil', (8, 6.5, 1.0), (0, 3.0, 3.4), rc, img='nat_rock.png', tile=2.0)
    F.box('cv_lintel', (5.2, 0.4, 0.35), (0, 0.0, 2.9), WOOD_D, img='nat_wood.png', tile=0.8)
    F.box('cv_floor', (6.8, 6.0, 0.04), (0, 3.0, 0.015), '#8a7450', img='nat_road.png', tile=1.5)
    for k in range(12): F.box('cv_straw', (r.uniform(0.6, 1.4), r.uniform(0.4, 0.9), 0.08), (r.uniform(-2.6, 2.6), r.uniform(1.0, 5.2), 0.05), '#d8b860', rot=(0, 0, r.uniform(0, 3)))
    F.box('cv_manger', (1.5, 0.7, 0.55), (0.6, 4.6, 0.38), '#9a8a70', img='nat_fieldstone.png', tile=0.6)
    F.box('cv_hay', (1.3, 0.55, 0.12), (0.6, 4.6, 0.68), '#e0c068')
    F.box('cv_pen', (2.6, 0.4, 0.8), (-1.9, 2.4, 0.4), '#8a7a62', img='nat_fieldstone.png', tile=0.8)
    for k in range(3): F.sph('cv_jar', (0.18, 0.18, 0.25), (2.6, 5.0 - k * 0.5, 0.25), '#9a5a34')
    lp = F.w(-2.8, 5.0, 1.8)
    F.box('cv_niche', (0.3, 0.2, 0.3), (-2.95, 5.0, 1.8), DARK)
    sphere('cv_lampf', (0.05, 0.05, 0.08), lp, GLOW, emit=8.0)
    lamp = point('cv_lamp', lp, '#ffa850', 150.0, radius=0.2)
    area('cv_fill', F.w(0, 2.0, 2.6), '#ffb070', 260.0 if night else 60.0, size=3.0)   # warm bounce so the interior reads
    return {'manger': F.w(0.6, 4.6, 0.75), 'mouth': F.w(0, -0.8), 'lamp': lamp}

def far_town(cx, cy, r_=40.0, hill_h=18.0, n=60, night=True, seed=51, col=None):
    """distant hill-top town silhouette (Bethlehem seen from the fields): hill mound + packed box houses,
    lit windows at night. Put it 150-500 m from camera."""
    rr = random.Random(seed); col = col or ('#3a3a48' if night else '#c8b08a')
    sphere('ft_hill', (r_ * 1.6, r_ * 1.2, hill_h), (cx, cy, -hill_h * 0.15), '#1e2230' if night else '#9a8a5e', seg=16, ring=8)
    for k in range(n):
        a = rr.uniform(0, 2 * math.pi); d = rr.uniform(0, r_) ** 0.9
        hx = cx + d * math.cos(a) * 1.4; hy = cy + d * math.sin(a)
        z = hill_h * 0.85 * (1 - (d / r_) ** 2)
        w = rr.uniform(3, 7); h = rr.uniform(3, 7)
        box('ft_h', (w, w * rr.uniform(0.7, 1.3), h), (hx, hy, z + h / 2), _shade(col, rr.uniform(-0.1, 0.15)))
        if night and rr.random() < 0.5:
            box('ft_w', (0.9, 0.3, 0.9), (hx, hy - w * 0.5, z + h * 0.6), GLOW, emit=10.0)

# ================================================================== 4. HORIZON
def _ring_mesh(name, cx, cy, r0, r1, nr, na, hfun, col, img=None, tile=4.0, z0=0.0):
    bm = bmesh.new(); rows = []
    for i in range(nr + 1):
        rr = L(r0, r1, (i / nr) ** 1.3); row = []
        for j in range(na):
            a = 2 * math.pi * j / na; x = rr * math.cos(a); y = rr * math.sin(a)
            row.append(bm.verts.new((cx + x, cy + y, z0 + hfun(rr, a))))
        rows.append(row)
    for i in range(nr):
        for j in range(na):
            bm.faces.new((rows[i][j], rows[i][(j + 1) % na], rows[i + 1][(j + 1) % na], rows[i + 1][j]))
    bm.normal_update()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat(col, img=img, tile=tile) if img else mat(col))
    o = bpy.data.objects.new(name, me); link(o, None, False); NOLINE.add(o.name)
    o.visible_shadow = False   # far land never shadows the set
    return o

def _haze_mat(col, alpha):
    m = bpy.data.materials.new('haze'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]
    tex = N.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(os.path.join(HERE, 'tex', 'nat_hazeband.png'), check_existing=True)
    uv = N.new('ShaderNodeTexCoord'); Lk.new(uv.outputs['UV'], tex.inputs['Vector'])
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*lin(col), 1); em.inputs['Strength'].default_value = 1.0
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = alpha
    Lk.new(tex.outputs['Alpha'], mul.inputs[0]); Lk.new(mul.outputs[0], mx.inputs[0])
    Lk.new(tr.outputs[0], mx.inputs[1]); Lk.new(em.outputs[0], mx.inputs[2]); Lk.new(mx.outputs[0], out.inputs['Surface'])
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    try: m.blend_method = 'BLEND'
    except Exception: pass
    m.use_backface_culling = False
    return m

def _haze_band(name, cx, cy, r_, h, col, alpha, z0=-5.0):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); na = 72; bot = []; top = []
    for j in range(na + 1):
        a = 2 * math.pi * j / na
        bot.append(bm.verts.new((cx + r_ * math.cos(a), cy + r_ * math.sin(a), z0)))
        top.append(bm.verts.new((cx + r_ * math.cos(a), cy + r_ * math.sin(a), z0 + h)))
    for j in range(na):
        f = bm.faces.new((bot[j], bot[j + 1], top[j + 1], top[j]))
        for lp in f.loops:
            k = (bot + top).index(lp.vert); jj = k % (na + 1); v = 0.0 if k <= na else 1.0
            lp[uvl].uv = (jj / na, 1.0 - v)   # texture alpha: 1 at the bottom (uv.y=1 -> image top row?) handled below
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    # hazeband.png alpha rises toward the image's bottom row; Blender's v=0 is the image bottom -> bottom of band = opaque
    for lp in me.uv_layers[0].data: lp.uv = (lp.uv[0], 1.0 - lp.uv[1])
    me.materials.append(_haze_mat(col, alpha))
    o = bpy.data.objects.new(name, me); link(o, None, False); NOLINE.add(o.name)
    o.visible_shadow = False
    return o

def _noise2(x, y, seed):
    return (math.sin(x * 0.013 + seed) * math.cos(y * 0.011 + seed * 1.7) + 0.5 * math.sin(x * 0.031 - y * 0.027 + seed * 2.3)
            + 0.25 * math.sin(x * 0.071 + y * 0.059 + seed * 0.7)) / 1.75

def horizon(cx, cy, mood='day', flat_r=70.0, seed=1, ground=True, haze=True, towns=(), ridges=True, trees=True, night=None, colors=None):
    """Make the land go on forever and meet the sky believably.
    flat_r: radius around (cx,cy) kept perfectly flat at z=0 (the playable set — your own set ground/roads sit here).
    mood: 'day' | 'dusk' | 'night' | 'dawn' (picks ground/hill/haze colours; match it to the dome sky texture).
    towns: [(dx,dy)] offsets for far_town() silhouettes. colors: optional (ground, hill, haze, ridge) hex override —
    set haze to the colour at the BOTTOM of the sky texture you pass to dome() so the seam disappears.
    Keep flat_r <= (your set ground half-size - 2) so the near ring tucks under the set ground edge. Returns dict."""
    g, hcol, hz, rid = colors or MOODS[mood]; night = (mood == 'night') if night is None else night
    out = {}
    def hnear(rr, a):
        k = ss(flat_r, flat_r + 60, rr); x = rr * math.cos(a); y = rr * math.sin(a)
        return k * (2.5 + 6.0 * (_noise2(x, y, seed) + 1)) * ss(flat_r, 400, rr) - 0.02
    if ground:
        out['near'] = _ring_mesh('hz_near', cx, cy, flat_r - 2.0, 420, 26, 96, hnear, g, img='nat_grass.png', tile=6.0)
    def hmid(rr, a):
        x = rr * math.cos(a); y = rr * math.sin(a)
        return hnear(420, a) * (1 - ss(420, 470, rr)) + ss(420, 520, rr) * (14 + 26 * (_noise2(x, y, seed + 3) + 1)) * (1 - 0.4 * ss(900, 1400, rr))
    out['mid'] = _ring_mesh('hz_mid', cx, cy, 418, 1400, 18, 120, hmid, _lerpc(hcol, hz, 0.25), img='nat_grass.png', tile=14.0)
    def hfar(rr, a):
        x = rr * math.cos(a); y = rr * math.sin(a); u = ss(1400, 1700, rr)
        return hmid(1400, a) * (1 - u) + u * (40 + 70 * (_noise2(x, y, seed + 7) + 1))
    out['far'] = _ring_mesh('hz_far', cx, cy, 1398, 2600, 10, 140, hfar, _lerpc(hcol, hz, 0.55))
    if ridges:   # jagged far ridge line — gives the sky a believable edge
        def hridge(rr, a):
            return (90 + 120 * (0.5 + 0.5 * math.sin(a * 7 + seed)) * (0.6 + 0.4 * math.sin(a * 17 + seed * 2))) * ss(2600, 2900, rr) + hfar(2600, a) * (1 - ss(2600, 2900, rr))
        out['ridge'] = _ring_mesh('hz_ridge', cx, cy, 2598, 3300, 6, 160, hridge, _lerpc(rid, hz, 0.45))
    if haze:   # three transparent bands: separate the layers and melt the ridge into the dome
        out['haze'] = [_haze_band('hz_band1', cx, cy, 700, 60, hz, 0.35), _haze_band('hz_band2', cx, cy, 1800, 160, hz, 0.55),
                       _haze_band('hz_band3', cx, cy, 3450, 420, hz, 0.92, z0=-20)]
    if trees:   # scattered olives/cypress on the near ring so the middle distance isn't empty
        rr = random.Random(seed + 99)
        for k in range(70):
            a = rr.uniform(0, 2 * math.pi); d = rr.uniform(flat_r + 15, 380)
            x = cx + d * math.cos(a); y = cy + d * math.sin(a); z = hnear(d, a)
            s = rr.uniform(0.9, 1.6)
            c = _lerpc('#3a4a2e' if night else '#6f8a52', hz, min(0.6, d / 600))
            sphere('hz_tree', (1.2 * s, 1.2 * s, 1.0 * s), (x, y, z + 1.6 * s), c, seg=8, ring=5)
            cyl('hz_trunk', 0.14 * s, 1.4 * s, (x, y, z + 0.6 * s), '#4a3a2e', verts=6)
    for k, (dx, dy) in enumerate(towns):
        far_town(cx + dx, cy + dy, night=night, seed=seed + 50 + k)
    return out

# ================================================================== 1. LIFE (background motion)
class _Route:
    def __init__(s, pts, closed=False):
        s.pts = [Vector((p[0], p[1], 0)) for p in pts]; s.closed = closed
        segs = list(zip(s.pts, s.pts[1:] + ([s.pts[0]] if closed else [])))
        s.segs = segs; s.cum = [0.0]
        for a, b in segs: s.cum.append(s.cum[-1] + (b - a).length)
        s.length = s.cum[-1]
    def at(s, d, lateral=0.0):
        d = max(0.0, min(s.length, d))
        for i, (a, b) in enumerate(s.segs):
            if d <= s.cum[i + 1] or i == len(s.segs) - 1:
                u = (d - s.cum[i]) / max(1e-6, s.cum[i + 1] - s.cum[i]); p = a.lerp(b, u)
                t = (b - a).normalized(); n = Vector((-t.y, t.x, 0))
                return p + n * lateral, t
        return s.pts[-1], Vector((1, 0, 0))

class Walker:
    """a Person on a route. mode 'loop' (closed route, or open route that wraps — walker hidden while wrapping
    happens off-screen: put the ends behind buildings/out of frame), 'pingpong' (walks back and forth, turns at
    ends with a dwell), dwell=[(distance_along, seconds, action)] stops along the way (action: 'idle','talk',
    'reach','look'). speed in m/s (1.0-1.3 normal walk). phase in seconds. Deterministic: pose = f(t)."""
    def __init__(s, P, route, speed=1.1, phase=0.0, lateral=0.0, mode='pingpong', dwell=(), end_dwell=1.5, carry=None, z=0.0):
        s.P = P; s.r = route; s.v = speed; s.ph = phase; s.lat = lateral; s.mode = mode; s.z = z
        s.dw = sorted(dwell); s.end = end_dwell; s.carry = carry
        # build one-way timeline: list of (t0, t1, d0, d1, action)
        tl = []; t = 0.0; d = 0.0
        for (dd, sec, act) in s.dw:
            if dd <= d or dd >= route.length: continue
            tl.append((t, t + (dd - d) / speed, d, dd, None)); t += (dd - d) / speed
            tl.append((t, t + sec, dd, dd, act)); t += sec; d = dd
        tl.append((t, t + (route.length - d) / speed, d, route.length, None)); t += (route.length - d) / speed
        s.tl = tl; s.T1 = t
        s.gap = 0.0 if route.closed else 0.6
        s.cycle = (2 * (t + end_dwell)) if mode == 'pingpong' else t + s.gap
    def state(s, t):
        tt = (t + s.ph) % s.cycle; rev = False; act = None
        if s.mode == 'pingpong':
            half = s.T1 + s.end
            if tt >= half: tt -= half; rev = True
            if tt >= s.T1: return (s.r.length if not rev else 0.0), rev, 'idle_end'
        elif s.mode == 'loop' and not s.r.closed and tt >= s.T1:
            return s.r.length, False, 'gone'          # off-screen wrap: hidden for s.gap seconds, then re-enters at the start
        for (a, b, d0, d1, ac) in s.tl:
            if tt <= b:
                u = 0.0 if b - a < 1e-6 else (tt - a) / (b - a); d = L(d0, d1, u); act = ac; break
        else: d = s.r.length
        return (d if not rev else s.r.length - d), rev, act
    def visible(s, t): return s.state(t)[2] != 'gone'
    def pose(s, t):
        d, rev, act = s.state(t)
        if act == 'gone': return
        lat = -s.lat if rev else s.lat
        p, tan = s.r.at(d, lat)
        # face from a smoothed sample of motion (no snap at corners/turnarounds)
        d2, rev2, _ = s.state(t + 0.25); d0, rev0, _ = s.state(t - 0.25)
        p2, _ = s.r.at(d2, -s.lat if rev2 else s.lat); p0, _ = s.r.at(d0, -s.lat if rev0 else s.lat)
        mv = p2 - p0; spd = mv.length / 0.5
        if spd > 0.05: face = yaw_to(mv.x, mv.y); s._face = face
        else: face = getattr(s, '_face', yaw_to(tan.x, tan.y))
        moving = act is None and spd > 0.3
        kw = {}
        if s.carry == 'jar': kw['reach'] = 0.0
        if act == 'talk': kw['talkv'] = 0.5 + 0.5 * math.sin(t * 7.0 + s.ph)
        if act == 'reach': kw['reach'] = 0.6 + 0.3 * math.sin(t * 2 + s.ph)
        if act == 'look': kw['look'] = 0.6 * math.sin(t * 0.9 + s.ph)
        if s.carry == 'basket': kw['carry'] = 1.0
        s.P.pose(t, p.x, p.y, face, mode=('run' if s.v > 2.2 else 'walk') if moving else 'idle', speed=(s.v / 3.2 if s.v > 2.2 else s.v / 1.1), z=s.z, **kw)

class Idler:
    """a Person that stays put but is never frozen. beh: 'chat' (pair with partner: alternating talk turns,
    gestures, head turns), 'vendor' (calls out, reaches to goods, waves at passers), 'work' (bends/crouches
    on a cycle — tending fire, sorting, mending), 'lookout' (scans the horizon, shifts weight), 'sit'."""
    def __init__(s, P, x, y, face, beh='chat', partner=None, period=None, z=0.0, sit=False, seat=True):
        s.P = P; s.x, s.y, s.f = x, y, face; s.b = beh; s.partner = partner; s.z = z; s.sit = sit or beh == 'sit'
        if s.sit and seat:   # never sit on air: a flat field stone under the hips (pass seat=False if the set has a stool/bench)
            bx, by = x + 0.08 * math.sin(face), y - 0.08 * math.cos(face)
            box('seatstone', (0.5, 0.42, 0.42 * P.h + z), (bx, by, (0.42 * P.h + z) / 2), '#8a7a66', img='nat_fieldstone.png', tile=0.5, rot=(0, 0, face))
        P.sitting = s.sit   # chcore NPCCHECK (patched) probes a seated person's chest instead of the seat
        s.T = period or random.Random(hash(P.name) & 0xffff).uniform(3.0, 5.5); s.ph = random.Random(hash(P.name) % 997).uniform(0, 10)
    def pose(s, t):
        tt = t + s.ph; kw = {}; look = 0.0
        if s.b == 'chat':
            turn = (int(tt / s.T) % 2 == 0) if s.partner is None or s.partner.P.name > s.P.name else (int(tt / s.T) % 2 == 1)
            kw['talkv'] = (0.55 + 0.45 * math.sin(tt * 8.3)) if turn else 0.0
            kw['shrug'] = 0.35 * max(0, math.sin(tt * 0.9)) if turn else 0.0
            kw['point'] = 0.4 * max(0, math.sin(tt * 0.37) - 0.6) * 2.5 if turn else 0.0
            look = 0.25 * math.sin(tt * 0.6)
        elif s.b == 'vendor':
            kw['wave'] = max(0, math.sin(tt * 0.5) - 0.75) * 4.0
            kw['reach'] = max(0, math.sin(tt * 0.8 + 1.0)) * 0.7
            kw['talkv'] = max(0, math.sin(tt * 0.5) - 0.6) * 2.0
            look = 0.6 * math.sin(tt * 0.35)
        elif s.b == 'work':
            kw['bend'] = 0.45 + 0.35 * math.sin(tt * 0.9); kw['reach'] = 0.5 + 0.4 * math.sin(tt * 1.8)
            kw['crouch'] = 0.25 * max(0, math.sin(tt * 0.3))
        elif s.b == 'lookout':
            look = 0.9 * math.sin(tt * 0.25); kw['tilt'] = -0.1
        elif s.b == 'cheer':   # rally crowd: arm pumps / waves + shouting, energy from the scene's CROWD_E(t) if defined
            e = globals().get('CROWD_E', lambda _t: 0.6)(t)
            kw['wave'] = min(1.0, e * 1.3) * (0.55 + 0.45 * math.sin(tt * (5.0 + 3 * e)))
            kw['talkv'] = e * max(0, math.sin(tt * 3.1)) ; kw['reachL'] = 0.6 * e * max(0, math.sin(tt * 4.2 + 1))
            look = 0.3 * math.sin(tt * 0.5)
            s.z_b = 0.05 * e * max(0, math.sin(tt * 6.5))
        elif s.b == 'film':    # holding the phone up, filming, panning slowly
            kw['phone'] = 1.0; kw['reach'] = 0.35; look = 0.35 * math.sin(tt * 0.3)
        elif s.b == 'sit':
            look = 0.5 * math.sin(tt * 0.3); kw['talkv'] = max(0, math.sin(tt * 0.45) - 0.5) * 1.6
        sway = 0.04 * math.sin(tt * 0.4)   # weight shift
        zb = getattr(s, 'z_b', 0.0); s.z_b = 0.0
        s.P.pose(t, s.x + sway * math.cos(s.f), s.y + sway * math.sin(s.f), s.f + 0.08 * math.sin(tt * 0.3), mode='idle', look=look, z=s.z + zb, sit=s.sit, **kw)

def sheep(name, col='#e8e2d4', s_=1.0):
    root = empty(name)
    sphere(name + 'body', (0.42 * s_, 0.62 * s_, 0.36 * s_), (0, 0, 0.62 * s_), col, root, seg=12, ring=8, rough=0.95)
    head = empty(name + 'head', (0, -0.62 * s_, 0.78 * s_), root)
    sphere(name + 'face', (0.14 * s_, 0.22 * s_, 0.15 * s_), (0, -0.08 * s_, -0.04 * s_), '#2a2420', head, seg=10, ring=6)
    for sx in (-1, 1): box(name + 'ear', (0.14 * s_, 0.05, 0.05), (sx * 0.14 * s_, 0.02, 0.04), '#2a2420', head)
    legs = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            hp = empty(name + 'hp', (sx * 0.2 * s_, sy * 0.38 * s_, 0.45 * s_), root)
            cyl(name + 'leg', 0.045 * s_, 0.45 * s_, (0, 0, -0.22 * s_), '#2a2420', hp, verts=6); legs.append(hp)
    return {'root': root, 'head': head, 'legs': legs, 'name': name}

class Beast:
    """lets an animal built by sheep()/your Animal builder walk a route with Walker (donkey on the census road, a dog
    trotting through the street). Same pose() signature as Person, so LIFE.walker(Beast(sheep('dk', '#8a8078', 1.3)), pts)."""
    def __init__(s, A): s.A = A; s.root = A['root']; s.name = A['name']; s.ph = random.random() * 6
    def pose(s, t, x, y, face, mode='idle', speed=1.0, z=0.0, **kw):
        s.root.location = (x, y, z); s.root.rotation_euler = (0, 0, face)
        mv = 1.0 if mode == 'walk' else 0.0
        for i, lg in enumerate(s.A['legs']): lg.rotation_euler = (0.45 * mv * math.sin(t * 7 * speed + i * math.pi / 2 + s.ph), 0, 0)
        s.A['head'].rotation_euler = (0.08 * math.sin(t * 3.5 * speed + s.ph) * mv + (0.6 * max(0, math.sin(t * 0.4 + s.ph)) if not mv else 0), 0, 0.15 * math.sin(t * 0.5 + s.ph))

class Herd:
    """grazing animals that drift around fixed anchors (spacing > 2*wander -> never overlap): heads dip to graze,
    legs step while drifting, the occasional look-up. make(name)->dict(root, head, legs) builder (default sheep)."""
    def __init__(s, name, cx, cy, n=12, radius=7.0, wander=0.5, seed=5, make=None, face_bias=None):
        r = random.Random(seed); s.items = []; anchors = []
        while len(anchors) < n:
            a = (cx + r.uniform(-radius, radius), cy + r.uniform(-radius, radius))
            if all(math.hypot(a[0] - b[0], a[1] - b[1]) > 2 * wander + 1.35 for b in anchors): anchors.append(a)
        for k, (ax, ay) in enumerate(anchors):
            A = (make or sheep)('%s%d' % (name, k))
            s.items.append((A, ax, ay, r.uniform(0, 50), r.uniform(0.06, 0.14), wander))
    def pose(s, t):
        for A, ax, ay, ph, fr, wd in s.items:
            x = ax + wd * math.sin(t * fr + ph); y = ay + wd * math.sin(t * fr * 1.3 + ph * 2)
            vx = wd * fr * math.cos(t * fr + ph); vy = wd * fr * 1.3 * math.cos(t * fr * 1.3 + ph * 2)
            A['root'].location = (x, y, 0); A['root'].rotation_euler = (0, 0, yaw_to(vx, vy))
            graze = max(0.0, math.sin(t * 0.35 + ph))
            A['head'].rotation_euler = (0.9 * graze, 0, 0.3 * math.sin(t * 0.5 + ph))
            spd = math.hypot(vx, vy)
            for i, lg in enumerate(A['legs']): lg.rotation_euler = (0.35 * math.sin(t * 6 + i * math.pi / 2) * min(1, spd * 8), 0, 0)

class Life:
    """registry + single update() for all background systems, gated per shot so off-screen sets cost nothing."""
    def __init__(s): s.walkers = {}; s.idlers = {}; s.herds = {}; s.flags = []; s.smokes = []; s._birds = []; s.flick = []
    def _add(s, D, shot, x): D.setdefault(shot, []).append(x); return x
    # ---- people
    def npc(s, name, seed, kind='villager', **kw):
        r = random.Random(seed)
        if kind == 'legionary': return legionary(name, seed)
        fem = r.random() < 0.45; kid = r.random() < 0.12 and kind != 'elder'
        P = Person(name, skin=r.choice(SKINS[1:6]), top=r.choice(TUNICS), legs=r.choice(TUNICS), shoes='#3a2a1a',
                   hair=r.choice(HAIRS[:5]), hairstyle='bun' if fem else 'short', female=fem, kid=kid, h=0.62 if kid else r.uniform(0.94, 1.04),
                   tunic=not fem, stola=fem, belt=r.choice(['#3a2a1a', '#5a3a24', None]), beard=None if (fem or kid or r.random() < 0.35) else r.choice(HAIRS[:4]),
                   palla=r.choice(HEADW) if fem else None, **kw)
        if not fem and not kid and r.random() < 0.6:   # head cloth
            sphere(name + 'hwrap', (0.19, 0.21, 0.13), (0, 0.02, 0.1), r.choice(HEADW), P.head, seg=14, ring=8, rough=0.9)
        return P
    def lane(s, name, pts, n=6, two_way=True, speed=1.1, seed=1, shot=None, lateral=0.55, dwell=(), kinds=('villager',), carry_p=0.3, closed=False, mode=None):
        """n walkers spread evenly along a route. mode 'pingpong' (default): walk to the end, turn, walk back on the
        mirrored side of the lane (lateral -> -lateral), so opposite directions never share a line. two_way=True also
        starts half the walkers on the return leg (traffic both ways at once). mode 'loop': one-way traffic; on an
        open route each walker vanishes for 0.6 s at the end and re-enters at the start — put BOTH ends out of frame
        (behind the camera, behind a building, past a corner). Equal speed + even phase spacing => no bumping.
        Keep dwell stops sparse: walkers keep moving while the one ahead dwells, so spacing must exceed speed*dwell."""
        mode = mode or 'pingpong'
        rt = _Route(pts, closed); r = random.Random(seed); out = []
        for k in range(n):
            back = two_way and k % 2 == 1
            P = s.npc('%s%d' % (name, k), r.randint(0, 10 ** 6), kind=r.choice(kinds))
            W_ = Walker(P, rt, speed=speed, lateral=lateral if mode == 'pingpong' else 0.0, mode=mode,
                        dwell=dwell, carry='basket' if r.random() < carry_p else None)
            two = two_way and mode == 'pingpong'
            nper = (n + 1) // 2 if two else n; idx = k // 2 if two else k
            W_.ph = (W_.cycle / (2 if two else 1)) * idx / nper + (W_.cycle / 2 if back and two else 0.0)
            out.append(s._add(s.walkers, shot, W_))
        return out
    def walker(s, P, pts, shot=None, **kw): return s._add(s.walkers, shot, Walker(P, _Route(pts, kw.pop('closed', False)), **kw))
    def idler(s, P, x, y, face, shot=None, **kw): return s._add(s.idlers, shot, Idler(P, x, y, face, **kw))
    def pair(s, name, x, y, face, seed=1, shot=None, gap=1.0):
        """two people chatting face to face"""
        a = s.npc(name + 'a', seed); b = s.npc(name + 'b', seed + 1)
        dx, dy = math.sin(face) * gap / 2, -math.cos(face) * gap / 2
        ia = s.idler(a, x - dx, y - dy, face, shot=shot, beh='chat'); ib = s.idler(b, x + dx, y + dy, face + math.pi, shot=shot, beh='chat', partner=ia)
        ia.partner = ib; return ia, ib
    def herd(s, name, cx, cy, shot=None, **kw): return s._add(s.herds, shot, Herd(name, cx, cy, **kw))
    # ---- ambient
    def flag(s, o, amp=0.18, freq=1.6, axis=2):
        s.flags.append((o, Euler(o.rotation_euler), amp, freq, axis, random.random() * 6))
    def smoke(s, x, y, z, n=7, col='#8a8278', rise=4.0, period=6.0, spread=0.6, size=0.6):
        objs = [sphere('smk', (0.3 * size / 0.6, 0.3 * size / 0.6, 0.3 * size / 0.6), (x, y, z), col, dyn=True, emit=0.6) for _ in range(n)]
        for o in objs: NOLINE.add(o.name)
        s.smokes.append((objs, x, y, z, rise, period, spread))
    def birds(s, cx, cy, z=40.0, n=7, r_=30.0, col='#1a1a1e'):
        objs = []
        for k in range(n):
            o = empty('bird%d' % k); objs.append(o)
            for sx in (-1, 1): box('bw', (0.45, 0.12, 0.03), (sx * 0.22, 0, 0), col, o, rot=(0, -sx * 0.35, 0))
        s._birds.append((objs, cx, cy, z, r_))
    def flicker(s, light, base=None):
        s.flick.append((light, base if base is not None else light.data.energy, random.random() * 9))
    # ---- per-frame
    def people(s, shot):
        """Person NPCs of a shot (for SETCHARS so the NPCCHECK gate covers them; animals are skipped)"""
        return [w.P for w in s.walkers.get(shot, []) if isinstance(w.P, Person)] + [i.P for i in s.idlers.get(shot, []) if isinstance(i.P, Person)]
    def motion_report(s, shot, t0, t1):
        """acceptance check for 'NPCs are frozen': how many background people moved > 0.5 m between t0 and t1"""
        def pos(t):
            s.update(t, shot); bpy.context.view_layer.update()
            return {p.name: p.root.matrix_world.translation.copy() for p in s.people(shot)}
        a = pos(t0); b = pos(t1)
        moved = sum(1 for k in a if k in b and (a[k] - b[k]).length > 0.5)
        print('MOTION %s %.1f->%.1f: %d of %d background people moved >0.5 m (+%d idlers animating in place)' %
              (shot, t0, t1, moved, len(a), len(s.idlers.get(shot, []))))
        return moved, len(a)
    def update(s, t, shot=None):
        for sh, lst in s.walkers.items():
            on = (sh is None or sh == shot)
            for w in lst:
                vis = on and w.visible(t)
                if getattr(w, '_vis', None) != vis:
                    w._vis = vis; w.P.root.hide_render = not vis; w.P.root.hide_viewport = not vis
                    for c in w.P.root.children_recursive: c.hide_render = not vis; c.hide_viewport = not vis
                if vis: w.pose(t)
        for sh, lst in s.idlers.items():
            if sh is None or sh == shot:
                for i in lst: i.pose(t)
        for sh, lst in s.herds.items():
            if sh is None or sh == shot:
                for h in lst: h.pose(t)
        for o, base, amp, fr, ax, ph in s.flags:
            e = Euler(base); e[ax] += amp * math.sin(t * fr + ph) + 0.4 * amp * math.sin(t * fr * 2.7 + ph); e[0] += 0.3 * amp * math.sin(t * fr * 1.9 + ph)
            o.rotation_euler = e
        for objs, x, y, z, rise, per, spr in s.smokes:
            for k, o in enumerate(objs):
                u = ((t / per) + k / len(objs)) % 1.0
                o.location = (x + spr * u * math.sin(k * 2.1 + t * 0.3) + 1.2 * u * u, y + spr * u * math.cos(k * 1.7), z + rise * u)
                sc = 0.18 + 0.75 * u; o.scale = (sc, sc, sc * 0.85)
                o.hide_render = u > 0.97
        for objs, cx, cy, z, r_ in s._birds:
            for k, o in enumerate(objs):
                a = t * 0.25 + k * 0.5; rr = r_ * (0.8 + 0.2 * math.sin(k))
                o.location = (cx + rr * math.cos(a), cy + rr * math.sin(a), z + 2 * math.sin(t * 0.7 + k))
                o.rotation_euler = (0, 0.5 * math.sin(t * 9 + k), a + math.pi / 2)
        for lt, base, ph in s.flick:
            lt.data.energy = base * (0.85 + 0.1 * math.sin(t * 13 + ph) + 0.05 * math.sin(t * 31 + ph * 2))

LIFE = Life()

def validate_routes(lst=None):
    """CHECK-mode helper: ray-cast each walker route segment at knee and chest height against the static BVH.
    Prints any segment that passes through a wall (fix by moving the route, not the wall)."""
    tr = bvh(); bad = 0
    for sh, ws in LIFE.walkers.items():
        for w in ws:
            for lat in (w.lat, -w.lat):
                n = max(2, int(w.r.length / 0.5))
                for i in range(n):
                    a, _ = w.r.at(w.r.length * i / n, lat); b, _ = w.r.at(w.r.length * (i + 1) / n, lat)
                    for z in (0.45, 1.2):
                        A = a + Vector((0, 0, z)); B = b + Vector((0, 0, z)); d = B - A
                        if d.length < 1e-4: continue
                        h = tr.ray_cast(A, d.normalized(), d.length)
                        if h[0] is not None: print('ROUTE_BLOCKED', sh, w.P.name, tuple(round(c, 2) for c in h[0])); bad += 1; break
    print('ROUTE_CHECK', bad, 'blocked segments'); return bad
