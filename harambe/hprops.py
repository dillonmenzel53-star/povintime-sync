"""hprops.py — shared world for the Harambe episode (exec after chcore.py + povworld.py).
Sets on the chcore SETX offsets: BED 0 = Cincinnati Zoo (Parts 1-2, Part 3 return beats),
KIT 12000 = the family home (Part 3), LIV 36000 = Bowling Green, NYC (Part 3 news clip).
Zoo layout (metres, public ground z=0): entrance plaza y -30..-14, path/terrace y -14..-2,
rail at y=-2, bush strip y -2..0.5, moat y 0.5..7.5 (floor z=-4.2, water z=-3.85),
yard floor z=-3.4 y 7.5..34, rock wall at y=34. Ramp x 6..10 (yard -> moat), ladder x=11.
Background crowd is hand-built with mover()/pose() (modern 2016 clothes) — povworld's
LIFE.npc wardrobe is period tunic/stola, wrong for a 2016 American zoo."""
import random
RAIL_Y = -2.0; MOAT_Z = -4.2; WATER_Z = -3.85; YARD_Z = -3.4
TOPS = ['#c8102e', '#f4f4f2', '#1b2a4a', '#3a5f9a', '#2a2a2e', '#6a7a5a', '#c8b896', '#8a2a2a', '#4a6a8a', '#e0d8c8', '#5a4a6a', '#d88a3a', '#2a6a5a', '#e8e23a']
LEGS = ['#2a3446', '#1e1e22', '#4a4a52', '#6a5a42', '#2a2a38', '#c8c0b0', '#3a4a3a']

def visitor(name, seed):
    r = random.Random(seed)
    fem = r.random() < 0.45; kid = r.random() < 0.14
    P = Person(name, skin=r.choice(SKINS[1:6]), top=r.choice(TOPS), legs=r.choice(LEGS), shoes='#3a2a1a',
               hair=r.choice(HAIRS[:5]), hairstyle='bun' if fem else 'short', female=fem, kid=kid,
               h=0.6 if kid else r.uniform(0.94, 1.03))
    if r.random() < 0.4:   # baseball cap, 2016 zoo crowd
        box(name + 'cap', (0.21, 0.24, 0.09), (0, 0.01, 0.17), r.choice(TOPS), P.head, bevel=0.03)
        box(name + 'brim', (0.2, 0.14, 0.02), (0, -0.2, 0.13), r.choice(TOPS), P.head)
    return P
def dad(name='dad'):
    P = Person(name, skin='#d29a6c', top='#3a6a8a', legs='#c8b896', shoes='#2a1e16', hair='#2a1b12', hairstyle='short')
    box(name + 'cap', (0.21, 0.24, 0.09), (0, 0.01, 0.17), '#a31621', P.head, bevel=0.03)
    box(name + 'brim', (0.2, 0.14, 0.02), (0, -0.2, 0.13), '#a31621', P.head)
    return P
def kid(name, top, h=0.6, skin='#e8b48a', hair='#3d2617'):
    return Person(name, skin=skin, top=top, legs='#2a4a7a', shoes='#e8e8e8', hair=hair, hairstyle='short', kid=True, h=h)
def keeper(name, female=False, skin='#e8b48a', hair='#3d2617'):
    P = Person(name, skin=skin, top='#1d4a2a', legs='#8a7a5a', shoes='#2a2018', hair=hair,
               hairstyle='bun' if female else 'short', female=female)
    box(name + 'cap', (0.21, 0.24, 0.09), (0, 0.01, 0.17), '#1d4a2a', P.head, bevel=0.03)
    box(name + 'radio', (0.07, 0.04, 0.16), (0.24, 0.05, 0.35), '#141414', P.torso)
    return P
def firefighter(name):
    return Person(name, skin='#d29a6c', top='#1d1d1f', legs='#1d1d1f', hair='#1a1410', hairstyle='short', turnout=True, helmet=False)

def set_sun(energy=3.4, az_south=0.35, el=0.62, col='#fff1dc'):
    d = Vector((math.sin(az_south), -math.cos(az_south), 0)) * math.cos(el) + Vector((0, 0, math.sin(el)))
    SUN.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); SUN.data.energy = energy; SUN.data.color = lin(col)

def finish_build():
    """shared post-build fixes (same pattern as lprops.finish_build): sky/haze casts no shadow, EEVEE speed settings"""
    for _o in bpy.data.objects:
        if _o.name.startswith(('dome', 'hz_', 'mtn')): _o.visible_shadow = False
    if ENGINE == 'CYCLES':
        _nt = OUTLINE.node_tree; _lp = _nt.nodes.new('ShaderNodeLightPath'); _mx = _nt.nodes.new('ShaderNodeMath'); _mx.operation = 'MAXIMUM'
        _ms = [n for n in _nt.nodes if n.type == 'MIX_SHADER'][0]; _bf = [n for n in _nt.nodes if n.type == 'NEW_GEOMETRY'][0]
        _nt.links.new(_bf.outputs['Backfacing'], _mx.inputs[0]); _nt.links.new(_lp.outputs['Is Shadow Ray'], _mx.inputs[1]); _nt.links.new(_mx.outputs[0], _ms.inputs[0])
    if ENGINE == 'EEVEE':
        try: S.eevee.use_raytracing = False
        except Exception: pass
        for k_, v_ in (('shadow_maximum_resolution', 0.003), ('use_shadow_jitter', False)):
            try: setattr(SUN.data, k_, v_)
            except Exception: pass
        for k_, v_ in (('shadow_ray_count', 1), ('shadow_step_count', 4), ('use_shadows', True)):
            try: setattr(S.eevee, k_, v_)
            except Exception: pass

