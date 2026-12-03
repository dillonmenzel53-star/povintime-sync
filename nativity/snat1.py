"""POV The First Christmas — Part 1 (The Days Before: the road, Bethlehem at the census, the fields at dusk).
Fictional composite shepherds: YOU (Eli, POV), MICAH (old shepherd), TOBI (the boy). Mary and Joseph are seen once, from a distance, in silence.
Usage: blender -b --factory-startup -P snat1.py -- OUTDIR START END [STEP]
  env ENGINE=EEVEE|WORKBENCH, RES=1080x1920, SAMPLES, CHECK=1 (camera collision check), MP4=name (video), STILLS=t1,t2,.. (seconds)
Look: cel/toon shading (Shader-to-RGB ramp) + inverted-hull black outlines, first-person camera, bare hands + shepherd's staff.
Timeline is in output seconds (no warp): S1 road 0-17, S2 town 17-39, S3 fields dusk 39-51, S4 hillside night 51-62.
"""
import os
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, 'pombase.py')).read()
_src = _src.replace("LINES = json.load(open(os.path.join(HERE, 'pp%dlines.json' % PART)))", "LINES = json.load(open(os.path.join(HERE, 'pnat1lines.json')))")
_src = _src.replace("_WF = os.path.join(HERE, 'pp%dwarp.json' % PART)", "_WF = os.path.join(HERE, 'pnat1warp_none.json')")
__file__ = os.path.join(_here, 'pombase.py')
exec(_src)
HERE = _here
import bpy, math, json
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

SHOTS = [('S1', 0.0, 17.0), ('S2', 17.0, 39.0), ('S3', 39.0, 51.0), ('S4', 51.0, 62.0)]
def shot_of(v):
    for n, a, b in SHOTS:
        if a <= v < b: return n
    return None

# ================================================================== look: toon materials + outlines (kit verbatim)
S.view_settings.view_transform = 'Standard'
try: S.view_settings.look = 'None'
except Exception: pass
if ENGINE == 'WORKBENCH':
    S.display.shading.show_backface_culling = True
_tmats = {}
SKINSET = set(c.lower() for c in list(SKINS) + ['#f2c9a6', '#efc29e', '#e8b894', '#efc4a0', '#f0c4a0'])
def mat(color, rough=0.6, metal=0.0, emit=0.0, img=None, tile=0.0, flat=False):
    """toon material: 3-step light ramp x base colour (x texture); emissive stays flat-bright"""
    if isinstance(color, str) and color.lower() in SKINSET and not emit and not img: emit = 1.12
    rgb = lin(color); key = (tuple(round(c, 3) for c in rgb), emit, img, tile, flat)
    if key in _tmats: return _tmats[key]
    m = bpy.data.materials.new('t%d' % len(_tmats)); m.diffuse_color = (*rgb, 1); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; Lk = nt.links
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]
    base = N.new('ShaderNodeRGB'); base.outputs[0].default_value = (*rgb, 1); col = base.outputs[0]
    if img:
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(HERE, 'tex', img), check_existing=True)
        if tile:
            tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / tile,) * 3
            Lk.new(tc.outputs['Object'], mp.inputs['Vector']); Lk.new(mp.outputs['Vector'], t.inputs['Vector']); t.projection = 'BOX'; t.projection_blend = 0.15
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        Lk.new(t.outputs['Color'], mx.inputs[6]); Lk.new(base.outputs[0], mx.inputs[7]); col = mx.outputs[2]
        N.active = t
    em = N.new('ShaderNodeEmission')
    if ENGINE == 'CYCLES' and not (emit or flat):
        df = N.new('ShaderNodeBsdfDiffuse'); Lk.new(col, df.inputs['Color']); Lk.new(df.outputs[0], out.inputs['Surface']); _tmats[key] = m; return m
    if emit or flat:
        Lk.new(col, em.inputs['Color']); em.inputs['Strength'].default_value = emit or 1.0
    else:
        df = N.new('ShaderNodeBsdfDiffuse'); s2r = N.new('ShaderNodeShaderToRGB'); Lk.new(df.outputs[0], s2r.inputs[0])
        rp = N.new('ShaderNodeValToRGB'); rp.color_ramp.interpolation = 'CONSTANT'
        el = rp.color_ramp.elements; el[0].position = 0.0; el[0].color = (0.40, 0.40, 0.46, 1); el[1].position = 0.10; el[1].color = (0.72, 0.72, 0.76, 1)
        e3 = el.new(0.42); e3.color = (1.0, 1.0, 1.0, 1)
        Lk.new(s2r.outputs['Color'], rp.inputs['Fac'])
        tint = N.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'; tint.inputs['Factor'].default_value = 1.0
        Lk.new(rp.outputs['Color'], tint.inputs[6]); Lk.new(col, tint.inputs[7])
        lc = N.new('ShaderNodeMix'); lc.data_type = 'RGBA'; lc.blend_type = 'MULTIPLY'; lc.inputs['Factor'].default_value = 1.0
        Lk.new(s2r.outputs['Color'], lc.inputs[6]); Lk.new(col, lc.inputs[7])
        ad = N.new('ShaderNodeMix'); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'; ad.inputs['Factor'].default_value = 0.55
        Lk.new(tint.outputs[2], ad.inputs[6]); Lk.new(lc.outputs[2], ad.inputs[7])
        Lk.new(ad.outputs[2], em.inputs['Color']); em.inputs['Strength'].default_value = 1.0
    Lk.new(em.outputs[0], out.inputs['Surface'])
    _tmats[key] = m; return m
