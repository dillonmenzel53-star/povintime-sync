"""POV The First Christmas — Part 3 FINALE (The Manger: inside the stable, the gift of the lamb, dawn, telling the town, sunrise over the fields).
Fictional composite shepherds: YOU (Eli, POV), MICAH (old shepherd), TOBI (the boy). Mary and Joseph are seen once, from a distance, in silence.
Usage: blender -b --factory-startup -P snat1.py -- OUTDIR START END [STEP]
  env ENGINE=EEVEE|WORKBENCH, RES=1080x1920, SAMPLES, CHECK=1 (camera collision check), MP4=name (video), STILLS=t1,t2,.. (seconds)
Look: cel/toon shading (Shader-to-RGB ramp) + inverted-hull black outlines, first-person camera, bare hands + shepherd's staff.
Timeline is in output seconds (no warp): S1 stable interior 0-48, S2 town at dawn 48-66, S3 fields sunrise 66-82.
"""
import os
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, 'pombase.py')).read()
_src = _src.replace("LINES = json.load(open(os.path.join(HERE, 'pp%dlines.json' % PART)))", "LINES = json.load(open(os.path.join(HERE, 'pnat3lines.json')))")
_src = _src.replace("_WF = os.path.join(HERE, 'pp%dwarp.json' % PART)", "_WF = os.path.join(HERE, 'pnat3warp_none.json')")
__file__ = os.path.join(_here, 'pombase.py')
exec(_src)
HERE = _here
import bpy, math, json
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

SHOTS = [('S1', 0.0, 48.0), ('S2', 48.0, 66.0), ('S3', 66.0, 82.0)]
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
SETX = {'STABLE': 0.0, 'TOWN': 12000.0, 'FIELD': 24000.0}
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
DOME_TOWN = dome(SETX['TOWN'], 'np_sky_dawn.png')
DOME_FIELD = dome(SETX['FIELD'], 'np_sky_dawn.png')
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


# ================================================================== SET A: the stable (interior, night -> the manger)
SX = SETX['STABLE']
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
# the manger + the child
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
DONK_S = make_donkey('donks', '#7d766a'); DONK_S.location = (SX - 3.6, -6.2, 0); DONK_S.rotation_euler = (0, 0, 2.2)
SHEEP_S = make_sheep('sheeps', 0.95); SHEEP_S.location = (SX - 4.0, -0.5, 0); SHEEP_S.rotation_euler = (0, 0, -1.2)
LAMPL = point('lampl', (SX + 0.9, -6.3, 1.5), '#ffb85e', 300, 0.4)
DOORL2 = point('doorl2', (SX + 0.85, 5.5, 1.8), '#b9c8e8', 150, 0.5)
AMBL = area('ambl', (SX, -2, 3.1), '#ffe2b0', 260, 3.0, rot=(0, 0, 0))

# ================================================================== SET B: Bethlehem at dawn (telling the town)
TX = SETX['TOWN']
box('tground', (120, 150, 0.1), (TX, 0, -0.05), '#b3a184', img='nt_dirt.png', tile=0.06)
box('tstreet', (5.6, 150, 0.06), (TX, 0, 0.0), '#c2ab84', img='nt_dirt.png', tile=0.08)
def house(cx, cy, w, d, h, col):
    box('house', (w, d, h), (cx, cy, h / 2), col, img='nt_stone.png', tile=0.13)
    box('roof', (w + 0.5, d + 0.5, 0.22), (cx, cy, h + 0.1), '#8a7358')
for i, (hx, hy, hw, hd, hh) in enumerate(((-7.5, 14, 8, 7, 4.6), (7.5, 10, 8, 7, 5.2), (-8, -2, 9, 8, 5.6), (8, -8, 9, 8, 4.8), (-7.5, -20, 8, 7, 5.0), (7.5, -26, 8, 7, 5.8))):
    house(TX + hx, hy, hw, hd, hh, '#c9b995')
cyl('wellring', 0.85, 0.75, (TX - 3.6, -3, 0.37), '#c9bb9c', verts=18, img='nt_stone.png', tile=0.16)
for sx in (-1, 1):
    cyl('wellpost', 0.06, 1.9, (TX - 3.6 + sx * 0.8, -3, 0.95), '#6e5136', verts=8)
box('wellbar', (1.9, 0.1, 0.1), (TX - 3.6, -3, 1.9), '#6e5136')
cyl('bucket', 0.16, 0.3, (TX - 3.6, -3, 1.35), '#7a5c38', verts=10)
NEIGH = villager('neigh', '#e8b894', '#7d5a78', who='NEIGHBOUR', h=0.96, female=True, stola=True)
TOWNF1 = villager('townf1', SKINS[4], TCOLS[1], h=0.98, beard='#3a2a1c')
TOWNF2 = villager('townf2', SKINS[2], TCOLS[3], h=0.95, female=True, stola=True)
MICAH_T = shepherd('micaht', '#c99872', '#6b543a', who='MICAH', h=0.99, beard='#8a8378')
TOBI_T = villager('tobit', '#eec39e', '#7d6a4a', who='TOBI', h=0.66, kid=True)
point('dawnsun', (TX - 10, -30, 12), '#ffd9a8', 3800, 4)
area('dawnfill', (TX + 4, 4, 9), '#ffdfae', 1300, 8, rot=(0.6, 0, 0))