# ------------------------------------------------------------------ the gorilla (built from pombase primitives — the pack has no animal rig for apes)
def gorilla(name, silver=True, s=1.0, col='#2e2a26'):
    g = empty(name)
    body = empty(name + 'b', (0, 0, 0.62 * s), g)
    sphere(name + 'torso', (0.44 * s, 0.58 * s, 0.5 * s), (0, 0, 0), col, body, seg=16, ring=10)
    sphere(name + 'chest', (0.4 * s, 0.2 * s, 0.42 * s), (0, -0.42 * s, -0.05 * s), col, body, seg=12, ring=8)
    if silver: sphere(name + 'saddle', (0.45 * s, 0.5 * s, 0.3 * s), (0, 0.08 * s, 0.24 * s), '#8f8f8a', body, seg=14, ring=8)
    hd = empty(name + 'h', (0, -0.52 * s, 0.28 * s), body)
    sphere(name + 'skull', (0.24 * s, 0.26 * s, 0.27 * s), (0, 0, 0), col, hd, seg=16, ring=10)
    sphere(name + 'brow', (0.25 * s, 0.2 * s, 0.1 * s), (0, -0.08 * s, 0.1 * s), col, hd, seg=12, ring=6)
    sphere(name + 'muzzle', (0.16 * s, 0.14 * s, 0.13 * s), (0, -0.16 * s, -0.1 * s), '#4a4038', hd, seg=12, ring=8)
    for sx in (-1, 1):
        sphere(name + 'eye', (0.032 * s, 0.02 * s, 0.036 * s), (sx * 0.09 * s, -0.2 * s, 0.05 * s), '#0c0a08', hd, seg=8, ring=5)
        sphere(name + 'ear', (0.05 * s, 0.03 * s, 0.07 * s), (sx * 0.24 * s, 0, 0.02 * s), col, hd, seg=8, ring=5)
    arms = []; legs = []
    for sx in (-1, 1):
        sh = empty(name + 'sh', (sx * 0.4 * s, -0.34 * s, 0.05 * s), body)
        cyl(name + 'ua', 0.11 * s, 0.52 * s, (0, -0.1 * s, -0.24 * s), col, sh, rot=(0.5, 0, sx * 0.15), verts=10)
        el = empty(name + 'el', (0, -0.2 * s, -0.48 * s), sh)
        cyl(name + 'fa', 0.09 * s, 0.5 * s, (0, -0.06 * s, -0.22 * s), col, el, rot=(0.35, 0, 0), verts=10)
        box(name + 'hand', (0.16 * s, 0.24 * s, 0.07 * s), (0, -0.14 * s, -0.46 * s), '#241f1b', el, bevel=0.02)
        arms.append((sh, el))
        hp = empty(name + 'hp', (sx * 0.3 * s, 0.42 * s, -0.05 * s), body)
        cyl(name + 'th', 0.13 * s, 0.42 * s, (0, 0.04 * s, -0.2 * s), col, hp, rot=(-0.3, 0, 0), verts=10)
        box(name + 'foot', (0.15 * s, 0.26 * s, 0.06 * s), (0, -0.05 * s, -0.44 * s), '#241f1b', hp, bevel=0.02)
        legs.append(hp)
    return dict(root=g, body=body, head=hd, arms=arms, legs=legs, s=s, name=name)
def gorilla_pose(G, t, x, y, face, z=0.0, stand=0.0, stride=0.0, reach=0.0):
    """stand 0 = knuckle-walk quadruped, 1 = upright. stride animates a slow heavy walk."""
    s = G['s']; G['root'].location = (x, y, z); G['root'].rotation_euler = (0, 0, face)
    ph = t * 2.4 + sum(ord(c) for c in G['name']) % 7
    G['body'].location.z = (0.62 + 0.55 * stand) * s + abs(math.sin(ph)) * 0.03 * stride
    G['body'].rotation_euler = (0.38 * (1 - stand), 0, 0)
    for k, (sh, el) in enumerate(G['arms']):
        a = math.sin(ph + k * math.pi) * 0.3 * stride
        sh.rotation_euler = (a - 0.9 * stand, 0, 0)
        el.rotation_euler = (-0.25 - 0.5 * stand - reach * 0.7, 0, 0)
    for k, hp in enumerate(G['legs']):
        hp.rotation_euler = (math.sin(ph + k * math.pi + 0.4) * 0.25 * stride + 0.15 * stand, 0, 0)
    G['head'].rotation_euler = (-0.3 * (1 - stand) + 0.06 * math.sin(t * 0.6), 0, 0.12 * math.sin(t * 0.43))

def plush_gorilla(name, s=1.0, col='#3a3a3e'):
    g = empty(name)
    sphere(name + 'b', (0.13 * s, 0.12 * s, 0.15 * s), (0, 0, 0.13 * s), col, g, seg=12, ring=8)
    sphere(name + 'h', (0.1 * s, 0.1 * s, 0.1 * s), (0, -0.02 * s, 0.32 * s), col, g, seg=12, ring=8)
    sphere(name + 'mz', (0.06 * s, 0.05 * s, 0.05 * s), (0, -0.1 * s, 0.28 * s), '#6a6058', g, seg=8, ring=6)
    for sx in (-1, 1):
        cyl(name + 'a', 0.035 * s, 0.2 * s, (sx * 0.15 * s, 0, 0.12 * s), col, g, rot=(0, 0, sx * 0.5), verts=8)
        cyl(name + 'l', 0.04 * s, 0.14 * s, (sx * 0.08 * s, -0.02 * s, 0.03 * s), col, g, rot=(1.2, 0, 0), verts=8)
    return g

def stroller(name):
    g = empty(name)
    box(name + 'seat', (0.52, 0.7, 0.18), (0, 0, 0.55), '#7a2a3a', g, bevel=0.05)
    box(name + 'canopy', (0.54, 0.4, 0.3), (0, 0.18, 0.82), '#96283c', g, bevel=0.08)
    sphere(name + 'baby', (0.13, 0.16, 0.12), (0, -0.05, 0.68), '#e8b48a', g, seg=10, ring=6)
    box(name + 'blanket', (0.4, 0.4, 0.08), (0, -0.02, 0.62), '#7ab3d9', g, bevel=0.03)
    for sx in (-1, 1):
        for sy in (-0.24, 0.24):
            cyl(name + 'wh', 0.11, 0.04, (sx * 0.27, sy, 0.11), '#1a1a1a', g, rot=(0, math.pi / 2, 0), verts=12)
        cyl(name + 'leg', 0.025, 0.5, (sx * 0.25, 0.1, 0.32), '#3a3a3e', g, rot=(0.4, 0, 0), verts=8)
    box(name + 'handle', (0.5, 0.05, 0.05), (0, 0.42, 0.95), '#1a1a1a', g)
    return g

def tree(x, y, s=1.0, col='#3e6a3a'):
    cyl('trunk', 0.14 * s, 2.2 * s, (x, y, 1.1 * s), '#5a4030', verts=8)
    sphere('canopy', (1.5 * s, 1.5 * s, 1.3 * s), (x, y, 2.9 * s), col, seg=10, ring=7)
    sphere('canopy2', (1.0 * s, 1.0 * s, 0.9 * s), (x + 0.8 * s, y + 0.3 * s, 2.3 * s), col, seg=9, ring=6)

def barrel(x, y, z, col='#8a3a2a'):
    """enrichment barrel standing on a floor at height z"""
    cyl('barrel', 0.32, 0.9, (x, y, z + 0.45), col, verts=12)
    cyl('barband', 0.335, 0.07, (x, y, z + 0.18), '#3a3a3e', verts=12)
    cyl('barband', 0.335, 0.07, (x, y, z + 0.72), '#3a3a3e', verts=12)

# ------------------------------------------------------------------ pass 2 (2026-12-06): make it read as a ZOO
# glass viewing panes (same construction as the Louvre pack's glass: transparent BSDF
# blended with a faint tint emission; not static, so it never enters the collision BVH)
_GLASS = {}
def glass_mat(tint='#d7ecf2', alpha=0.16):
    if tint in _GLASS: return _GLASS[tint]
    m = bpy.data.materials.new('glass'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]
    tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*lin(tint), 1); em.inputs[1].default_value = 0.9
    mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = alpha
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    for k_, v_ in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND'), ('use_backface_culling', False)):
        try: setattr(m, k_, v_)
        except Exception: pass
    try: m.shadow_method = 'NONE'
    except Exception: pass
    m.diffuse_color = (*lin(tint), alpha); _GLASS[tint] = m; return m