OUTLINE = bpy.data.materials.new('outline'); OUTLINE.use_nodes = True
_on = OUTLINE.node_tree; [_on.nodes.remove(n) for n in list(_on.nodes) if n.type != 'OUTPUT_MATERIAL']
_oe = _on.nodes.new('ShaderNodeEmission'); _oe.inputs['Color'].default_value = (0.01, 0.01, 0.012, 1)
_og = _on.nodes.new('ShaderNodeNewGeometry'); _ot = _on.nodes.new('ShaderNodeBsdfTransparent'); _om = _on.nodes.new('ShaderNodeMixShader')
_on.links.new(_og.outputs['Backfacing'], _om.inputs[0]); _on.links.new(_oe.outputs[0], _om.inputs[1]); _on.links.new(_ot.outputs[0], _om.inputs[2])
_on.links.new(_om.outputs[0], [n for n in _on.nodes if n.type == 'OUTPUT_MATERIAL'][0].inputs['Surface'])
OUTLINE.use_backface_culling = True; OUTLINE.diffuse_color = (0.01, 0.01, 0.01, 1)
NOLINE = set()
def outline(o, th):
    if o.type != 'MESH' or o.name in NOLINE: return
    if not any(ms.material is OUTLINE for ms in o.material_slots):
        o.data.materials.append(OUTLINE) if o.material_slots and o.material_slots[0].link == 'DATA' else None
        if not any(ms.material is OUTLINE for ms in o.material_slots):
            o.data.materials.append(None) if len(o.data.materials) < 2 else None
            if len(o.data.materials) >= 2: o.material_slots[1].link = 'OBJECT'; o.material_slots[1].material = OUTLINE
    md = o.modifiers.new('ol', 'SOLIDIFY'); md.thickness = th; md.offset = 1.0; md.use_flip_normals = True
    md.use_rim = False; md.material_offset = 1; md.use_even_offset = True
def flat(color, emit=1.0): return mat(color, emit=emit)

# ================================================================== camera + POV arms (bare hands, tunic sleeves) + staff + carried lamb
bpy.ops.object.camera_add(location=(0, 0, 0)); CAM = bpy.context.object; S.camera = CAM
CAM.data.lens = 22; CAM.data.clip_start = 0.03; CAM.data.clip_end = 9000; CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 24
def look_at(src, dst):
    d = Vector(dst) - Vector(src); return d.to_track_quat('-Z', 'Y').to_euler()
SLEEVE = '#6e5136'; CUFF = '#5b422c'; GLOVE = '#d29a6c'
ARMS = []
for side in (-1, 1):
    fa = cyl('pov_fa', 0.055, 1.0, (0, 0, 0), SLEEVE, dyn=True, static=False, verts=16)
    rib = cyl('pov_cuff', 0.061, 0.07, (0, 0, 0), CUFF, dyn=True, static=False, verts=16)
    fist = sphere('pov_fist', (0.052, 0.064, 0.05), (0, 0, 0), GLOVE, dyn=True, seg=14, ring=8)
    knk = box('pov_knuckle', (0.088, 0.032, 0.052), (0, 0, 0), GLOVE, dyn=True, static=False, bevel=0.012)
    ARMS.append(dict(fa=fa, cuff=rib, fist=fist, knk=knk, side=side))
def place_arm(a, P, E, up=(0, 0, 1)):
    P = Vector(P); E = Vector(E); d = P - E; Ln = d.length; q = d.to_track_quat('Z', 'Y')
    a['fa'].location = (P + E) / 2; a['fa'].rotation_euler = q.to_euler(); a['fa'].scale = (0.055, 0.055, Ln)
    a['cuff'].location = P - d.normalized() * 0.04; a['cuff'].rotation_euler = q.to_euler()
    f = P + d.normalized() * 0.06; a['fist'].location = f; a['fist'].rotation_euler = q.to_euler()
    a['knk'].location = f + d.normalized() * 0.035 + Vector((0, 0, 0.012)); a['knk'].rotation_euler = q.to_euler()
def cam_local(p):
    return CAM.matrix_world @ Vector(p)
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

# ================================================================== lights, domes, people + animal kits
def point(name, loc, color, energy, radius=0.1):
    bpy.ops.object.light_add(type='POINT', location=loc); l = bpy.context.object; l.name = name
    l.data.color = tuple(lin(color)); l.data.energy = energy; l.data.shadow_soft_size = radius; return l
def area(name, loc, color, energy, size=2.0, rot=(0, 0, 0)):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object; l.name = name; l.rotation_euler = rot
    l.data.color = tuple(lin(color)); l.data.energy = energy; l.data.size = size; return l
SETX = {'ROAD': 0.0, 'TOWN': 12000.0, 'FIELD': 24000.0}
def dome(cx, img, strength=1.0, z0=0.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=5200, location=(cx, 0, z0)); o = bpy.context.object
    m = bpy.data.materials.new('dome' + img + str(int(cx))); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    tc = N.new('ShaderNodeTexCoord'); env = N.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(HERE, 'tex', img))
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength
    Lk.new(tc.outputs['Object'], env.inputs['Vector']); Lk.new(env.outputs['Color'], em.inputs['Color'])
    Lk.new(em.outputs[0], [n for n in N if n.type == 'OUTPUT_MATERIAL'][0].inputs['Surface'])
    o.data.materials.append(m); o.name = 'dome' + img[:6]; NOLINE.add(o.name); return o