# ================================================================== SET C: the fields at sunrise
FX = SETX['FIELD']
box('fground', (190, 170, 0.1), (FX, 0, -0.05), '#a8906a', img='nt_field.png', tile=0.05)
for i in range(7):
    a0 = i * (2 * math.pi / 8)
    if i == 3: continue
    box('penwall', (3.4, 0.45, 0.6), (FX + math.cos(a0) * 7.5, math.sin(a0) * 7.5 - 14, 0.3), '#c9bb9c', img='nt_stone.png', tile=0.16, rot=(0, 0, -a0 + math.pi / 2))
FLOCK = []
for i, (sx, sy, ss_) in enumerate(((-3, -12, 1.0), (2, -16, 0.95), (5, -11, 1.05), (-6, -17, 0.9), (0, -20, 1.0), (-2, -9, 0.92), (7, -18, 0.98), (-8, -13, 1.02), (4, -22, 0.94))):
    sh = make_sheep('sheep%d' % i, ss_); sh.location = (FX + sx, sy, 0); sh.rotation_euler = (0, 0, R.uniform(0, 6.28)); FLOCK.append(sh)
for tx, ty, ts in ((-14, 4, 1.2), (13, -6, 1.0), (-16, -24, 1.1), (15, -30, 0.95)):
    olive(FX + tx, ty, ts)
box('hill', (90, 40, 6), (FX, -95, -3.2), '#8a7a5c', img='nt_field.png', tile=0.05)
for i, (hx, hy, hw, hh) in enumerate(((-16, -88, 7, 5), (-6, -92, 8, 6), (4, -89, 7, 5.5), (13, -93, 8, 6.5), (-24, -93, 6, 4.5), (22, -90, 6, 5), (0, -97, 9, 7))):
    box('dtown', (hw, 6, hh), (FX + hx, hy, 3 + hh / 2), '#7d7264')
SUNBALL = sphere('sunball', (7, 7, 7), (FX - 10, -160, 16), '#ffd9a8', dyn=True, seg=14, ring=10, emit=1.7)
for i in range(6):
    a0 = i * (2 * math.pi / 6)
    sphere('firestone', (0.16, 0.14, 0.12), (FX + 2.5 + math.cos(a0) * 0.55, 6 + math.sin(a0) * 0.55, 0.08), '#7d7264', seg=8, ring=6)
MICAH_F = shepherd('micahf', '#c99872', '#6b543a', who='MICAH', h=0.99, beard='#8a8378')
TOBI_F = villager('tobif', '#eec39e', '#7d6a4a', who='TOBI', h=0.66, kid=True)
point('risesun', (FX - 8, -40, 14), '#ffd9a8', 3600, 5)
area('risefill', (FX + 3, -6, 11), '#ffdfae', 1200, 9, rot=(0.6, 0, 0))