def glass_box(name, size, loc, tint='#d7ecf2', alpha=0.16):
    me = cube_mesh().copy(); me.materials.clear(); me.materials.append(glass_mat(tint, alpha))
    o = bpy.data.objects.new(name, me); o.location = loc; o.scale = size; o.visible_shadow = False
    NOLINE.add(o.name); link(o, None, False); return o

def pavilion(x, y, w, d, h, wall='#e6ddca', roof='#7a4a26', rot=0.0, img='nat_lime.png'):
    """a zoo pavilion: textured walls, steep diamond-section pitched roof, door + windows
    on the front face (local -y, yawed by rot)"""
    box('pav', (w, d, h), (x, y, h / 2), wall, rot=(0, 0, rot), img=img, tile=3.0)
    s = 0.42 * d
    box('pavroof', (w + 0.7, s, s), (x, y, h + 0.297 * d - 0.35), roof, rot=(math.pi / 4, 0, rot))
    F = (math.sin(rot), -math.cos(rot)); Lf = (math.cos(rot), math.sin(rot))
    fx, fy = x + F[0] * (d / 2 + 0.03), y + F[1] * (d / 2 + 0.03)
    box('pavdoor', (1.3, 0.1, 2.3), (fx, fy, 1.15), '#3a3230', rot=(0, 0, rot))
    for sgn in (-1, 1):
        wx, wy = fx + Lf[0] * sgn * w / 4, fy + Lf[1] * sgn * w / 4
        box('pavwin', (1.5, 0.08, 1.1), (wx, wy, h * 0.55), '#2a3644', rot=(0, 0, rot))

def sign_tower(x, y, h=13.0):
    """tall entrance/sign tower: two posts, a green board with the zoo sign, a cap"""
    for sx in (-1, 1): cyl('twrpost', 0.16, h, (x + sx * 3.0, y, h / 2), '#5a4030', verts=10)
    box('twrbeam', (7.4, 0.5, 0.6), (x, y, h - 0.4), '#5a4030')
    box('twrbd', (7.6, 0.18, 2.9), (x, y, h - 2.2), '#14532d')
    plane_img('twrsign', 7.4, 2.7, (x, y - 0.12, h - 2.2), (math.pi / 2, 0, 0), 'h_sign.png')
    plane_img('twrsignN', 7.4, 2.7, (x, y + 0.12, h - 2.2), (math.pi / 2, 0, math.pi), 'h_sign.png')
    box('twrcap', (7.8, 0.7, 0.25), (x, y, h + 0.05), '#7a4a26')

def banner_pole(x, y, col):
    cyl('bpole', 0.05, 5.6, (x, y, 2.8), '#3a3f45', verts=8)
    box('bflag', (0.06, 0.85, 1.7), (x + 0.46, y, 4.55), col)
    box('bflagband', (0.065, 0.85, 0.32), (x + 0.46, y, 5.05), '#f0e6d2')
    sphere('bpolecap', (0.09, 0.09, 0.09), (x, y, 5.65), '#c99a2e', seg=8, ring=6)

def lamp_post(x, y):
    cyl('lamp', 0.06, 3.4, (x, y, 1.7), '#2a2e33', verts=8)
    sphere('lampgl', (0.14, 0.14, 0.14), (x, y, 3.5), '#fff2c0', emit=1.6, seg=8, ring=6)

def tree_row(x0, y0, x1, y1, n, seed, smin=1.25, smax=1.95, avoid=()):
    r = random.Random(seed)
    for k in range(n):
        u = k / max(1, n - 1) if n > 1 else 0.5
        x = L(x0, x1, u) + r.uniform(-1.2, 1.2); y = L(y0, y1, u) + r.uniform(-1.2, 1.2)
        if any(a < x < b and c < y < d for a, b, c, d in avoid): continue
        tree(x, y, r.uniform(smin, smax), r.choice(['#3e6a3a', '#356334', '#477448', '#2f5c30']))

_BGV = [0]
def bg_visitor(x, y, face, seed, phone=0.0):
    """a static background visitor, posed once at build (distant zoo crowd dressing)"""
    _BGV[0] += 1
    P = visitor('bgv%d' % _BGV[0], seed)
    P.pose(0.0, x, y, face, mode='idle', z=0.0, phone=phone)
    return P

def map_board(x, y):
    box('mapbd', (2.4, 0.12, 1.5), (x, y, 1.35), '#14532d')
    plane_img('map', 2.3, 1.4, (x, y - 0.08, 1.38), (math.pi / 2, 0, 0), 'h_map.png')
    for sx in (-1, 1): cyl('mappost', 0.05, 0.7, (x + sx * 0.9, y, 0.35), '#3a3a3e', verts=8)

def bench_e(x, y):
    """a bench facing +x (seat runs along y)"""
    box('bench', (0.5, 1.9, 0.08), (x, y, 0.48), '#7a5434'); box('benchb', (0.08, 1.9, 0.5), (x - 0.24, y, 0.75), '#7a5434')
    for sy in (-1, 1): box('benchleg', (0.4, 0.08, 0.45), (x, y + sy * 0.8, 0.22), '#3a3a3e')

def bench_w(x, y):
    """a bench facing -x (seat runs along y)"""
    box('bench', (0.5, 1.9, 0.08), (x, y, 0.48), '#7a5434'); box('benchb', (0.08, 1.9, 0.5), (x + 0.24, y, 0.75), '#7a5434')
    for sy in (-1, 1): box('benchleg', (0.4, 0.08, 0.45), (x, y + sy * 0.8, 0.22), '#3a3a3e')

def litter_bin(x, y):
    cyl('bin', 0.26, 0.68, (x, y, 0.34), '#3f5a3a', verts=10); cyl('binrim', 0.29, 0.07, (x, y, 0.7), '#2f4630', verts=10)