DOME_ROAD = dome(SETX['ROAD'], 'ch_sky_day.png')
DOME_TOWN = dome(SETX['TOWN'], 'ch_sky_day.png')
DOME_DUSK = dome(SETX['FIELD'], 'ch_sky_sunset.png')
DOME_NIGHT = dome(SETX['FIELD'], 'ch_sky_night.png')
W0.use_nodes = True
try:
    _bg = W0.node_tree.nodes['Background']; _bg.inputs[1].default_value = 0.25
except Exception: _bg = None
for o in list(bpy.data.objects):
    if o.type == 'LIGHT' and o.data.type == 'SUN': SUN = o; break
else:
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 50)); SUN = bpy.context.object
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
def roman(name, skin, who=None):
    P = Person(name, skin=skin, top='#a33327', legs='#6e2a20', shoes='#2e2015', hair='#1a1410', hairstyle='bald', tunic=True, belt='#3a2c1c')
    if who: P.who = who
    sphere(name + 'helm', (0.185, 0.20, 0.15), (0, 0, 0.13), '#9aa0a6', P.head, seg=16, ring=8, metal=0.55, rough=0.35)
    box(name + 'crest', (0.03, 0.24, 0.09), (0, 0, 0.26), '#a33327', P.head)
    box(name + 'cuir', (0.43, 0.27, 0.30), (0, 0, 0.40), '#8f959c', P.torso, bevel=0.02, metal=0.5, rough=0.4)
    box(name + 'shield', (0.34, 0.06, 0.85), (0, 0, -0.1), '#8a3324', P.fore[0], rot=(0.2, 0, 0), bevel=0.02)
    g = empty(name + 'spear', (0, -0.02, -0.3), P.hand)
    cyl('spearsh', 0.016, 2.1, (0, 0, 0.3), '#6e5136', g, static=False, verts=8)
    cone = cyl('speartip', 0.03, 0.22, (0, 0, 1.42), '#b9bfc6', g, static=False, verts=8, metal=0.6, rough=0.3)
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
def olive(cx, cy, s=1.0):
    cyl('trunk', 0.14 * s, 1.6 * s, (cx, cy, 0.8 * s), '#5d4a33', verts=10)
    sphere('canopy', (1.5 * s, 1.5 * s, 1.0 * s), (cx, cy, 2.2 * s), '#4a5a38', seg=14, ring=10)
    sphere('canopy', (1.1 * s, 1.1 * s, 0.8 * s), (cx + 0.9 * s, cy + 0.4 * s, 1.9 * s), '#54643e', seg=12, ring=8)

# ================================================================== SET A: the road to Bethlehem (morning)
RX = SETX['ROAD']
box('rground', (150, 190, 0.1), (RX, 0, -0.05), '#a8906a', img='nt_field.png', tile=0.05)
box('rroad', (4.4, 190, 0.06), (RX, 0, 0.0), '#bfa87e', img='nt_dirt.png', tile=0.08)
for wx in (-3.4, 3.4):
    for wy in range(-60, 61, 8):
        box('rwall', (0.5, 7.4, 0.55), (RX + wx, wy, 0.27), '#c9bb9c', img='nt_stone.png', tile=0.16)
for tx, ty, ts in ((-9, 20, 1.1), (8, 8, 0.9), (-8, -18, 1.2), (10, -30, 1.0), (-11, -44, 1.1), (9, 34, 1.0), (-9, 52, 0.9)):
    olive(RX + tx, ty, ts)
for bx, by in ((-6, 30), (6.5, -8), (-5.5, -38), (7, 22)):
    sphere('rock', (0.5, 0.4, 0.35), (RX + bx, by, 0.1), '#9a8a70', seg=10, ring=6)
# the checkpoint: posts, crossbar, tent, soldiers
for sx in (-1, 1):
    cyl('chkpost', 0.09, 3.0, (RX + sx * 2.9, -4, 1.5), '#6e5136', verts=10)
box('chkbar', (6.2, 0.14, 0.14), (RX, -4, 2.9), '#6e5136')
box('chktent', (3.4, 3.0, 2.2), (RX + 6.5, -7, 1.1), '#7d7264', img='nt_cloth.png', tile=0.3)
box('chktenttop', (3.8, 3.4, 0.18), (RX + 6.5, -7, 2.35), '#6b6055')
CART = empty('cart', (RX - 5.5, 6, 0))
box('cartbed', (1.5, 2.6, 0.18), (0, 0, 0.95), '#7a5c38', CART, static=False, bevel=0.03)
for sx in (-1, 1):
    cyl('cartwheel', 0.62, 0.08, (sx * 0.82, 0.2, 0.62), '#5d4630', CART, rot=(0, math.pi / 2, 0), static=False, verts=18)
    cyl('cartshaft', 0.035, 2.2, (sx * 0.4, -2.2, 0.85), '#6e5136', CART, rot=(1.25, 0, 0), static=False, verts=8)
for i, (gx, gy) in enumerate(((-0.4, -0.6), (0.5, 0.5), (0.1, 1.1))):
    sphere('cartload', (0.42, 0.42, 0.36), (gx, gy, 1.25), '#a08c5e', CART, seg=10, ring=8)