finalize_batches()
DYNSCALE = set(o.name for o in [FLAME, SUNBALL, LAMBPOV] + [a['fa'] for a in ARMS])
for g in (MANG, BABY, LAMBFLOOR): DYNSCALE |= set(o.name for o in g.children_recursive)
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
CHARS = [MARY_S, JOSEPH_S, NEIGH, TOWNF1, TOWNF2, MICAH_T, TOBI_T, MICAH_F, TOBI_F]
SETCHARS = {'S1': [MARY_S, JOSEPH_S], 'S2': [NEIGH, TOWNF1, TOWNF2, MICAH_T, TOBI_T], 'S3': [MICAH_F, TOBI_F]}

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
    hide([DOME_TOWN], sh != 'S2'); hide([DOME_FIELD], sh != 'S3')
    hide([MANG] + list(MANG.children_recursive), sh != 'S1')
    hide([DONK_S] + list(DONK_S.children_recursive), sh != 'S1')
    hide([SHEEP_S] + list(SHEEP_S.children_recursive), sh != 'S1')
    hide([LAMBFLOOR] + list(LAMBFLOOR.children_recursive), not (sh == 'S1' and t >= 33.0))
    for s_ in FLOCK: hide([s_] + list(s_.children_recursive), sh != 'S3')
    SUN.data.energy = 0.0 if sh == 'S1' else (1.6 if sh == 'S2' else 2.2)
    if _bg: _bg.inputs[1].default_value = 0.03 if sh == 'S1' else 0.55
    LAMPL.data.energy = 300 + 26 * math.sin(t * 11.0) if sh == 'S1' else 0
    if sh == 'S1':
        MARY_S.pose(t, SX + 0.3, -5.9, 2.75, sit=True, z=0.05, mode='idle', speed=0.16, tilt=0.30)
        JOSEPH_S.pose(t, SX + 3.3, -4.6, -2.5, mode='idle', speed=0.22,
                      point=sched(t, [(6.2, 0.0), (6.7, 0.7), (9.6, 0.7), (10.1, 0.0)]))
        DONK_S.rotation_euler = (0, 0, 2.2 + 0.05 * math.sin(t * 0.5))
    if sh == 'S2':
        NEIGH.pose(t, TX - 2.9, -3.4, 0.7, mode='idle', speed=0.24,
                   point=sched(t, [(53.0, 0.0), (53.5, 0.85), (55.2, 0.85), (55.7, 0.0)]))
        TOWNF1.pose(t, TX + 2.2, -6.5, -2.6, mode='idle', speed=0.24)
        TOWNF2.pose(t, TX - 2.2, -7.5, 2.8, mode='idle', speed=0.24)
        mover(MICAH_T, t, [(48, TX - 1.8, 9), (54, TX - 1.8, -1), (66, TX - 1.8, -9)], -0.4)
        mover(TOBI_T, t, [(48, TX + 1.8, 11), (54, TX + 1.6, 0.5), (66, TX + 1.6, -7)], -0.4,
              point=sched(t, [(56.2, 0.0), (56.7, 0.95), (58.8, 0.95), (59.3, 0.0)]))
    if sh == 'S3':
        mover(MICAH_F, t, [(66, FX - 2.4, 12), (82, FX - 2.4, -2)], -0.5,
              point=sched(t, [(74.4, 0.0), (74.9, 0.9), (78.0, 0.9), (78.5, 0.0)]))
        mover(TOBI_F, t, [(66, FX + 2.0, 14), (82, FX + 2.0, 0)], -0.5)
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
    lamb = False; smode = 'none'
    if sh == 'S1':
        u = ss(0.0, 9.0, t)
        kneelz = 1.55 - 0.53 * ss(19.5, 21.5, t) + 0.53 * ss(42.5, 44.5, t)
        px = 0.85 + (0.95 - 0.85) * u - 0.1 * ss(44.5, 48.0, t)
        py = 3.3 - 4.3 * u + 3.4 * ss(44.5, 48.0, t)
        loc = Vector((SX + px, py, kneelz + abs(math.sin(t * 4.4)) * 0.02 * (1 - ss(19.5, 21.5, t)) * u)) + handheld(t, 0.5)
        manger = Vector((SX + 1.9, -4.4, 1.0)); mary = Vector((SX + 0.3, -5.9, 0.75))
        lk = manger.lerp(head_of(JOSEPH_S), sched(t, [(5.8, 0.0), (6.4, 1.0), (10.2, 1.0), (10.8, 0.0), (36.4, 0.0), (37.0, 1.0), (40.4, 1.0), (41.0, 0.0)], 0.3))
        lk = lk.lerp(mary, sched(t, [(14.5, 0.0), (15.3, 0.8), (19.0, 0.8), (19.8, 0.0)], 0.35))
        lk = lk.lerp(Vector((SX + 0.95, -3.1, 0.25)), sched(t, [(31.5, 0.0), (32.3, 1.0), (35.8, 1.0), (36.6, 0.0)], 0.3))
        fists = [('c', (-0.13, -0.52, -0.52)), ('c', (0.15, -0.42, -0.34))]
        lamb = t < 33.0; smode = 'none'
    elif sh == 'S2':
        u = (t - 48) / 18.0
        loc = Vector((TX + 0.2, 8.5 - u * 17, 1.61 + abs(math.sin(t * 4.5)) * 0.03)) + handheld(t, 0.85)
        well = Vector((TX - 3.4, -3.2, 1.0)); ahead = Vector((TX, -20, 1.3))
        lk = ahead.lerp(well, sched(t, [(51.5, 0.0), (52.3, 1.0), (60.5, 1.0), (61.3, 0.0)], 0.35))
        lk = lk.lerp(head_of(TOBI_T), sched(t, [(56.0, 0.0), (56.6, 0.85), (59.0, 0.85), (59.6, 0.0)], 0.3))
        up = ss(52.5, 53.5, t) * (1 - ss(59.5, 60.5, t))
        fists = [('c', (-0.13 - 0.05 * up, -0.50, -0.50 + 0.16 * up)), ('c', (0.15 + 0.05 * up, -0.40, -0.32 + 0.16 * up))]
        smode = 'carry'
    else:
        u = (t - 66) / 16.0
        loc = Vector((FX + 0.5, 13 - u * 14, 1.60 + abs(math.sin(t * 4.5)) * 0.03)) + handheld(t, 0.8)
        flock = Vector((FX - 1, -13, 0.7)); town = Vector((FX - 3, -80, 6))
        lk = flock.lerp(head_of(MICAH_F), sched(t, [(74.2, 0.0), (74.8, 1.0), (78.2, 1.0), (78.8, 0.0)], 0.3))
        lk = lk.lerp(town, sched(t, [(78.6, 0.0), (79.6, 0.75)], 0.4))
        fists = [('c', (-0.13, -0.52, -0.52)), ('c', (0.15, -0.42, -0.34))]
        smode = 'walk'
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
    out = ARGS[0] if ARGS else '/tmp/fnat3/'
    a = int(ARGS[1]) if len(ARGS) > 1 else 0; b = int(ARGS[2]) if len(ARGS) > 2 else int(82.0 * FPS)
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