# ------------------------------------------------------------------ the zoo (BED set, x offset 0)
def zoo_grounds():
    # ground: plaza + path + terrace (concrete) and grass margins
    box('plaza', (44, 17, 0.2), (0, -22.5, -0.1), '#d8d2c2', img='nat_cobble.png', tile=3.0)
    box('path', (30, 12.5, 0.2), (0, -8, -0.1), '#d8d2c2', img='nat_cobble.png', tile=3.0)
    box('grassW', (8, 46, 0.18), (-20, -6, -0.11), '#67914c', img='nat_grass.png', tile=3.0)
    box('grassE', (8, 46, 0.18), (20, -6, -0.11), '#67914c', img='nat_grass.png', tile=3.0)
    # entrance arch + sign
    for sx in (-1, 1): box('archpost', (0.5, 0.5, 5.4), (sx * 5.5, -27, 2.7), '#5a4030')
    box('archtop', (11.5, 0.6, 0.7), (0, -27, 5.2), '#5a4030')
    plane_img('sign', 10.6, 2.4, (0, -27.35, 4.2), (math.pi / 2, 0, 0), 'h_sign.png')
    plane_img('signN', 10.6, 2.4, (0, -26.65, 4.2), (math.pi / 2, 0, math.pi), 'h_sign.png')
    # gift shop (west) + cafe block (east)
    box('giftshop', (9, 7, 4.6), (-12.5, -19, 2.3), '#ffffff', img='h_gift.png', tile=9.0)
    box('giftroof', (9.6, 7.6, 0.3), (-12.5, -19, 4.75), '#5a3c24')
    box('cafe', (9, 7, 4.2), (12.5, -19, 2.1), '#e8dcc4', img='nat_lime.png', tile=3.0)
    box('caferoof', (9.6, 7.6, 0.3), (12.5, -19, 4.35), '#7a4a26')
    for k in range(3): box('cafeWin', (1.6, 0.06, 1.4), (10 + k * 2.5, -22.55, 1.6), '#2a3644')
    # map board + benches + lamps + trees along the path
    bx = box('mapbd', (2.4, 0.12, 1.5), (-4.5, -13.5, 1.35), '#14532d'); plane_img('map', 2.3, 1.4, (-4.5, -13.58, 1.38), (math.pi / 2, 0, 0), 'h_map.png')
    for sx in (-1, 1): cyl('mappost', 0.05, 0.7, (-4.5 + sx * 0.9, -13.5, 0.35), '#3a3a3e', verts=8)
    for (x, y) in [(-7, -10), (7, -10), (-7, -5), (7, -5)]:
        box('bench', (1.9, 0.5, 0.08), (x, y, 0.48), '#7a5434'); box('benchb', (1.9, 0.08, 0.5), (x, y + 0.24, 0.75), '#7a5434')
        for sx in (-1, 1): box('benchleg', (0.08, 0.4, 0.45), (x + sx * 0.8, y, 0.22), '#3a3a3e')
    for (x, y) in [(-9, -16), (9, -16), (-11, -7), (11, -7), (-13, -24), (13, -24)]:
        cyl('lamp', 0.06, 3.4, (x, y, 1.7), '#2a2e33', verts=8); sphere('lampgl', (0.14, 0.14, 0.14), (x, y, 3.5), '#fff2c0', emit=1.6, seg=8, ring=6)
    for (x, y, s) in [(-17, -12, 1.2), (17, -13, 1.1), (-18, 2, 1.3), (18, 0, 1.0), (-16, -25, 0.9), (16, -26, 1.15), (-19, -19, 1.0), (19, -20, 0.95),
                      (-17.5, -22, 1.05), (18.5, -9, 0.9)]:
        tree(x, y, s)
    # two more benches on the terrace approach + litter bins by the map board
    for (x, y) in [(-12, -5.5), (12, -5.5)]:
        box('bench', (1.9, 0.5, 0.08), (x, y, 0.48), '#7a5434'); box('benchb', (1.9, 0.08, 0.5), (x, y + 0.24, 0.75), '#7a5434')
        for sx in (-1, 1): box('benchleg', (0.08, 0.4, 0.45), (x + sx * 0.8, y, 0.22), '#3a3a3e')
    for (x, y) in [(-6, -13.6), (8.5, -13.6)]:
        cyl('bin', 0.26, 0.68, (x, y, 0.34), '#3f5a3a', verts=10); cyl('binrim', 0.29, 0.07, (x, y, 0.7), '#2f4630', verts=10)
    # Gorilla World sign at the west end of the rail, facing the path
    for sx in (-1, 1): cyl('signpost', 0.05, 1.9, (-15.2 + sx * 1.4, -2.7, 0.95), '#5a4632', verts=8)
    box('signbd', (3.4, 0.08, 0.85), (-15.2, -2.7, 1.55), '#14532d')
    plane_img('gw_sign', 3.3, 0.82, (-15.2, -2.76, 1.55), (math.pi / 2, 0, 0), 'h_sign.png')
    # elephant yard hint, far west behind a fence
    box('elefence', (0.15, 20, 1.1), (-24.5, -8, 0.55), '#6a5a48')
    for k in range(6): box('elepost', (0.18, 0.18, 1.2), (-24.5, -17 + k * 3.6, 0.6), '#5a4a3a')
    box('eleground', (14, 22, 0.18), (-32, -8, -0.1), '#b89a6e', img='nat_mud.png', tile=3.0)
    # the little zoo train: track strip across the plaza back
    box('trackbed', (64, 1.6, 0.06), (0, -12.5, 0.03), '#8a7a66')
    for sx in (-0.5, 0.5): box('rail', (64, 0.08, 0.05), (0, -12.5 + sx, 0.09), '#5a5a5e')
    zoo_backdrop(); zoo_paths(); zoo_crowd()
    horizon(0, 0, mood='day', flat_r=55.0, seed=7)

def zoo_backdrop():
    """pass 2: grass aprons out to the horizon ring, then a full zoo perimeter —
    tree lines, pavilions, a sign tower north and the entrance pavilion south"""
    # aprons (tops at z=-0.03, tucked just under the set grounds and the hz_near ring)
    box('apronN', (72, 19.2, 0.2), (0, 44.4, -0.13), '#67914c', img='nat_grass.png', tile=3.0)
    box('apronS', (72, 23.2, 0.2), (0, -42.4, -0.13), '#67914c', img='nat_grass.png', tile=3.0)
    box('apronW', (30.2, 64.8, 0.2), (-38.9, 2.4, -0.13), '#67914c', img='nat_grass.png', tile=3.0)
    box('apronE', (30.2, 64.8, 0.2), (38.9, 2.4, -0.13), '#67914c', img='nat_grass.png', tile=3.0)
    # pavilions: two north (behind the gorilla wall), entrance south, one east, one west
    pavilion(-14, 46, 11, 7, 5.2, wall='#e6ddca', roof='#7a4a26', rot=0.0)
    pavilion(16, 49, 13, 8, 6.0, wall='#dccdb2', roof='#5f4630', rot=0.0)
    pavilion(0, -45, 18, 7, 5.5, wall='#e6ddca', roof='#7a4a26', rot=math.pi)
    plane_img('entsign', 9.0, 2.2, (0, -41.35, 4.6), (math.pi / 2, 0, math.pi), 'h_sign.png')
    pavilion(40, 28, 12, 7, 5.6, wall='#e6ddca', roof='#7a4a26', rot=-math.pi / 2)
    pavilion(-42, 12, 12, 7, 5.6, wall='#dccdb2', roof='#5f4630', rot=math.pi / 2)
    # the tall sign tower behind the gorilla wall, dead centre
    sign_tower(0, 46, 13.0)
    # dense tree lines closing every horizon
    tree_row(-33, 43, 33, 43, 16, 41, avoid=[(-21, -7, 41, 51), (8, 24, 43.5, 54.5)])
    tree_row(-24, 50.5, 24, 50.5, 11, 42, smin=1.5, smax=2.1, avoid=[(-21, -7, 41, 51), (8, 24, 43.5, 54.5)])
    tree_row(-30, -50, 30, -50, 13, 43, avoid=[(-10.5, 10.5, -52, -40)])
    tree_row(-46, -16, -46, 30, 9, 44)
    tree_row(50, -14, 50, 28, 8, 45)
    tree_row(-30, -38, -14, -38, 4, 46, smin=1.0, smax=1.5)
    tree_row(14, -38, 30, -38, 4, 47, smin=1.0, smax=1.5)
    # service road behind the gorilla wall (the keeper building sits on it, in gorilla_world)
    box('svroad', (46, 3.4, 0.15), (0, 38.6, -0.095), '#9a958c', img='nat_cobble.png', tile=4.0)