CARTDONK = make_donkey('cartdonk'); CARTDONK.location = (RX - 5.5, 2.2, 0); CARTDONK.rotation_euler = (0, 0, math.pi)
SOLD1 = roman('sold1', SKINS[1], who='ROMAN'); SOLD2 = roman('sold2', SKINS[3])
ROAD_CREW = []
for i, (px, py, ry, fem, kid) in enumerate(((-2.2, 10, math.pi, False, False), (2.4, 2, math.pi, True, False), (-2.6, -14, math.pi, False, False),
                                            (2.2, -22, math.pi, True, False), (-2.4, -34, math.pi, False, False), (2.6, -46, math.pi, False, False),
                                            (-2.0, 22, math.pi, False, True), (2.8, 14, math.pi, True, False))):
    ROAD_CREW.append((villager('rd%d' % i, SKINS[(i + 2) % 7], TCOLS[i % 6], h=0.72 if kid else 0.97 + 0.02 * i, female=fem, kid=kid,
                               beard='#3a2a1c' if (not fem and not kid and i % 2 == 0) else None, stola=fem), RX + px, py, ry))
MICAH_R = shepherd('micahr', '#c99872', '#6b543a', who='MICAH', h=0.99, beard='#8a8378')
TOBI_R = villager('tobir', '#eec39e', '#7d6a4a', who='TOBI', h=0.66, kid=True)
point('roadsun', (RX - 8, -20, 14), '#fff2d8', 4000, 4)
area('roadfill', (RX + 4, 10, 10), '#ffe9c4', 1500, 8, rot=(0.6, 0, 0))

# ================================================================== SET B: Bethlehem street (the census crush)
TX = SETX['TOWN']
box('tground', (120, 150, 0.1), (TX, 0, -0.05), '#b3a184', img='nt_dirt.png', tile=0.06)
box('tstreet', (5.6, 150, 0.06), (TX, 0, 0.0), '#c2ab84', img='nt_dirt.png', tile=0.08)
def house(cx, cy, w, d, h, col, img='nt_stone.png', awn=False):
    box('house', (w, d, h), (cx, cy, h / 2), col, img=img, tile=0.13)
    box('roof', (w + 0.5, d + 0.5, 0.22), (cx, cy, h + 0.1), '#8a7358')
    box('door', (0.95, 0.14, 2.05), (cx, cy - d / 2 - 0.02 if cy > 0 else cy + d / 2 + 0.02, 1.02), '#4c3822', img='nt_wood.png', tile=0.2)
    if awn:
        box('awn', (2.6, 1.3, 0.07), (cx, cy + (-3.4 if cy > 0 else 3.4) * 0.32, 2.6), '#b8a888', img='nt_cloth.png', tile=0.25, rot=(0.35 if cy > 0 else -0.35, 0, 0))
for i, (hx, hy, hw, hd, hh) in enumerate(((-7.5, 14, 8, 7, 4.6), (7.5, 10, 8, 7, 5.2), (-8, -2, 9, 8, 5.6), (8, -8, 9, 8, 4.8),
                                          (-7.5, -20, 8, 7, 5.0), (7.5, -26, 8, 7, 5.8), (-8.5, 30, 9, 8, 4.4), (8.5, 26, 9, 8, 5.0))):
    house(TX + hx, hy, hw, hd, hh, '#c9b995', awn=(i % 3 == 0))
for wx, wy in ((-3.9, 14), (3.9, 10), (-4.4, -2), (4.4, -8)):
    box('win', (0.9, 0.1, 0.8), (TX + wx, wy, 3.1), '#3a2c1c')
# the inn: gate into a courtyard at x -8..-14, street side
box('innmain', (10, 9, 6.4), (TX - 10, 6, 3.2), '#c9b995', img='nt_stone.png', tile=0.13)
box('innroof', (10.6, 9.6, 0.24), (TX - 10, 6, 6.55), '#8a7358')
box('inngatepost', (0.35, 0.35, 3.1), (TX - 5.2, 1.2, 1.55), '#6e5136')
box('inngatepost', (0.35, 0.35, 3.1), (TX - 5.2, 10.8, 1.55), '#6e5136')
box('inngate', (0.1, 4.4, 2.6), (TX - 5.2, 8.4, 1.3), '#5d4630', img='nt_wood.png', tile=0.2, rot=(0, 0.7, 0))
box('inncourt', (9.4, 11.4, 0.08), (TX - 10.2, 6, 0.02), '#bfa87e', img='nt_dirt.png', tile=0.08)
for i, (fx, fy) in enumerate(((-12, 2.5), (-9, 9.5), (-13, 8), (-8.5, 3.5))):
    box('blanket', (1.9, 1.2, 0.07), (TX + fx, fy, 0.08), '#a89a80', img='nt_cloth.png', tile=0.3)
COURT_CREW = []
for i, (px, py, fem) in enumerate(((-12, 2.5, True), (-9, 9.5, False), (-13, 8, True))):
    COURT_CREW.append(villager('ct%d' % i, SKINS[(i + 1) % 7], TCOLS[(i + 2) % 6], h=0.97, female=fem, stola=fem))
INNK = villager('innk', '#d9a878', '#7d4a2e', who='INNKEEPER', h=1.0, beard='#2e2015')
box('innstep', (2.2, 1.1, 0.28), (TX - 5.0, -0.5, 0.14), '#b3a184', img='nt_stone.png', tile=0.16)
TOWN_CREW = []
for i, (px, py, ry, fem) in enumerate(((-1.8, 8, 2.8, False), (1.9, 4, -0.4, True), (-2.0, -6, 0.5, False), (2.1, -12, 2.9, True),
                                       (-1.6, -16, -2.8, False), (1.7, 18, 0.2, False), (-2.2, 24, 3.0, True), (2.3, -24, -0.2, False))):
    TOWN_CREW.append((villager('tw%d' % i, SKINS[(i + 3) % 7], TCOLS[(i + 1) % 6], h=0.96 + 0.02 * i, female=fem, stola=fem,
                               beard='#3a2a1c' if (not fem and i % 2) else None), TX + px, py, ry))
MICAH_T = shepherd('micaht', '#c99872', '#6b543a', who='MICAH', h=0.99, beard='#8a8378')
TOBI_T = villager('tobit', '#eec39e', '#7d6a4a', who='TOBI', h=0.66, kid=True)
JOSEPH_T = villager('josepht', '#d9a878', '#5d5148', who=None, h=1.0, beard='#241a10')
staff_in_hand(JOSEPH_T)
MARY_T = Person('maryt', skin='#eec39e', top='#4a5a78', legs='#4a5a78', shoes='#3a2a1a', hair='#2a1a10', hairstyle='bun',
                h=0.96, female=True, stola=True, palla='#7a8898')
DONK_T = make_donkey('donkt')
point('townsun', (TX - 6, -14, 15), '#fff2d8', 4200, 4)
area('townfill', (TX + 5, 6, 10), '#ffe9c4', 1500, 8, rot=(0.6, 0, 0))

# ================================================================== SET C: the fields (dusk -> night)
FX = SETX['FIELD']
box('fground', (190, 170, 0.1), (FX, 0, -0.05), '#a8906a', img='nt_field.png', tile=0.05)
for i in range(7):   # the pen: low stone ring with a gate gap on the town side
    a0 = i * (2 * math.pi / 8)
    if i == 3: continue
    box('penwall', (3.4, 0.45, 0.6), (FX + math.cos(a0) * 7.5, math.sin(a0) * 7.5 - 14, 0.3), '#c9bb9c', img='nt_stone.png', tile=0.16, rot=(0, 0, -a0 + math.pi / 2))
FLOCK = []
for i, (sx, sy, ss_) in enumerate(((-3, -12, 1.0), (2, -16, 0.95), (5, -11, 1.05), (-6, -17, 0.9), (0, -20, 1.0), (-2, -9, 0.92), (7, -18, 0.98), (-8, -13, 1.02), (4, -22, 0.94))):
    sh = make_sheep('sheep%d' % i, ss_); sh.location = (FX + sx, sy, 0); sh.rotation_euler = (0, 0, R.uniform(0, 6.28)); FLOCK.append(sh)
LAMB_F = make_sheep('lambf', 0.42, '#f2ecdc'); LAMB_F.location = (FX + 1.5, -10.5, 0); LAMB_F.rotation_euler = (0, 0, 2.4)
for tx, ty, ts in ((-14, 4, 1.2), (13, -6, 1.0), (-16, -24, 1.1), (15, -30, 0.95), (-10, -38, 1.15)):
    olive(FX + tx, ty, ts)
for bx, by in ((-5, 16), (8, 20), (-12, -2), (11, 8)):
    sphere('frock', (0.7, 0.55, 0.45), (FX + bx, by, 0.12), '#9a8a70', seg=10, ring=6)
# distant Bethlehem on its hill, toward -Y
box('hill', (90, 40, 6), (FX, -95, -3.2), '#8a7a5c', img='nt_field.png', tile=0.05)
for i, (hx, hy, hw, hh) in enumerate(((-16, -88, 7, 5), (-6, -92, 8, 6), (4, -89, 7, 5.5), (13, -93, 8, 6.5), (-24, -93, 6, 4.5), (22, -90, 6, 5), (0, -97, 9, 7))):
    box('dtown', (hw, 6, hh), (FX + hx, hy, 3 + hh / 2), '#6e6250')
    box('dwin', (0.5, 0.1, 0.4), (FX + hx - 1.5, hy - 3.05, 3 + hh * 0.5), '#ffca7a', flat=True, emit=1.6)
    box('dwin', (0.5, 0.1, 0.4), (FX + hx + 1.6, hy - 3.05, 3 + hh * 0.35), '#ffca7a', flat=True, emit=1.6)
STAR = sphere('star', (1.5, 1.5, 1.5), (FX - 6, -150, 62), '#ffffff', dyn=True, seg=12, ring=8, emit=2.6)
STARHALO = sphere('starhalo', (4.2, 4.2, 4.2), (FX - 6, -150, 62), '#fff6d8', dyn=True, seg=12, ring=8, emit=0.5)
GLOW = sphere('glow', (16, 10, 7), (FX - 4, -120, 26), '#ffe9b8', dyn=True, seg=14, ring=10, emit=0.0)
# the camp: fire ring, bedrolls, water jar
for i in range(6):
    a0 = i * (2 * math.pi / 6)
    sphere('firestone', (0.16, 0.14, 0.12), (FX + 2.5 + math.cos(a0) * 0.55, 6 + math.sin(a0) * 0.55, 0.08), '#7d7264', seg=8, ring=6)
EMBER = box('ember', (0.5, 0.5, 0.12), (FX + 2.5, 6, 0.10), '#ff8a3c', dyn=True, flat=True, emit=1.8)
for i, (rx, ry) in enumerate(((4.6, 7.5), (0.6, 8.2))):
    box('bedroll', (0.8, 2.0, 0.14), (FX + rx, ry, 0.07), '#8a7358', img='nt_cloth.png', tile=0.3, rot=(0, 0, 0.4 * i))
cyl('jar', 0.22, 0.55, (FX + 1.2, 4.6, 0.27), '#9a6a48', verts=12)
MICAH_F = shepherd('micahf', '#c99872', '#6b543a', who='MICAH', h=0.99, beard='#8a8378')
TOBI_F = villager('tobif', '#eec39e', '#7d6a4a', who='TOBI', h=0.66, kid=True)
FIREL = point('firel', (FX + 2.5, 6, 1.2), '#ff9a4c', 60, 0.5)
MOONL = point('moonl', (FX - 20, -30, 26), '#b9c8e8', 2600, 6)
area('fieldfill', (FX + 3, -6, 12), '#ffe9c4', 900, 9, rot=(0.6, 0, 0))