def zoo_paths():
    """pass 2: branching path network, the east neighbour exhibit, kiosk, boards, banners"""
    # east branch off the main path + the viewing strip along the neighbour exhibit
    box('pathE', (26, 5, 0.2), (28, -5, -0.1), '#d8d2c2', img='nat_cobble.png', tile=3.0)
    box('pathEv', (4, 26, 0.2), (25.5, 9, -0.1), '#d8d2c2', img='nat_cobble.png', tile=3.0)
    # west connector + the elephant viewing strip
    box('pathW', (7, 4.5, 0.2), (-17.5, -12, -0.1), '#d8d2c2', img='nat_cobble.png', tile=3.0)
    box('pathWv', (3.8, 24, 0.2), (-22.3, -8, -0.1), '#d8d2c2', img='nat_cobble.png', tile=3.0)
    # south path: plaza to the entrance pavilion
    box('pathS', (8, 16, 0.2), (0, -39, -0.1), '#d8d2c2', img='nat_cobble.png', tile=3.0)
    # the neighbour exhibit east: post-and-rail fence, shelter, rocks, trees, trough
    for k in range(9):
        y = -2 + k * 3.25
        box('efpost', (0.14, 0.14, 1.15), (28, y, 0.57), '#6a5a48'); box('efpost', (0.14, 0.14, 1.15), (48, y, 0.57), '#6a5a48')
    for k in range(7):
        x = 28 + k * 3.33
        box('efpost', (0.14, 0.14, 1.15), (x, -2, 0.57), '#6a5a48'); box('efpost', (0.14, 0.14, 1.15), (x, 24, 0.57), '#6a5a48')
    for z in (0.55, 1.05):
        box('efrail', (0.09, 26.5, 0.09), (28, 11, z), '#7a6a52'); box('efrail', (0.09, 26.5, 0.09), (48, 11, z), '#7a6a52')
        box('efrail', (20.5, 0.09, 0.09), (38, -2, z), '#7a6a52'); box('efrail', (20.5, 0.09, 0.09), (38, 24, z), '#7a6a52')
    box('efshelter', (6, 4, 3.0), (42, 18, 1.5), '#6a5a48')
    box('efshelroof', (6.6, 4.6, 0.25), (42, 18, 3.1), '#5a3c24')
    box('eftrough', (1.8, 0.7, 0.5), (31, 16, 0.25), '#5a6a72')
    for (x, y, s) in [(36, 14, 1.1), (44, 3, 0.9)]:
        sphere('efrock', (s, s * 0.85, s * 0.7), (x, y, 0.3), '#8a867e', img='nat_rock.png', tile=1.5, static=True, seg=8, ring=6)
    for (x, y, s) in [(38, 6, 1.3), (33, 20, 1.15), (45, 10, 1.25)]:
        tree(x, y, s)
    # exhibit sign at the viewing path
    box('efsignbd', (0.1, 2.2, 1.5), (27.0, 2, 1.3), '#14532d')
    plane_img('efsign', 2.1, 1.4, (26.93, 2, 1.32), (math.pi / 2, 0, -math.pi / 2), 'h_info.png')
    for sy in (-1, 1): cyl('efsignpost', 0.05, 0.55, (27.0, 2 + sy * 0.85, 0.27), '#3a3a3e', verts=8)
    # elephant-yard dressing west: two trees inside the fence + a hay pile
    tree(-36, -14, 1.2); tree(-27, 0.5, 1.05)
    sphere('hay', (1.1, 1.1, 0.55), (-28, -7, 0.3), '#c8b060', seg=9, ring=6)
    # food kiosk on its own pad, east junction (counter, canopy, sign, crates)
    box('kioskpad', (10, 5, 0.2), (19.5, -9.8, -0.1), '#d8d2c2', img='nat_cobble.png', tile=3.0)
    box('kiosk', (3.6, 1.2, 1.05), (19.5, -10.2, 0.52), '#a8522e')
    box('kioskback', (3.6, 0.5, 1.9), (19.5, -10.95, 0.95), '#8a3a2a')
    for dx in (-1.9, 1.9):
        for dy in (-0.95, 0.95):
            cyl('kioskpost', 0.05, 2.3, (19.5 + dx, -10.2 + dy, 1.15), '#5a4632', verts=8)
    box('kioskroof', (4.4, 2.4, 0.12), (19.5, -10.2, 2.36), '#c99a2e')
    box('kiosksign', (3.4, 0.06, 0.6), (19.5, -9.14, 1.95), '#14532d')
    plane_img('kiosksignf', 3.3, 0.55, (19.5, -9.10, 1.95), (math.pi / 2, 0, math.pi), 'h_sign.png')
    box('crate', (0.55, 0.55, 0.55), (17.3, -10.6, 0.27), '#b08a54')
    box('crate', (0.5, 0.5, 0.5), (17.35, -10.55, 0.8), '#a37c46')
    # wayfinding boards at the south and west junctions
    map_board(1.8, -32.8); map_board(-15.8, -8.5)
    # bench + bin clusters on the new paths
    bench_e(24.0, 6); litter_bin(24.2, 8.6)
    bench_e(24.0, 17); litter_bin(24.2, 19.6)
    bench_w(-21.2, -6); litter_bin(-21.0, -3.4)
    # banner poles flanking the terrace approach + the plaza
    banner_pole(14.8, -4.6, '#a31621'); banner_pole(-14.8, -4.6, '#14532d')
    banner_pole(18.5, -19, '#c99a2e'); banner_pole(-18.5, -19, '#a31621')
    # extra lamp posts on the new paths
    lamp_post(16.8, -9.0); lamp_post(25.3, 20.5); lamp_post(-22.3, -16.5); lamp_post(3.5, -33)

def zoo_crowd():
    """pass 2: static visitors spread over plaza + paths (rail action zone untouched)"""
    # browsing pairs at the gift shop and cafe fronts
    bg_visitor(-5.6, -18.2, yaw_to(-1, 0.3), 901); bg_visitor(-5.2, -19.7, yaw_to(-1, -0.2), 908)
    bg_visitor(11.0, -23.6, yaw_to(-0.3, -1), 915); bg_visitor(12.3, -23.9, yaw_to(0.2, -1), 922, phone=0.6)
    # a standing group mid-plaza, watching the train line
    bg_visitor(-8.6, -20.5, yaw_to(0.4, 1), 929); bg_visitor(-7.4, -21.3, yaw_to(-0.2, 1), 936); bg_visitor(-9.7, -21.6, yaw_to(0.1, 1), 943)
    # east branch: a pair heading for the neighbour exhibit
    bg_visitor(17.2, -4.6, math.pi, 950); bg_visitor(18.2, -5.6, math.pi, 957, phone=0.7)
    # the kiosk family
    bg_visitor(18.2, -8.6, yaw_to(0.2, -1), 964); bg_visitor(19.7, -8.5, yaw_to(-0.2, -1), 971); bg_visitor(19.0, -8.9, yaw_to(0, -1), 978)
    # east viewing path: two watchers at the neighbour fence
    bg_visitor(25.3, 6.2, yaw_to(1, 0), 985); bg_visitor(25.6, 12.5, yaw_to(1, 0.2), 992, phone=0.6)
    # west side: elephant watchers on the viewing strip + one at the junction
    bg_visitor(-22.3, -2.0, yaw_to(-1, 0.1), 999); bg_visitor(-22.6, 3.5, yaw_to(-1, -0.2), 1006)
    bg_visitor(-21.5, -15.5, yaw_to(-1, 0.4), 1013)
    # south entrance path: arrivals walking in
    bg_visitor(1.8, -36, math.pi, 1020); bg_visitor(-1.6, -41, math.pi, 1027)