finalize_batches()
DYNSCALE = set(o.name for o in [STAR, STARHALO, GLOW, EMBER, LAMBPOV] + [a['fa'] for a in ARMS])
for o in list(bpy.data.objects):
    if o.type != 'MESH' or o.name.startswith('batch_') or o.name.startswith('dome') or o.name in DYNSCALE: continue
    if any(k in o.name for k in ('eyew', 'iris', 'mouth', 'jaw', 'lip')): NOLINE.add(o.name)
    if any(k in o.name for k in ('eyew', 'iris', 'mouth')): continue
    sc = Vector(o.scale)
    if (sc - Vector((1, 1, 1))).length < 1e-6: continue
    o.data = o.data.copy(); o.data.transform(Matrix.Diagonal((sc.x, sc.y, sc.z, 1.0))); o.scale = (1, 1, 1)
    for md in o.modifiers:
        if md.type == 'BEVEL': md.width *= (sc.x + sc.y + sc.z) / 3
for o in list(bpy.data.objects):
    if o.type == 'MESH' and 'jaw' in o.name:
        o.hide_render = True; o.hide_viewport = True; o.scale = (0.001, 0.001, 0.001)
for o in list(bpy.data.objects):
    if o.type != 'MESH' or o.name in NOLINE or o.name in DYNSCALE or o.name.startswith('dome') or o.name.startswith('pov_'): continue
    outline(o, 0.022 if o.name.startswith('batch_') else 0.009)
for a in ARMS:
    for k_ in ('cuff', 'fist', 'knk'): outline(a[k_], 0.004)
    outline(a['fa'], 0.004 / 0.055)
for o in list(STAFF.children_recursive): outline(o, 0.004)
for o in list(LAMBPOV.children_recursive): outline(o, 0.004)
CHARS = [MICAH_R, TOBI_R, SOLD1, SOLD2] + [c for c, *_ in ROAD_CREW] + [MICAH_T, TOBI_T, INNK, JOSEPH_T, MARY_T] + [c for c, *_ in TOWN_CREW] + COURT_CREW + [MICAH_F, TOBI_F]
SETCHARS = {'S1': [MICAH_R, TOBI_R, SOLD1, SOLD2] + [c for c, *_ in ROAD_CREW], 'S2': [MICAH_T, TOBI_T, INNK, JOSEPH_T, MARY_T] + [c for c, *_ in TOWN_CREW] + COURT_CREW,
            'S3': [MICAH_F, TOBI_F], 'S4': [MICAH_F, TOBI_F]}

# ================================================================== animation
def hide(objs, h):
    for o in objs:
        o.hide_render = h; o.hide_viewport = h