def train_group():
    g = empty('train')
    box('loco', (3.2, 1.5, 1.3), (0, 0, 0.85), '#a31621', g, bevel=0.08)
    box('lococab', (1.2, 1.4, 0.9), (1.1, 0, 1.9), '#7a1018', g, bevel=0.05)
    cyl('locochim', 0.16, 0.5, (-1.2, 0, 1.75), '#1a1a1a', g, verts=10)
    for k in range(2):
        box('tcar', (2.8, 1.4, 0.9), (3.6 + k * 3.2, 0, 0.65), ['#2a6a8a', '#c99a2e'][k], g, bevel=0.06)
        box('tcan', (2.9, 1.5, 0.08), (3.6 + k * 3.2, 0, 1.14), '#f0e6d2', g)
    for dx in (-1.2, 0.2, 2.6, 4.6, 5.8, 7.8):
        cyl('twheel', 0.3, 0.1, (dx, -0.72, 0.3), '#1a1a1a', g, rot=(math.pi / 2, 0, 0), verts=10)
        cyl('twheel', 0.3, 0.1, (dx, 0.72, 0.3), '#1a1a1a', g, rot=(math.pi / 2, 0, 0), verts=10)
    return g

def gorilla_world():
    # terrace edge + the old (2016) barrier: wood top rail, posts, two cables (USDA: 32 in to top rail)
    box('terrace', (36, 0.6, 0.25), (0, -1.7, -0.12), '#9a8a76')
    for k in range(19):
        x = -16 + k * 2.0; box('railpost', (0.09, 0.09, 0.82), (x, RAIL_Y, 0.41), '#5a4632')
    box('railwood', (33, 0.14, 0.09), (0, RAIL_Y, 0.84), '#7a5a38')
    box('railwood2', (33, 0.1, 0.07), (0, RAIL_Y, 0.5), '#6a4e30')
    for z in (0.48, 0.63): box('cable', (33, 0.02, 0.02), (0, RAIL_Y, z), '#3a3a3e')
    # pass 2: glass viewing panels in the side sections of the rail (centre stays open
    # rail where the action is), dark sills below; panes sit just inside the cable line
    for gx in (-15, -13, -11, -9, -7, 7, 9, 11, 13, 15):
        glass_box('pane%d' % gx, (1.88, 0.04, 0.8), (gx, RAIL_Y + 0.06, 0.47))
    for sx in (-1, 1): box('glasssill', (9.7, 0.09, 0.07), (sx * 11, RAIL_Y, 0.05), '#2e3134')
    # bush strip (dense planting between rail and the drop)
    r = random.Random(31)
    for k in range(46):
        x = -16 + k * 0.72 + r.uniform(-0.15, 0.15); y = r.uniform(-1.5, 0.2); s = r.uniform(0.5, 0.85)
        if abs(x - 0.25) < 1.05: continue   # the gap in the planting a small boy can slip through
        sphere('bush', (s, s * 0.8, s * 0.75), (x, y, 0.35), '#2f5a2a' if k % 3 else '#38662f', seg=8, ring=6)
    # moat: stone walls + shallow water over a concrete floor
    box('moatfloor', (36, 7.4, 0.2), (0, 4.0, MOAT_Z - 0.1), '#8f8b82', img='nat_stone.png', tile=3.0)
    box('moatwallN', (36, 0.5, 4.4), (0, 0.35, -2.1), '#b5aca0', img='nat_rock.png', tile=3.0)
    box('moatwallS', (36, 0.5, 1.2), (0, 7.65, MOAT_Z + 0.6), '#b5aca0', img='nat_rock.png', tile=3.0)
    box('water', (36, 7.0, 0.06), (0, 4.0, WATER_Z), '#9fc4cc', img='l_water.png', tile=2.0, flat=True)
    # yard: grass, rocks, big log, trees, shelter at the back
    box('yard', (40, 27, 0.2), (0, 20.75, YARD_Z - 0.1), '#6f9450', img='nat_grass.png', tile=2.2)
    box('rockwall', (42, 1.2, 8.5), (0, 34.5, YARD_Z + 4.25), '#aca294', img='nat_rock.png', tile=4.0)
    box('yardwallW', (1.2, 27, 5.0), (-19.5, 20.75, YARD_Z + 2.5), '#aca294', img='nat_rock.png', tile=4.0)
    box('yardwallE', (1.2, 27, 5.0), (19.5, 20.75, YARD_Z + 2.5), '#aca294', img='nat_rock.png', tile=4.0)
    box('shelter', (7, 3, 4.4), (-11, 32.5, YARD_Z + 2.2), '#6a5a48')
    box('shelterdoor', (2.2, 0.15, 3.0), (-11, 30.9, YARD_Z + 1.5), '#14161a')
    # pass 2: keeper/service building — a facade block against the yard side of the rear
    # wall (door, window, roof slab, sign) and the building mass behind the wall, its top
    # and roof reading over the wall from the visitor side
    box('keepfac', (7, 1.5, 3.4), (13.5, 33.55, YARD_Z + 1.7), '#ddd2ba', img='nat_lime.png', tile=2.0)
    box('keepdoor', (1.1, 0.1, 2.2), (11.5, 32.75, YARD_Z + 1.1), '#3a3230')
    box('keepwin', (1.4, 0.08, 1.0), (15.3, 32.76, YARD_Z + 2.0), '#2a3644')
    box('keeproof', (7.6, 2.0, 0.18), (13.5, 33.5, YARD_Z + 3.5), '#6a5138')
    plane_img('keepsign', 1.8, 0.5, (11.5, 32.68, YARD_Z + 2.6), (math.pi / 2, 0, 0), 'h_sign.png')
    box('keepmass', (13, 5.5, 6.8), (3, 38.5, 3.4), '#cfc4ae', img='nat_lime.png', tile=3.0)
    box('keepmassroof', (13.8, 6.3, 0.35), (3, 38.5, 6.95), '#5a3c24')
    cyl('keepvent', 0.22, 1.1, (0.5, 39.5, 7.6), '#8a8a84', verts=10)
    cyl('log', 0.42, 6.5, (-4, 16, YARD_Z + 0.42), '#6a4a2e', rot=(0, math.pi / 2, 0.3), verts=10)
    for (x, y, s) in [(-14, 24, 1.4), (13, 26, 1.5), (4, 29, 1.2), (-6, 31, 1.1), (-16.5, 17, 1.25), (16.8, 23, 1.2)]:
        cyl('ytree', 0.16 * s, 2.4 * s, (x, y, YARD_Z + 1.2 * s), '#5a4030', verts=8)
        sphere('ycan', (1.6 * s, 1.6 * s, 1.4 * s), (x, y, YARD_Z + 3.1 * s), '#33602e', seg=9, ring=6)
        sphere('ycan2', (1.05 * s, 1.05 * s, 0.9 * s), (x + 0.95 * s, y + 0.35 * s, YARD_Z + 2.45 * s), '#2a5526', seg=8, ring=6)
    for k in range(9):
        x = -15 + k * 3.8; sphere('yrock', (r.uniform(0.5, 1.1), r.uniform(0.5, 1.0), r.uniform(0.4, 0.8)), (x, 9.5 + (k % 3), YARD_Z + 0.3), '#7a7a74', seg=8, ring=6)
    # ---- enrichment dressing (2026-12-06): ground variation, climbing structure, props, planting
    # worn dirt patches + the keepers' worn path from the shelter door into the yard
    for (px, py, pw, pd) in [(-6, 12.5, 4.5, 3.0), (5.5, 15.5, 3.5, 2.5), (12, 16.5, 3.0, 2.4), (-15.5, 26, 3.2, 2.4), (8, 25.5, 3.4, 2.4)]:
        box('dirt', (pw, pd, 0.03), (px, py, YARD_Z + 0.015), '#977950', img='nat_mud.png', tile=1.6)
    box('wornpath', (2.0, 10.0, 0.03), (-7, 26, YARD_Z + 0.015), '#8f7350', rot=(0, 0, 0.727), img='nat_mud.png', tile=1.8)
    # climbing structure mid-yard: four posts, a platform, two beams and a hanging rope
    for dx in (-0.85, 0.85):
        for dy in (-0.85, 0.85):
            cyl('climbpost', 0.09, 2.6, (0.5 + dx, 13.5 + dy, YARD_Z + 1.3), '#8a6a48', img='nat_wood.png', tile=1.2, verts=10)
    box('climbplat', (2.0, 2.0, 0.12), (0.5, 13.5, YARD_Z + 1.55), '#a8845c', img='nat_wood.png', tile=1.2)
    for dy in (-0.6, 0.6):
        cyl('climbbeam', 0.07, 2.6, (0.5, 13.5 + dy, YARD_Z + 2.5), '#8a6a48', rot=(0, math.pi / 2, 0), img='nat_wood.png', tile=1.2, verts=10)
    cyl('climbrope', 0.035, 1.8, (1.6, 13.5, YARD_Z + 1.55), '#c8b896', rot=(0.5, 0, 0.2), verts=8)
    # extra logs, enrichment barrels and balls
    cyl('log2', 0.38, 5.5, (-9, 14.5, YARD_Z + 0.38), '#6a4a2e', rot=(0, math.pi / 2, 0.9), img='nat_wood.png', tile=1.6, verts=10)
    cyl('log3', 0.3, 2.2, (12.5, 15.5, YARD_Z + 0.3), '#5f422a', rot=(0, math.pi / 2, -0.4), img='nat_wood.png', tile=1.4, verts=10)
    barrel(-13, 12, YARD_Z); barrel(15.5, 21, YARD_Z, col='#2a4a7a')
    sphere('yball', (0.28, 0.28, 0.28), (-12.4, 12.9, YARD_Z + 0.28), '#c8102e', seg=12, ring=8)
    sphere('yball', (0.24, 0.24, 0.24), (3.5, 11.3, YARD_Z + 0.24), '#e8c832', seg=12, ring=8)
    # more rocks: a textured row along the moat wall and three big ones at the west end
    for (x, y, s) in [(-11.5, 10.8, 0.8), (-4.2, 11.2, 0.6), (2.8, 10.6, 0.7), (13.5, 11.0, 0.85)]:
        sphere('yrock2', (s, s * 0.85, s * 0.7), (x, y, YARD_Z + 0.28), '#8a867e', img='nat_rock.png', tile=1.5, static=True, seg=8, ring=6)
    for (x, y, s) in [(-17.2, 14, 1.25), (-16.6, 22.5, 1.0), (-17.4, 29.5, 1.15)]:
        sphere('yrock3', (s, s * 0.85, s * 0.72), (x, y, YARD_Z + 0.42), '#8a867e', img='nat_rock.png', tile=1.8, static=True, seg=9, ring=6)
    # planting along the yard walls
    for (x, y, s) in [(-18.2, 12, 1.0), (-18.2, 15.5, 0.85), (-18.2, 19, 1.15), (-18.2, 25.5, 0.95), (-18.2, 29, 1.1), (-18.2, 32.5, 0.9),
                      (18.2, 13, 0.95), (18.2, 17, 1.1), (18.2, 20.5, 0.85), (18.2, 27, 1.05), (18.2, 31, 0.9),
                      (-5, 32.9, 0.95), (-1.5, 32.9, 1.1), (2, 32.9, 0.9), (5.5, 32.9, 1.0), (9, 32.9, 0.85), (12.5, 32.9, 1.05), (16, 32.9, 0.9)]:
        sphere('ybush', (s, s * 0.85, s * 0.8), (x, y, YARD_Z + 0.5), '#2f5a2a' if (int(x * 10 + y * 10) % 3) else '#38662f', seg=8, ring=6)
    # grass tufts scattered over the yard floor
    for (x, y) in [(-3, 10.8), (6.2, 12.2), (-11, 17.5), (14.5, 19.5), (-16, 24.5), (10, 28.5), (0, 30.5), (-7.5, 33), (17, 27), (-13.5, 10.5), (4.2, 22.8), (-1.5, 17.8)]:
        sphere('tuft', (0.32, 0.32, 0.16), (x, y, YARD_Z + 0.1), '#4a7038', seg=7, ring=5)
    # moat dressing: rocks breaking the waterline along both walls + a small cluster west
    for (x, y, s) in [(-15, 6.9, 0.8), (-11.5, 6.9, 0.65), (13.5, 6.9, 0.75), (16.5, 6.9, 0.6),
                      (-14, 1.05, 0.7), (12.5, 1.05, 0.6), (15.5, 1.05, 0.72)]:
        sphere('mrock', (s, s * 0.75, s * 0.68), (x, y, MOAT_Z + 0.3), '#98928a', img='nat_rock.png', tile=1.4, static=True, seg=8, ring=6)
    sphere('mrock', (0.75, 0.62, 0.55), (-9, 4.2, WATER_Z + 0.05), '#98928a', img='nat_rock.png', tile=1.4, static=True, seg=9, ring=6)
    sphere('mrock', (0.45, 0.4, 0.35), (-10.3, 3.4, WATER_Z - 0.05), '#98928a', img='nat_rock.png', tile=1.2, static=True, seg=8, ring=5)
    # rock ramp x 6..10: yard (z -3.4) down to the moat floor (z -4.2), and the ladder at x=11
    # (ramp + ladder built by ramp_ladder(), called from the scene scripts)
    # info board at the rail + the pre-existing gorilla statue on the terrace (flowers arrive in Part 3)
    box('infobd', (2.6, 0.12, 1.7), (5.5, -2.9, 1.3), '#1d4a2a'); plane_img('info', 2.5, 1.6, (5.5, -2.98, 1.32), (math.pi / 2, 0, math.pi), 'h_info.png')
    for sx in (-1, 1): cyl('infopost', 0.05, 0.5, (5.5 + sx * 1.0, -2.9, 0.25), '#3a3a3e', verts=8)
    box('plinth', (1.3, 1.3, 1.1), (14, -6, 0.55), '#8a8a84')
    return