def sched(t, keys, ease=0.3):
    v = keys[0][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if t >= tb: v = vb
        elif t >= ta: v = L(va, vb, ss(tb - ease, tb, t)) if tb - ta > ease else L(va, vb, ss(ta, tb, t)); break
    return v
def vsched(t, keys):
    if t <= keys[0][0]: return keys[0][1]
    if t >= keys[-1][0]: return keys[-1][1]
    a, b, x, y = keys[0][0], keys[-1][0], keys[0][1], keys[-1][1]
    for i in range(len(keys) - 1):
        if keys[i][0] <= t <= keys[i + 1][0]:
            a, b, x, y = keys[i][0], keys[i + 1][0], keys[i][1], keys[i + 1][1]; break
    if b <= a: return x
    u = (t - a) / (b - a); u = u * u * (3 - 2 * u); return x + (y - x) * u
def _angblend(a, b, w):
    d = (b - a + math.pi) % (2 * math.pi) - math.pi; return a + d * w
def mover(P, t, keys, face_idle, z=0.0, **kw):
    x, y = spath(keys, t); x1, y1 = spath(keys, t + 0.06); x0, y0 = spath(keys, t - 0.06)
    vx, vy = (x1 - x0) / 0.12, (y1 - y0) / 0.12; spd = math.hypot(vx, vy)
    w = ss(0.08, 0.3, spd); fdir = yaw_to(vx, vy) if spd > 1e-4 else face_idle
    face = _angblend(face_idle, fdir, w)
    mode = kw.pop('mode', 'walk' if spd > 0.12 else 'idle')
    P.pose(t, x, y, face, mode=mode, speed=max(0.6, min(1.6, spd / 1.1)), z=z, **kw)
def animate(t):
    sh = shot_of(t) or 'S1'
    for c in CHARS: hide([c.root] + list(c.root.children_recursive), c not in SETCHARS.get(sh, []))
    hide([CART] + list(CART.children_recursive), sh != 'S1')
    hide([CARTDONK] + list(CARTDONK.children_recursive), sh != 'S1')
    hide([DONK_T] + list(DONK_T.children_recursive), sh != 'S2')
    hide([DOME_DUSK], sh != 'S3'); hide([DOME_NIGHT], sh != 'S4')
    hide([DOME_ROAD], sh != 'S1'); hide([DOME_TOWN], sh != 'S2')
    for s_ in FLOCK + [LAMB_F]: hide([s_] + list(s_.children_recursive), sh not in ('S3', 'S4'))
    SUN.data.energy = 2.6 if sh in ('S1', 'S2') else (1.1 if sh == 'S3' else 0.0)
    if _bg: _bg.inputs[1].default_value = 0.9 if sh in ('S1', 'S2') else (0.4 if sh == 'S3' else 0.06)
    FIREL.data.energy = 60 if sh == 'S4' else 0
    glowm = GLOW.data.materials[0] if GLOW.data.materials else None
    if sh == 'S1':
        for P, px, py, ry in ROAD_CREW:
            mover(P, t, [(0, px, py + 26), (17, px, py)], math.pi)
        mover(MICAH_R, t, [(0, RX - 1.5, 17), (17, RX - 1.5, -9)], math.pi, point=sched(t, [(9.8, 0.0), (10.3, 0.9), (12.6, 0.9), (13.1, 0.0)]))
        mover(TOBI_R, t, [(0, RX + 1.9, 19.5), (17, RX + 1.9, -6.5)], math.pi)
        SOLD1.pose(t, RX + 2.3, -3.2, -2.2, mode='idle', speed=0.24)
        SOLD2.pose(t, RX - 2.4, -5.2, 2.4, mode='idle', speed=0.24)
        CART.rotation_euler = (0, 0, 0)
    if sh == 'S2':
        for P, px, py, ry in TOWN_CREW:
            P.pose(t, px, py, ry + 0.12 * math.sin(t * 0.5 + px), mode='idle', speed=0.25,
                   point=sched(t, [(20.0, 0.0), (20.4, 0.85), (21.6, 0.85), (22.0, 0.0)]) if P.name == 'tw0' else 0.0)
        for i, P in enumerate(COURT_CREW):
            P.pose(t, TX - 12 + i * 2.2, 2.5 + (i % 2) * 7.0, 1.2 - i * 0.5, sit=True, z=0.06, mode='idle', speed=0.2)
        INNK.pose(t, TX - 4.6, -0.6, 2.2, mode='idle', speed=0.27, point=sched(t, [(24.4, 0.0), (24.8, 0.95), (26.4, 0.95), (26.8, 0.0)]),
                  shrug=sched(t, [(31.8, 0.0), (32.3, 0.85), (35.2, 0.85), (35.7, 0.0)]))
        mover(MICAH_T, t, [(17, TX - 1.6, 11), (26, TX - 1.7, 3.5), (39, TX - 1.7, 3.5)], -2.6)
        mover(TOBI_T, t, [(17, TX + 1.8, 13), (26, TX + 1.6, 5.5), (39, TX + 1.6, 5.5)], -2.8)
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
def handheld(t, amp=1.0):
    amp *= 2.4
    return Vector((0.008 * math.sin(t * 1.9) + 0.004 * math.sin(t * 4.3) + 0.002 * math.sin(t * 9.1), 0.006 * math.sin(t * 1.4 + 1), 0.007 * math.sin(t * 2.6 + 2) + 0.004 * abs(math.sin(t * 3.4)))) * amp
def shakev(t, t0, dur, amp):
    if not (t0 <= t < t0 + dur): return Vector((0, 0, 0))
    e = (t - t0) / dur; a = amp * (1 - e) ** 2
    return Vector((a * math.sin(t * 61), a * 0.8 * math.sin(t * 47 + 1), a * 0.6 * math.sin(t * 53 + 2)))
def head_of(P): return P.head.matrix_world.translation.copy() + Vector((0, 0, -0.03))
def set_cam(t):
    sh = shot_of(t) or 'S1'; bpy.context.view_layer.update()
    lamb = False; smode = 'walk'
    if sh == 'S1':
        u = t / 17.0
        loc = Vector((RX + 0.7, 16 - u * 25, 1.62 + abs(math.sin(t * 4.6)) * 0.035)) + handheld(t, 0.8)
        ahead = Vector((RX + 0.2, -14, 1.4))
        lk = ahead.lerp(head_of(MICAH_R), sched(t, [(1.2, 0.0), (1.8, 1.0), (5.6, 1.0), (6.2, 0.0), (9.4, 0.0), (10.0, 1.0), (12.8, 1.0), (13.4, 0.0)], 0.25))
        lk = lk.lerp(Vector((RX + 2.3, -3.2, 1.5)), sched(t, [(13.0, 0.0), (13.6, 0.75), (15.2, 0.75), (15.8, 0.0)], 0.25))
        fists = [('c', (-0.13, -0.52, -0.52)), ('c', (0.15, -0.42, -0.34))]
    elif sh == 'S2':
        u = (t - 17) / 22.0
        loc = Vector((TX + 0.2 - u * 1.2, 11.5 - u * 13.5, 1.62 + abs(math.sin(t * 4.4)) * 0.03 * (1 - u))) + handheld(t, 0.8)
        street = Vector((TX + 0.4, -16, 1.3))
        lk = street.lerp(head_of(TOBI_T), sched(t, [(18.0, 0.0), (18.6, 0.8), (20.2, 0.8), (20.8, 0.0)], 0.25))
        lk = lk.lerp(head_of(INNK), sched(t, [(23.6, 0.0), (24.2, 1.0), (35.6, 1.0), (36.2, 0.0)], 0.3))
        lk = lk.lerp(Vector((TX + 1.7, -4, 1.45)), sched(t, [(26.6, 0.0), (27.4, 0.55), (30.6, 0.55), (31.4, 0.0)], 0.3))
        fists = [('c', (-0.13, -0.52, -0.52)), ('c', (0.15, -0.42, -0.34))]
    elif sh == 'S3':
        u = (t - 39) / 12.0
        loc = Vector((FX + 0.4, 9 - u * 13, 1.60 + abs(math.sin(t * 4.5)) * 0.033)) + handheld(t, 0.85)
        town = Vector((FX - 2, -60, 4))
        lk = town.lerp(head_of(MICAH_F), sched(t, [(43.8, 0.0), (44.4, 1.0), (48.0, 1.0), (48.6, 0.0)], 0.3))
        lk = lk.lerp(Vector((FX + 1.5, -10.5, 0.35)), sched(t, [(48.8, 0.0), (49.4, 1.0), (50.6, 1.0), (51.0, 0.0)], 0.25))
        fists = [('c', (-0.13, -0.52, -0.52)), ('c', (0.15, -0.42, -0.34))]
        lamb = t >= 49.6; smode = 'carry' if lamb else 'walk'
    else:  # S4: the night watch by the fire
        loc = Vector((FX + 1.1, 3.4, 1.18 + 0.01 * math.sin(t * 1.6))) + handheld(t, 0.5)
        fire = Vector((FX + 2.5, 6, 0.3)); star = Vector((FX - 6, -150, 62)); town = Vector((FX - 2, -80, 5))
        lk = fire.lerp(head_of(TOBI_F), sched(t, [(52.6, 0.0), (53.2, 1.0), (56.6, 1.0), (57.2, 0.0)], 0.3))
        lk = lk.lerp(star, sched(t, [(53.8, 0.0), (54.6, 0.85), (56.2, 0.85), (57.0, 0.0), (58.6, 0.0), (59.4, 1.0)], 0.35))
        lk = lk.lerp(town, sched(t, [(59.8, 0.0), (60.6, 0.8)], 0.3))
        fists = [('c', (-0.30, -0.42, -0.62)), ('c', (0.30, -0.42, -0.62))]
        lamb = True; smode = 'none'
    CAM.location = loc; e = look_at(loc, lk)
    e.x += 0.022 * math.sin(t * 1.1) + 0.011 * math.sin(t * 2.7 + 1); e.z += 0.03 * math.sin(t * 0.8 + 1) + 0.014 * math.sin(t * 2.3)
    CAM.rotation_euler = e
    bpy.context.view_layer.update()
    for a, (mode, p) in zip(ARMS, fists):
        P = p if mode == 'v' else (Vector(p) if mode == 'w' else cam_local(p))
        E = cam_local((a['side'] * 0.34, -0.62, -0.05))
        place_arm(a, P, E)
    staff_pose(smode)
    lamb_pose(lamb, t)
    return loc

# ================================================================== collision check (kit)
_BVH = None
def bvh():
    global _BVH
    if _BVH is None:
        dg = bpy.context.evaluated_depsgraph_get(); verts = []; polys = []
        for o in STATIC:
            if o.type != 'MESH' or o.hide_render or o.name.startswith('dome'): continue
            me = o.data; mw = o.matrix_world; off = len(verts)
            verts += [mw @ vv.co for vv in me.vertices]; polys += [[off + i for i in p.vertices] for p in me.polygons]
        _BVH = BVHTree.FromPolygons(verts, polys)
    return _BVH
def check(frames):
    bad = []; prev = None; prevshot = None
    for f in frames:
        v = f / FPS; NOWV[0] = v; sh = shot_of(v)
        if not sh: prev = None; continue
        animate(v); p = set_cam(v); bpy.context.view_layer.update()
        p = CAM.matrix_world.translation.copy(); tr = bvh()
        hit = tr.find_nearest(p)
        if hit[0] is not None and hit[3] < 0.15: bad.append((f, sh, 'near', round(hit[3], 3)))
        if prev is not None and prevshot == sh:
            d = p - prev
            if d.length > 1e-4:
                h = tr.ray_cast(prev, d.normalized(), d.length)
                if h[0] is not None: bad.append((f, sh, 'cross', round(h[3], 3)))
        for per in SETCHARS.get(sh, []):
            for part in (per.head, per.torso, per.hip):
                hw = part.matrix_world.translation
                if (hw - p).length < 0.32: bad.append((f, sh, 'body:' + per.name, round((hw - p).length, 2)))
        prev = p.copy(); prevshot = sh
    return bad

# ================================================================== main (kit)
if __name__ == '__main__' and not os.environ.get('NORUN'):
    out = ARGS[0] if ARGS else '/tmp/fnat1/'
    a = int(ARGS[1]) if len(ARGS) > 1 else 0; b = int(ARGS[2]) if len(ARGS) > 2 else int(62.0 * FPS)
    step = int(ARGS[3]) if len(ARGS) > 3 else 1
    os.makedirs(out, exist_ok=True)
    if os.environ.get('MP4'):
        _last = [0.0]
        def _h(scene, *args):
            v = scene.frame_current / FPS; NOWV[0] = v
            if not shot_of(v): v = _last[0]
            animate(v); set_cam(v); _last[0] = v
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
        frames = [int(round(float(x) * FPS)) for x in os.environ['STILLS'].split(',')]
    else:
        frames = [f for f in range(a, b, step) if shot_of(f / FPS)]
    if os.environ.get('CHECK'):
        bad = check(frames)
        print('COLLISION_CHECK', len(frames), 'frames', len(bad), 'problems')
        import collections
        print('BYKIND', collections.Counter((x[1], x[2].split(':')[0]) for x in bad))
        for x in bad[:120]: print('BAD', x)
        sys.exit(0)
    import time
    for f in frames:
        fp = os.path.join(out, 'f_%05d.png' % f)
        if os.path.exists(fp): continue
        t0 = time.time(); v = f / FPS; NOWV[0] = v
        animate(v); set_cam(v)
        S.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        print('FRAME', f, round(time.time() - t0, 2), flush=True)