def ramp_ladder():
    # stone steps from the yard down the moat's south wall, x 6..10
    for k in range(4):
        z = YARD_Z - 0.2 - k * 0.2
        box('step', (4.2, 0.9, 0.22), (8, 7.9 - k * 0.55, z), '#8a8578')
    box('rampfloor', (4.2, 2.6, 0.15), (8, 6.2, MOAT_Z + 0.35), '#8a8578')
    # ladder: two rails + rungs, moat floor -> yard at x=11
    for sx in (-0.3, 0.3):
        cyl('ladrail', 0.035, 1.6, (11 + sx, 7.2, (MOAT_Z + YARD_Z) / 2 + 0.3), '#5a5a5e', rot=(0.5, 0, 0), verts=8)
    for k in range(4):
        cyl('rung', 0.025, 0.6, (11, 7.55 - k * 0.28, MOAT_Z + 0.45 + k * 0.3), '#5a5a5e', rot=(0, 0, math.pi / 2), verts=8)

def new_barrier(y=RAIL_Y):
    """Part 3: the June 2016 barrier — 42 in, solid wood beams top/bottom, knotted rope netting.
    Built at y (the new line stands in front of the old rail)."""
    box('newrailT', (33, 0.16, 0.12), (0, y, 1.07), '#7a5a38')
    box('newrailB', (33, 0.16, 0.12), (0, y, 0.18), '#7a5a38')
    for k in range(19):
        x = -16 + k * 2.0; box('newpost', (0.1, 0.1, 1.07), (x, y, 0.53), '#5a4632')
    for k in range(65):
        x = -16 + k * 0.5
        cyl('netv', 0.016, 0.85, (x, y, 0.62), '#c8b896', verts=6)
    for z in (0.4, 0.62, 0.84):
        cyl('neth', 0.016, 33, (0, y, z), '#c8b896', rot=(0, 0, math.pi / 2), verts=6)

def bronze_gorilla(name, s=1.15):
    """the pre-existing gorilla statue (terrace plinth) — bronze, standing."""
    G = gorilla(name, silver=False, s=s, col='#6a5136')
    return G

# ------------------------------------------------------------------ home (KIT set) + NYC (LIV set)
def home_set(cx):
    yN = room_walls(cx, 0, 11, 8, 0, 3.1, 'nat_lime.png', win=(-1.5, 1.5, 1.1, 2.4), wall_col='#e6ddca', tile=2.0)
    # couch + cushions facing the TV (TV on the south wall, camera side) — furniture people
    # SIT on is static=False: a seated hip rests on the cushion by design (engine opt-out)
    box('couch', (3.4, 1.1, 0.55), (cx - 0.5, 1.2, 0.28), '#5a6a7a', bevel=0.08, static=False)
    box('couchback', (3.4, 0.3, 0.75), (cx - 0.5, 1.72, 0.62), '#52626f', bevel=0.08, static=False)
    for sx in (-1, 1): box('couarm', (0.3, 1.1, 0.35), (cx - 0.5 + sx * 1.62, 1.2, 0.75), '#52626f', bevel=0.06, static=False)
    box('cush1', (0.7, 0.7, 0.14), (cx - 1.2, 1.15, 0.62), '#c99a2e', rot=(0.2, 0, 0.1), bevel=0.05, static=False)
    box('cush2', (0.7, 0.7, 0.14), (cx + 0.25, 1.15, 0.62), '#a8352c', rot=(0.2, 0, -0.08), bevel=0.05, static=False)
    box('rug', (4.4, 2.6, 0.03), (cx - 0.5, -0.6, 0.015), '#8a4a3a', static=False)
    box('tvstand', (2.6, 0.5, 0.45), (cx - 0.5, -3.4, 0.22), '#4a3626', static=False)
    box('tv', (2.3, 0.08, 1.3), (cx - 0.5, -3.42, 1.35), '#0c0e12')
    plane_img('tvscreen', 2.16, 1.16, (cx - 0.5, -3.47, 1.35), (math.pi / 2, 0, 0), 'h_tvnews.png')
    # kitchen hint east + a doorway west, family photos on the wall
    box('counter', (2.6, 0.9, 0.9), (cx + 3.9, 2.8, 0.45), '#9a8a76'); box('countertop', (2.7, 1.0, 0.06), (cx + 3.9, 2.8, 0.93), '#e8e2d4')
    for k in range(3): box('photo', (0.5, 0.04, 0.62), (cx - 3.4 + k * 0.75, -3.86, 1.9), ['#c8b896', '#a8c686', '#7ab3d9'][k])
    lamp = point('homelamp', (cx - 0.5, 0.5, 2.5), '#ffd9a0', 260, radius=0.4)
    return lamp

def nyc_set(cx):
    box('nycpave', (46, 30, 0.2), (cx, 0, -0.1), '#ffffff', img='nat_cobble.png', tile=3.0)
    # skyline silhouettes
    r = random.Random(4)
    for k in range(12):
        x = cx - 30 + k * 5.6; h = r.uniform(14, 30)
        box('nycbld', (4.6, 3, h), (x, 17, h / 2), '#3a4250' if k % 2 else '#454e5e')
    # the bull (dark bronze, head down)
    g = empty('bull')
    sphere('bullbody', (0.95, 1.7, 0.95), (0, 0, 1.35), '#5a4630', g, seg=14, ring=9)
    hd = empty('bullh', (0, -1.8, 0.75), g)
    sphere('bullhead', (0.5, 0.62, 0.5), (0, 0, 0), '#5a4630', hd, seg=12, ring=8)
    for sx in (-1, 1):
        cyl('horn', 0.05, 0.55, (sx * 0.5, 0.05, 0.3), '#8a7350', hd, rot=(0, 0, sx * 1.9), verts=8)
        cyl('bullleg', 0.11, 1.0, (sx * 0.55, -1.1, -0.85), '#5a4630', g, verts=8)
        cyl('bullleg2', 0.11, 1.0, (sx * 0.55, 1.1, -0.85), '#5a4630', g, verts=8)
    cyl('bulltail', 0.04, 1.1, (0.2, 1.85, 1.3), '#5a4630', g, rot=(0.7, 0, 0.3), verts=8)
    g.location = (cx - 4, 4, 0)
    # bananas piled in front of the bull
    for k in range(26):
        a = r.uniform(0, 6.28); rr = r.uniform(0, 1.1)
        cyl('banana', 0.035, 0.22, (cx - 4 + math.cos(a) * rr, 4 - 2.6 + math.sin(a) * rr * 0.5, 0.06 + 0.05 * (k % 3)), '#e8c832', rot=(1.2, 0, a), verts=6)
    # statue plinth facing the bull
    box('nycplinth', (1.6, 1.6, 0.5), (cx + 3.5, -1.5, 0.25), '#6a6a6e')
    return g
