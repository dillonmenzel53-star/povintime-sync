"""POV Chernobyl — Part 1 (Pripyat, 26 April 1986). Fictional family: YOU (teen POV), sister KATYA, MAMA, neighbour MR. PETROV, friend MISHA.
Usage: blender -b --factory-startup -P schern.py -- OUTDIR START END [STEP]
  env ENGINE=EEVEE|WORKBENCH, RES=1080x1920, SAMPLES, CHECK=1 (camera collision check), MP4=name (video), STILLS=t1,t2,.. (seconds)
Look: cel/toon shading (Shader-to-RGB ramp) + inverted-hull black outlines, first-person camera with blue knit sleeves.
Timeline is in output seconds (no warp): S1 0-7, S2 7-15.8, S3 15.8-22.5, [card 22.5-24], S4 24-35.5, S5 35.5-41.3, S6 41.3-49.6.
"""
import os
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, 'pombase.py')).read()
_src = _src.replace("LINES = json.load(open(os.path.join(HERE, 'pp%dlines.json' % PART)))", "LINES = json.load(open(os.path.join(HERE, 'pch1lines.json')))")
_src = _src.replace("_WF = os.path.join(HERE, 'pp%dwarp.json' % PART)", "_WF = os.path.join(HERE, 'pch1warp_none.json')")
__file__ = os.path.join(_here, 'pombase.py')
exec(_src)
HERE = _here
import bpy, math, json
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

SHOTS = [('S1', 0.0, 7.0), ('S2', 7.0, 15.8), ('S3', 15.8, 22.5), ('S4', 24.0, 35.5), ('S5', 35.5, 41.3), ('S6', 41.3, 49.6)]
def shot_of(v):
    for n, a, b in SHOTS:
        if a <= v < b: return n
    return None
BOOM = 0.7

# ================================================================== look: toon materials + outlines
S.view_settings.view_transform = 'Standard'
try: S.view_settings.look = 'None'
except Exception: pass
if ENGINE == 'WORKBENCH':
    S.display.shading.show_backface_culling = True
_tmats = {}
SKINSET = set(c.lower() for c in list(SKINS) + ['#f2c9a6', '#efc29e', '#e8b894', '#efc4a0', '#f0c4a0'])
def mat(color, rough=0.6, metal=0.0, emit=0.0, img=None, tile=0.0, flat=False):
    """toon material: 3-step light ramp x base colour (x texture); emissive stays flat-bright"""
    if isinstance(color, str) and color.lower() in SKINSET and not emit and not img: emit = 1.12   # skin: flat, even tone (no blotchy shadow band on faces)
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
        # keep a little of the real light colour (orange glow, sirens, sunset) on top of the flat ramp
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
            # object-linked slot (shared mesh): add a second object-linked slot
            o.data.materials.append(None) if len(o.data.materials) < 2 else None
            if len(o.material_slots) >= 2: o.material_slots[1].link = 'OBJECT'; o.material_slots[1].material = OUTLINE
    md = o.modifiers.new('ol', 'SOLIDIFY'); md.thickness = th; md.offset = 1.0; md.use_flip_normals = True
    md.use_rim = False; md.material_offset = 1; md.use_even_offset = True
def flat(color, emit=1.0): return mat(color, emit=emit)

# ================================================================== camera + POV arms
bpy.ops.object.camera_add(location=(0, 0, 0)); CAM = bpy.context.object; S.camera = CAM
CAM.data.lens = 22; CAM.data.clip_start = 0.03; CAM.data.clip_end = 9000; CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 24
def look_at(src, dst):
    d = Vector(dst) - Vector(src); return d.to_track_quat('-Z', 'Y').to_euler()
SLEEVE = '#2c58b0'; CUFF = '#24489a'; SKIN_Y = '#f0c4a0'
ARMS = []
for side in (-1, 1):
    fa = cyl('pov_fa', 0.052, 1.0, (0, 0, 0), SLEEVE, dyn=True, static=False, verts=16)
    rib = cyl('pov_cuff', 0.058, 0.07, (0, 0, 0), CUFF, dyn=True, static=False, verts=16)
    fist = sphere('pov_fist', (0.05, 0.062, 0.048), (0, 0, 0), SKIN_Y, dyn=True, seg=14, ring=8)
    knk = box('pov_knuckle', (0.085, 0.03, 0.05), (0, 0, 0), SKIN_Y, dyn=True, static=False, bevel=0.012)
    ARMS.append(dict(fa=fa, cuff=rib, fist=fist, knk=knk, side=side))
def place_arm(a, P, E, up=(0, 0, 1)):
    """forearm from elbow E to wrist P (world), fist just past P"""
    P = Vector(P); E = Vector(E); d = P - E; Ln = d.length; q = d.to_track_quat('Z', 'Y')
    a['fa'].location = (P + E) / 2; a['fa'].rotation_euler = q.to_euler(); a['fa'].scale = (0.052, 0.052, Ln)
    a['cuff'].location = P - d.normalized() * 0.04; a['cuff'].rotation_euler = q.to_euler()
    f = P + d.normalized() * 0.06; a['fist'].location = f; a['fist'].rotation_euler = q.to_euler()
    a['knk'].location = f + d.normalized() * 0.035 + Vector((0, 0, 0.012)); a['knk'].rotation_euler = q.to_euler()
def cam_local(p):
    return CAM.matrix_world @ Vector(p)

# ================================================================== sky domes (one per set, far apart)
SETX = {'BED': 0.0, 'KIT': 12000.0, 'STR': 24000.0, 'LIV': 36000.0, 'DOOR': 48000.0}
def dome(cx, img, strength=1.0, z0=0.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=5200, location=(cx, 0, z0)); o = bpy.context.object
    m = bpy.data.materials.new('dome' + img); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    tc = N.new('ShaderNodeTexCoord'); env = N.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(HERE, 'tex', img))
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength
    Lk.new(tc.outputs['Object'], env.inputs['Vector']); Lk.new(env.outputs['Color'], em.inputs['Color'])
    Lk.new(em.outputs[0], [n for n in N if n.type == 'OUTPUT_MATERIAL'][0].inputs['Surface'])
    o.data.materials.append(m); o.name = 'dome'; NOLINE.add(o.name); return o
for k_, img_ in (('BED', 'ch_sky_night.png'), ('KIT', 'ch_sky_night.png'), ('STR', 'ch_sky_day.png'), ('LIV', 'ch_sky_sunset.png'), ('DOOR', 'ch_sky_night.png')):
    dome(SETX[k_], img_)
W0.use_nodes = True
try:
    _bg = W0.node_tree.nodes['Background']; _bg.inputs[1].default_value = 0.25
except Exception: _bg = None
for o in list(bpy.data.objects):
    if o.type == 'LIGHT' and o.data.type == 'SUN': SUN = o; break
else:
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 50)); SUN = bpy.context.object
def point(name, loc, color, energy, radius=0.1):
    bpy.ops.object.light_add(type='POINT', location=loc); l = bpy.context.object; l.name = name
    l.data.color = tuple(lin(color)); l.data.energy = energy; l.data.shadow_soft_size = radius; return l
def area(name, loc, color, energy, size=2.0, rot=(0, 0, 0)):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object; l.name = name; l.rotation_euler = rot
    l.data.color = tuple(lin(color)); l.data.energy = energy; l.data.size = size; return l

# ================================================================== city generator (Soviet panel blocks)
def panel_block(x, y, w, d, h, night, rot=0.0):
    tb_img = 'ch_facade_night.png' if night else 'ch_facade_day.png'
    box('blk', (w, d, h), (x, y, h / 2), '#ffffff', rot=(0, 0, rot), img=tb_img, tile=12.0)
    box('roof', (w + 0.6, d + 0.6, 0.8), (x, y, h + 0.4), '#3c3e44' if night else '#8a8a84', rot=(0, 0, rot))
def city(cx, cy0, cy1, xspan, night, n, avoid=None, seed=1):
    r = random.Random(seed)
    for k in range(n):
        x = cx + r.uniform(-xspan, xspan); y = r.uniform(cy0, cy1)
        if avoid and avoid(x, y): continue
        w = r.choice([14, 18, 36, 60]); h = r.choice([15, 27, 27, 48]); rot = r.choice([0.0, math.pi / 2, 0.15, -0.1])
        panel_block(x, y, w, 12, h, night, rot)
def forest(cx, y0, y1, xspan, n, night, seed=3):
    r = random.Random(seed); col = '#1d3324' if night else '#3e6a3a'
    for k in range(n):
        x = cx + r.uniform(-xspan, xspan); y = r.uniform(y0, y1); s = r.uniform(5, 11)
        sphere('tree', (s, s, s * 1.4), (x, y, s * 0.9), col, seg=8, ring=6)
def plant(cx, cy, night):
    """Chernobyl NPP Unit 4: reactor block, turbine hall, red-and-white vent stack"""
    g = '#9aa0a6' if not night else '#4a5058'
    box('turbine', (60, 300, 30), (cx - 70, cy, 15), g); box('reactor', (70, 70, 72), (cx, cy, 36), '#c9ccd0' if not night else '#5a6068')
    box('reactor2', (70, 70, 60), (cx, cy + 100, 30), g); box('aux', (40, 120, 24), (cx + 60, cy + 50, 12), g)
    for k in range(10):
        cyl('stack', 6.5 - k * 0.25, 15, (cx + 10, cy + 50, 75 + k * 15), '#d83a32' if k % 2 == 0 else '#f0ece4', verts=20)
    if night:
        for k in range(14): sphere('plamp', (1.6, 1.6, 1.6), (cx - 90 + k * 14, cy - 160, 12), '#ffd27a', emit=8.0, seg=8, ring=5)

# ================================================================== SET A: bedroom + night Pripyat + the plant (S1, S3)
BX = SETX['BED']; FB = 7.0          # bedroom floor z (3rd floor)
PX, PY = BX + 380.0, 2400.0         # Unit 4
def room_walls(cx, cy, w, d, fl, h, wall_img, win=None, wall_col='#ffffff', tile=1.2, door=None):
    """box room with optional window opening in the north wall: win=(x0,x1,z0,z1) local"""
    t = 0.24
    box('floor', (w + 0.5, d + 0.5, 0.2), (cx, cy, fl - 0.1), '#ffffff', img='ch_parquet.png', tile=1.6)
    box('ceil', (w + 0.5, d + 0.5, 0.2), (cx, cy, fl + h + 0.1), '#e8e4dc')
    for sx in (-1, 1): box('wallS', (t, d, h), (cx + sx * (w / 2 + t / 2), cy, fl + h / 2), wall_col, img=wall_img, tile=tile)
    box('wallSo', (w, t, h), (cx, cy - d / 2 - t / 2, fl + h / 2), wall_col, img=wall_img, tile=tile)
    yN = cy + d / 2 + t / 2
    if not win and not door:
        box('wallN', (w, t, h), (cx, yN, fl + h / 2), wall_col, img=wall_img, tile=tile); return yN
    x0, x1, z0, z1 = win if win else door
    box('wallNl', (x0 + w / 2, t, h), (cx + (-w / 2 + x0) / 2, yN, fl + h / 2), wall_col, img=wall_img, tile=tile)
    box('wallNr', (w / 2 - x1, t, h), (cx + (x1 + w / 2) / 2, yN, fl + h / 2), wall_col, img=wall_img, tile=tile)
    if z0 > 0.01: box('wallNb', (x1 - x0, t, z0), (cx + (x0 + x1) / 2, yN, fl + z0 / 2), wall_col, img=wall_img, tile=tile)
    box('wallNt', (x1 - x0, t, h - z1), (cx + (x0 + x1) / 2, yN, fl + (z1 + h) / 2), wall_col, img=wall_img, tile=tile)
    return yN
def window_frame(cx, yN, x0, x1, z0, z1, fl, col='#f2efe6', mull=True):
    t = 0.07
    for x in (x0, x1): box('wfr', (t, 0.30, z1 - z0), (cx + x, yN, fl + (z0 + z1) / 2), col)
    for z in (z0, z1): box('wfr', (x1 - x0 + t, 0.30, t), (cx + (x0 + x1) / 2, yN, fl + z), col)
    if mull:
        box('wmul', (t * 0.8, 0.12, z1 - z0), (cx + (x0 + x1) / 2, yN + 0.06, fl + (z0 + z1) / 2), col)
        box('wtra', (x1 - x0, 0.12, t * 0.8), (cx + (x0 + x1) / 2, yN + 0.06, fl + z0 + (z1 - z0) * 0.72), col)
BW, BD, BH = 3.4, 3.6, 2.7
BWIN = (-0.85, 0.85, 0.85, 2.35)
yNB = room_walls(BX, 0.0, BW, BD, FB, BH, 'ch_wallpaper.png', win=BWIN, tile=0.9)
window_frame(BX, yNB, *BWIN, FB)
box('sill', (1.95, 0.36, 0.06), (BX, yNB - 0.16, FB + BWIN[2] - 0.02), '#f4f1ea')
for k in range(9): box('radfin', (0.07, 0.10, 0.52), (BX - 0.42 + k * 0.105, yNB - 0.24, FB + 0.42), '#e9e6dd', bevel=0.01)
box('radpipe', (1.0, 0.05, 0.05), (BX, yNB - 0.24, FB + 0.72), '#d8d4ca')
for sx in (-1, 1):   # red curtains, pleated
    for k in range(5):
        cyl('curt', 0.07, 2.55, (BX + sx * (1.0 + k * 0.08), yNB - 0.22, FB + 1.33), '#b8242a' if k % 2 == 0 else '#9e1c22', verts=10)
box('crod', (2.6, 0.04, 0.04), (BX, yNB - 0.22, FB + 2.62), '#8a6a3a')
box('carpet', (0.04, 1.9, 1.3), (BX - BW / 2 + 0.03, -0.2, FB + 1.45), '#ffffff', img='ch_carpet.png', tile=0)
box('bed', (0.95, 1.9, 0.45), (BX + 1.15, -0.6, FB + 0.22), '#7a5a3e'); box('bedsheet', (0.92, 1.85, 0.08), (BX + 1.15, -0.6, FB + 0.5), '#d8dce8')
box('pillow', (0.6, 0.35, 0.12), (BX + 1.15, -1.3, FB + 0.6), '#f0f0f0', bevel=0.04)
box('shelf', (0.2, 0.7, 0.03), (BX - BW / 2 + 0.12, 1.05, FB + 1.75), '#8a6a3a')
for k in range(5): box('book', (0.16, 0.05, 0.22), (BX - BW / 2 + 0.12, 0.8 + k * 0.1, FB + 1.88), R.choice(['#3a5a8a', '#8a3a2a', '#3a6a3a', '#c8a040']))
cyl('pot', 0.07, 0.12, (BX + 0.62, yNB - 0.2, FB + BWIN[2] + 0.07), '#b0603a'); sphere('plant', (0.1, 0.1, 0.12), (BX + 0.62, yNB - 0.2, FB + BWIN[2] + 0.2), '#3e7a3a', seg=10, ring=6)
# the building facade around the bedroom (seen in S3 when looking down) + the street below
def facade_with_hole(cx, y, fl, win, img, W_=60.0, H_=30.0):
    x0, x1, z0, z1 = win
    box('fac', (W_ / 2 + x0, 0.4, H_), (cx + (-W_ / 2 + x0) / 2, y, H_ / 2), '#ffffff', img=img, tile=12.0)
    box('fac', (W_ / 2 - x1, 0.4, H_), (cx + (x1 + W_ / 2) / 2, y, H_ / 2), '#ffffff', img=img, tile=12.0)
    box('fac', (x1 - x0, 0.4, fl + z0), (cx + (x0 + x1) / 2, y, (fl + z0) / 2), '#ffffff', img=img, tile=12.0)
    box('fac', (x1 - x0, 0.4, H_ - fl - z1), (cx + (x0 + x1) / 2, y, (fl + z1 + H_) / 2), '#ffffff', img=img, tile=12.0)
facade_with_hole(BX, yNB + 0.32, FB, BWIN, 'ch_facade_night.png')
box('ground', (3000, 3400, 0.4), (BX, 1700, -0.2), '#2a2e34')
box('road', (12, 2600, 0.42), (BX + 14, 1350, -0.18), '#3a3c40')
for k in range(130): box('lane', (0.25, 3.0, 0.43), (BX + 14, 20 + k * 20, -0.17), '#c8c8b8')
box('walk', (3, 2600, 0.5), (BX + 6.5, 1350, -0.15), '#5a5c60'); box('walk2', (3, 2600, 0.5), (BX + 21.5, 1350, -0.15), '#5a5c60')
for k in range(60):
    y = 20 + k * 40
    cyl('lpole', 0.08, 7, (BX + 7.8, y, 3.5), '#3a3a3a', verts=8); sphere('llamp', (0.35, 0.35, 0.25), (BX + 7.8, y, 7.1), '#ffbe6a', emit=6.0, seg=10, ring=6)
city(BX + 14, 40, 1550, 650, True, 230, avoid=lambda x, y: abs(x - (BX + 14)) < 22 or (abs(x - BX) < 40 and y < 60), seed=86)
for k in range(30): panel_block(BX - 160 + k * 11 * 0, 0, 0, 0, 0, True) if False else None
forest(BX + 300, 1750, 2250, 1500, 260, True)
plant(PX, PY, True)
# low hills on the horizon so the city never just ends
for k in range(14): sphere('hill', (500, 300, 90), (BX - 2400 + k * 380, 3700, -10), '#151b2a', seg=12, ring=6)
# ---- explosion pieces (dynamic)
FLASH = sphere('flash', (1, 1, 1), (PX, PY, 80), '#ffffff', dyn=True, emit=60.0, seg=16, ring=10)
FIREB = sphere('fireball', (1, 1, 1), (PX, PY, 70), '#ff7a1e', dyn=True, emit=18.0, seg=20, ring=12)
COLUMN = cyl('column', 1.0, 1.0, (PX, PY, 0), '#6ab8ff', dyn=True, static=False, emit=9.0, verts=20)
GLOW = sphere('fireglow', (1, 1, 1), (PX, PY, 40), '#ff5a14', dyn=True, emit=10.0, seg=14, ring=8)
SMOKE = [sphere('smoke', (1, 1, 1), (PX, PY, 0), R.choice(['#2a2626', '#342e2c', '#3e3632']), dyn=True, seg=12, ring=8) for k in range(26)]
SMOKE_LIT = [sphere('smokelit', (1, 1, 1), (PX, PY, 0), '#7a3418', dyn=True, emit=1.6, seg=12, ring=8) for k in range(8)]
for o in [FLASH, FIREB, COLUMN, GLOW] + SMOKE_LIT: NOLINE.add(o.name)
L_BOOM = point('boomlight', (PX, PY - 500, 300), '#ffd6a0', 0.0, radius=60)
L_GLOW = point('roomglow', (BX, yNB + 3.0, FB + 1.8), '#ff8a3a', 0.0, radius=1.2)
L_MOON = area('bedmoon', (BX, yNB + 1.2, FB + 2.2), '#8aa8ff', 25.0, size=1.6, rot=(math.radians(110), 0, 0))
L_BEDFILL = point('bedfill', (BX + 0.5, -1.0, FB + 2.3), '#6a7ab8', 8.0, radius=0.6)
# fire trucks (S3): red trucks with flashing lights racing up the street toward the glow
TRUCKS = []
for k in range(4):
    g = empty('truck%d' % k)
    box('tbody', (2.4, 7.0, 2.4), (0, 0, 1.5), '#c81e1e', g, static=False); box('tcab', (2.4, 2.2, 2.6), (0, -4.2, 1.6), '#d82424', g, static=False)
    box('twin', (2.2, 0.05, 0.8), (0, -5.31, 2.2), '#9ab8d8', g, static=False); box('tlad', (0.6, 6.0, 0.25), (0, 0.4, 2.85), '#d8d8d8', g, static=False)
    for sx in (-1, 1):
        for yy in (-3.6, 2.4): cyl('tw', 0.5, 0.35, (sx * 1.15, yy, 0.5), '#1a1a1a', g, rot=(0, math.pi / 2, 0), static=False)
    lr = sphere('tlr', (0.22, 0.22, 0.14), (-0.6, -4.4, 3.0), '#ff2020', g, emit=30.0); lb = sphere('tlb', (0.22, 0.22, 0.14), (0.6, -4.4, 3.0), '#2a5aff', g, emit=30.0)
    TRUCKS.append((g, lr, lb, k))
# ---- Katya (S1, S3)
KATYA = Person('katya', skin='#f2c9a6', top='#ece6d8', legs='#ece6d8', hair='#c8642a', hairstyle='short', kid=True, h=0.74, female=True, stola=True)
KATYA.who = 'KATYA'
for sx in (-1, 1):
    capsule('braid', 0.035, 0.30, (sx * 0.15, 0.06, -0.02), '#c8642a', KATYA.head)
    sphere('tie', (0.04, 0.04, 0.03), (sx * 0.15, 0.06, -0.33), '#2a8ae0', KATYA.head, seg=10, ring=6)

# ================================================================== SET B: kitchen at night (S2)
KX = SETX['KIT']; FK = 7.0; KW, KD, KH = 3.2, 3.0, 2.6
KWIN = (0.55, 1.35, 1.0, 2.1)
yNK = room_walls(KX, 0.0, KW, KD, FK, KH, 'ch_tiles.png', win=KWIN, tile=0.55)
window_frame(KX, yNK, *KWIN, FK)
box('ktiletop', (KW, 0.02, 0.9), (KX, yNK - 0.13, FK + 2.15), '#e2ddd0')   # painted band above the tiles
box('ktable', (1.4, 0.9, 0.05), (KX, -0.35, FK + 0.74), '#ffffff', img='ch_check.png', tile=0.5)
for sx in (-1, 1):
    for sy in (-1, 1): box('kleg', (0.05, 0.05, 0.72), (KX + sx * 0.62, -0.35 + sy * 0.38, FK + 0.36), '#6a4a2e')
cyl('cup', 0.045, 0.08, (KX + 0.25, -0.15, FK + 0.81), '#f4f0e8'); cyl('tea', 0.04, 0.005, (KX + 0.25, -0.15, FK + 0.85), '#8a4a1e')
cyl('saucer', 0.08, 0.01, (KX + 0.25, -0.15, FK + 0.77), '#f4f0e8')
box('bread', (0.22, 0.12, 0.08), (KX - 0.3, -0.2, FK + 0.81), '#c8884a', bevel=0.03)
cyl('cord', 0.006, 0.12, (KX, -0.45, FK + KH - 0.06), '#222222'); cyl('shade', 0.22, 0.12, (KX, -0.45, FK + KH - 0.17), '#d8a040', verts=20)
sphere('bulbk', (0.05, 0.05, 0.05), (KX, -0.45, FK + KH - 0.24), '#fff0c8', emit=12.0)
L_KLAMP = point('klamp', (KX, -0.45, FK + KH - 0.3), '#ffd9a0', 85.0, radius=0.15)
box('kphone', (0.2, 0.08, 0.26), (KX - 0.62, yNK - 0.16, FK + 1.5), '#e8e0c8', bevel=0.02); cyl('kdial', 0.07, 0.02, (KX - 0.62, yNK - 0.205, FK + 1.48), '#d8d0b8', rot=(math.pi / 2, 0, 0))
box('kcal', (0.36, 0.02, 0.46), (KX - 1.05, yNK - 0.13, FK + 1.65), '#f4f0e8'); box('kcalr', (0.36, 0.021, 0.1), (KX - 1.05, yNK - 0.13, FK + 1.83), '#c82020')
box('kshelf', (1.0, 0.2, 0.03), (KX - 0.9, yNK - 0.2, FK + 2.1), '#8a6a3a')
for k in range(6): cyl('jar', 0.05, 0.14, (KX - 1.3 + k * 0.16, yNK - 0.2, FK + 2.19), R.choice(['#c8a040', '#a03a2a', '#3a7a3a', '#e8e0d0']))
box('stove', (0.6, 0.6, 0.85), (KX + 1.25, 0.9, FK + 0.43), '#ecebe6'); box('fridge', (0.6, 0.6, 1.5), (KX - 1.25, 0.9, FK + 0.75), '#e8e8e2', bevel=0.04)
box('kcounter', (0.6, 1.3, 0.85), (KX + 1.25, 0.0, FK + 0.43), '#9a7a58')
city(KX + 10, 60, 900, 300, True, 70, seed=19)
box('kground', (1600, 1800, 0.4), (KX, 800, -0.2), '#2a2e34'); facade_with_hole(KX, yNK + 0.32, FK, KWIN, 'ch_facade_night.png', 40.0, 25.0)
for k in range(8): panel_block(KX + 40 + k * 0, 30 + k * 0, 0, 0, 0, True) if False else None
L_SIREN = point('siren', (KX + 1.0, yNK + 3.5, FK + 1.0), '#ff2020', 0.0, radius=0.8)
L_KFILL = point('kfill', (KX - 0.6, -1.2, FK + 2.0), '#8aa0d8', 10.0, radius=0.6)
MAMA_K = Person('mamak', skin='#efc29e', top='#3f7a52', legs='#3f7a52', hair='#5a3a22', hairstyle='bun', female=True, stola=True, h=0.98)
MAMA_K.who = 'MAMA'
RECV = box('receiver', (0.05, 0.2, 0.05), (0, 0, 0), '#e8e0c8', MAMA_K.hand, bevel=0.015)

# ================================================================== SET C: sunny street, 9:30 AM (S4)
SX = SETX['STR']
box('sground', (3000, 3000, 0.4), (SX, 1200, -0.2), '#6a8a4a'); box('sroad', (8, 3000, 0.42), (SX, 1200, -0.18), '#5a5c60')
for k in range(150): box('slane', (0.2, 2.5, 0.43), (SX, -200 + k * 20, -0.17), '#e8e8d8')
for sx in (-1, 1): box('swalk', (3.2, 3000, 0.5), (SX + sx * 5.6, 1200, -0.15), '#a8a49a')
for sx in (-1, 1):
    for k in range(6):
        panel_block(SX + sx * 34, -40 + k * 70, 14 if k % 2 else 36, 12, 27 if k % 3 else 48, False, math.pi / 2)
city(SX, 380, 2200, 900, False, 160, avoid=lambda x, y: abs(x - SX) < 30, seed=7)
forest(SX, 2300, 2900, 1500, 200, False)
plant(SX + 420, 3200, False)
STREEL = []
for sx in (-1, 1):
    for k in range(14):
        y = -30 + k * 14; cyl('trunk', 0.12, 2.2, (SX + sx * 8.6, y, 1.1), '#6a4a2e', verts=8)
        sphere('crown', (1.5, 1.5, 1.7), (SX + sx * 8.6, y, 3.1), R.choice(['#8acc5a', '#7abf4e', '#9ad46a']), seg=12, ring=8)
for k in range(8): box('bench', (0.5, 1.6, 0.45), (SX + 7.3, -20 + k * 24, 0.22), '#6a8a4a')
# Ferris wheel (yellow) in the amusement park, distant left
FWX, FWY, FWR = SX - 26, 430, 13.0
for k in range(36):
    a = k / 36 * math.tau; box('fwrim', (0.5, 0.9, 2.4), (FWX, FWY + math.cos(a) * FWR, FWR + 3 + math.sin(a) * FWR), '#f2c418', rot=(a, 0, 0))
for k in range(12):
    a = k / 12 * math.tau; box('fwspoke', (0.25, 0.25, FWR), (FWX, FWY + math.cos(a) * FWR / 2, FWR + 3 + math.sin(a) * FWR / 2), '#e0b010', rot=(a + math.pi / 2, 0, 0))
    box('fwcar', (1.2, 1.4, 1.3), (FWX, FWY + math.cos(a) * FWR, FWR + 2.2 + math.sin(a) * FWR), '#d83a32' if k % 2 else '#3a8ad8')
for sy in (-1, 1): box('fwleg', (0.6, 0.6, FWR + 4), (FWX, FWY + sy * 4, (FWR + 3) / 2), '#d0a810', rot=(sy * 0.28, 0, 0))
# thin smoke column on the horizon over the plant
SM_DAY = [sphere('dsmoke', (1, 1, 1), (SX + 420, 3200, 0), '#8a8a8a', dyn=True, seg=10, ring=6) for k in range(14)]
# kids playing ball, water truck spraying the street
KIDS = [Person('kid%d' % k, skin=R.choice(SKINS[:4]), top=R.choice(['#d8402a', '#2a7ad8', '#e8c030', '#3aa05a']), legs=R.choice(['#2a3a6a', '#3a3a3a']),
               hair=R.choice(HAIRS[:6]), kid=True, h=0.68) for k in range(3)]
BALL = sphere('ball', (0.12, 0.12, 0.12), (0, 0, 0), '#e8302a', dyn=True, seg=14, ring=8)
WT = empty('watertruck')
box('wtbody', (2.3, 3.2, 1.9), (0, 0.9, 1.4), '#e8e4d8', WT, static=False); cyl('wttank', 1.0, 3.6, (0, 2.6, 1.6), '#d8d4c4', WT, rot=(math.pi / 2, 0, 0), static=False)
box('wtcab', (2.3, 1.8, 2.0), (0, -1.6, 1.4), '#3a7ad8', WT, static=False); box('wtwin', (2.1, 0.05, 0.7), (0, -2.52, 1.9), '#9ab8d8', WT, static=False)
for sx in (-1, 1):
    for yy in (-1.6, 2.6): cyl('wtw', 0.48, 0.3, (sx * 1.1, yy, 0.48), '#1a1a1a', WT, rot=(0, math.pi / 2, 0), static=False)
SPRAY = [sphere('spray', (0.06, 0.06, 0.06), (0, 0, 0), '#bfe4ff', dyn=True, emit=1.2, seg=8, ring=5) for k in range(60)]
for o in SPRAY: NOLINE.add(o.name)
CARS = []
for k in range(3):
    g = empty('car%d' % k); col = ['#e8e0c8', '#3a6ab8', '#c8382a'][k]
    box('cbody', (1.75, 4.2, 0.8), (0, 0, 0.62), col, g, static=False, bevel=0.08); box('ccab', (1.55, 2.2, 0.62), (0, 0.2, 1.3), col, g, static=False, bevel=0.08)
    box('cwin', (1.5, 2.0, 0.5), (0, 0.2, 1.32), '#9ab8d0', g, static=False)
    for sx in (-1, 1):
        for yy in (-1.3, 1.3): cyl('cw', 0.33, 0.22, (sx * 0.86, yy, 0.33), '#1a1a1a', g, rot=(0, math.pi / 2, 0), static=False)
    CARS.append(g)
PEDS = [Person('ped%d' % k, skin=R.choice(SKINS[:5]), top=R.choice(['#7a5a3a', '#3a5a8a', '#8a3a3a', '#4a6a4a', '#c8b890']), legs='#2a2e3a',
               hair=R.choice(HAIRS), female=k % 2 == 1, stola=k % 2 == 1) for k in range(10)]
PETROV = Person('petrov', skin='#e8b894', top='#7a5232', legs='#3a3a3c', hair='#a8a8a8', hairstyle='short', jacket='#7a5232', h=0.98)
PETROV.who = 'PETROV'
box('pcap', (0.36, 0.38, 0.09), (0, 0.0, 0.2), '#4a4a4c', PETROV.head, bevel=0.04); box('pbrim', (0.3, 0.14, 0.03), (0, -0.2, 0.17), '#3a3a3c', PETROV.head, rot=(0.18, 0, 0))
box('pmous', (0.13, 0.03, 0.035), (0, -0.183, -0.055), '#9a9a9a', PETROV.head, bevel=0.012)
for sx in (-1, 1):
    cyl('pglass', 0.034, 0.008, (sx * 0.062, -0.188, 0.035), '#1a1a1a', PETROV.head, rot=(math.pi / 2, 0, 0), verts=16)
    cyl('plens', 0.028, 0.01, (sx * 0.062, -0.19, 0.035), '#cfe4f0', PETROV.head, rot=(math.pi / 2, 0, 0), verts=16)
box('pbridge', (0.04, 0.01, 0.008), (0, -0.19, 0.04), '#1a1a1a', PETROV.head)
DOSI = empty('dosi', (0, -0.06, -0.02), PETROV.hand)
box('dbody', (0.16, 0.06, 0.12), (0, 0, 0), '#3a4a3a', DOSI, bevel=0.01); box('dface', (0.12, 0.008, 0.07), (0, -0.032, 0.015), '#f4f0e0', DOSI)
box('dred', (0.04, 0.009, 0.018), (0.035, -0.033, 0.04), '#e02020', DOSI); box('dgrn', (0.05, 0.009, 0.018), (-0.025, -0.033, 0.04), '#3ab040', DOSI)
NEEDLE = empty('needle', (0, -0.037, -0.012), DOSI); box('dneedle', (0.006, 0.004, 0.06), (0, 0, 0.03), '#111111', NEEDLE)
box('dknob', (0.03, 0.02, 0.02), (-0.05, -0.035, -0.04), '#222222', DOSI)
# bike handlebars (camera-relative)
BIKE = empty('bike')
cyl('hbar', 0.016, 0.62, (0, 0, 0), '#b8bcc4', BIKE, rot=(0, math.pi / 2, 0), metal=0.5)
for sx in (-1, 1): cyl('grip', 0.022, 0.11, (sx * 0.27, 0, 0), '#1a1a1a', BIKE, rot=(0, math.pi / 2, 0))
cyl('stem', 0.018, 0.22, (0, 0.06, -0.1), '#b8bcc4', BIKE, rot=(-0.6, 0, 0)); box('bbell', (0.05, 0.05, 0.03), (0.16, 0.0, 0.03), '#d8d8d8', BIKE)
box('frame', (0.04, 0.6, 0.04), (0, 0.32, -0.35), '#c82a2a', BIKE, rot=(0.55, 0, 0)); cyl('fwheel', 0.33, 0.04, (0, 0.62, -0.75), '#1a1a1a', BIKE, rot=(0, math.pi / 2, 0), verts=24)

# ================================================================== SET D: living room at sunset (S5)
LX = SETX['LIV']; FL_ = 7.0; LW, LD, LH = 4.0, 3.6, 2.7
LWIN = (-1.3, 1.3, 0.55, 2.4)
yNL = room_walls(LX, 0.0, LW, LD, FL_, LH, 'ch_wall_warm.png', win=LWIN, tile=0.9)
window_frame(LX, yNL, *LWIN, FL_)
box('lsill', (2.7, 0.3, 0.05), (LX, yNL - 0.14, FL_ + LWIN[2] - 0.02), '#f4f1ea')
box('lcab', (1.0, 0.45, 0.6), (LX + 1.35, 1.2, FL_ + 0.3), '#6a4a2e'); box('tv', (0.62, 0.45, 0.48), (LX + 1.35, 1.2, FL_ + 0.84), '#3a3a3a', bevel=0.03)
box('tvscr', (0.48, 0.02, 0.36), (LX + 1.35, 0.975, FL_ + 0.85), '#4a5a5a')
box('sofa', (2.0, 0.8, 0.45), (LX - 0.6, -1.3, FL_ + 0.22), '#7a3a2e', bevel=0.05); box('sofab', (2.0, 0.2, 0.5), (LX - 0.6, -1.65, FL_ + 0.65), '#7a3a2e', bevel=0.05)
box('lcarpet', (0.04, 1.9, 1.3), (LX - LW / 2 + 0.03, 0.2, FL_ + 1.45), '#ffffff', img='ch_carpet.png', tile=0)
box('rug', (2.4, 1.6, 0.01), (LX, 0.1, FL_ + 0.005), '#9a3a2a')
for sx in (-1, 1):
    for k in range(4): cyl('lcurt', 0.07, 2.5, (LX + sx * (1.45 + k * 0.08), yNL - 0.22, FL_ + 1.3), '#e0c890' if k % 2 else '#d0b478', verts=10)
box('lground', (3000, 3400, 0.4), (LX, 1700, -0.2), '#4a4a3a')
city(LX + 30, 80, 2000, 700, False, 150, seed=33)
forest(LX + 300, 2300, 2900, 1500, 200, False)
plant(LX + 420, 3200, False)
PLUME = [sphere('plume', (1, 1, 1), (LX + 420, 3200, 0), R.choice(['#5a4a4a', '#6a5a56', '#4a3e3e']), dyn=True, seg=10, ring=6) for k in range(22)]
L_SUNSET = area('lsunset', (LX + 1.5, yNL + 2.5, FL_ + 2.0), '#ff9a50', 160.0, size=3.0, rot=(math.radians(-110), 0, 0))
L_LFILL = point('lfill', (LX - 1, -1.2, FL_ + 2.2), '#b08acc', 14.0, radius=0.8)
MAMA_L = Person('mamal', skin='#efc29e', top='#3f7a52', legs='#3f7a52', hair='#5a3a22', hairstyle='bun', female=True, stola=True, h=0.98)
MAMA_L.who = 'MAMA'
GLASS = cyl('glass', 0.035, 0.11, (0, 0, 0), '#cfe8f4', dyn=True, static=False, verts=16)
WATER = cyl('water', 0.031, 0.07, (0, 0, 0), '#7ab8e0', dyn=True, static=False, verts=16)

# ================================================================== SET E: front door + stairwell (S6)
DX = SETX['DOOR']; FD = 7.0
box('dfloor', (3.0, 4.0, 0.2), (DX, -1.0, FD - 0.1), '#ffffff', img='ch_parquet.png', tile=1.6)
box('dceil', (3.0, 6.5, 0.2), (DX, 0.2, FD + 2.7), '#e4e0d6')
for sx in (-1, 1): box('dwall', (0.24, 4.0, 2.7), (DX + sx * 1.15, -1.0, FD + 1.35), '#ffffff', img='ch_wall_warm.png', tile=0.9)
DW, DH = 0.92, 2.05
for x0, w0 in ((-1.17, 0.74), (0.43, 0.74)): box('dnw', (w0, 0.24, 2.7), (DX + x0 + w0 / 2 - 0.0, 0.0, FD + 1.35), '#ffffff', img='ch_wall_warm.png', tile=0.9)
box('dnt', (DW + 0.2, 0.24, 2.7 - DH), (DX, 0.0, FD + DH + (2.7 - DH) / 2), '#ffffff', img='ch_wall_warm.png', tile=0.9)
box('djamb', (0.06, 0.26, DH), (DX - DW / 2 - 0.03, 0.0, FD + DH / 2), '#5a3a22'); box('djamb', (0.06, 0.26, DH), (DX + DW / 2 + 0.03, 0.0, FD + DH / 2), '#5a3a22')
box('dlint', (DW + 0.12, 0.26, 0.06), (DX, 0.0, FD + DH + 0.03), '#5a3a22')
HINGE = empty('hinge', (DX - DW / 2, -0.06, FD))
DOOR = box('door', (DW, 0.07, DH), (DW / 2, 0, DH / 2), '#ffffff', HINGE, img='ch_door.png', tile=0)
HANDLE = empty('handle', (DW - 0.1, -0.08, 1.0), HINGE); box('dhandle', (0.12, 0.03, 0.025), (-0.04, 0, 0), '#d4aa46', HANDLE, metal=0.6)
for k in range(4): box('hook', (0.03, 0.08, 0.03), (DX - 1.0, -0.6 - k * 0.3, FD + 1.75), '#7a6a4a')
box('coat1', (0.12, 0.35, 0.9), (DX - 0.97, -0.6, FD + 1.3), '#2a3a5a', bevel=0.04); box('coat2', (0.12, 0.35, 0.8), (DX - 0.97, -1.2, FD + 1.35), '#5a4a3a', bevel=0.04)
box('mirror', (0.02, 0.5, 0.7), (DX + 1.02, -0.9, FD + 1.5), '#a8c0c8'); box('mframe', (0.03, 0.56, 0.76), (DX + 1.03, -0.9, FD + 1.5), '#7a5a3a')
box('shoes', (0.3, 0.6, 0.12), (DX + 0.85, -0.5, FD + 0.06), '#3a2a22')
# stairwell beyond the door
box('lfloor', (3.6, 3.0, 0.2), (DX, 1.65, FD - 0.1), '#8a8a82')
for sx in (-1, 1): box('lwall', (0.24, 3.4, 3.0), (DX + sx * 1.9, 1.65, FD + 1.5), '#ffffff', img='ch_stairwall.png', tile=1.4)
box('lback', (3.6, 0.24, 3.0), (DX, 3.2, FD + 1.5), '#ffffff', img='ch_stairwall.png', tile=1.4)
box('lceil', (3.6, 3.4, 0.2), (DX, 1.65, FD + 3.0), '#d8d8d0')
box('lwin', (1.0, 0.05, 0.9), (DX + 0.9, 3.07, FD + 1.9), '#ff9a3a', emit=4.0); box('lwinf', (1.1, 0.06, 0.08), (DX + 0.9, 3.06, FD + 1.9), '#e8e4d8')
box('lwinf2', (0.06, 0.06, 1.0), (DX + 0.9, 3.06, FD + 1.9), '#e8e4d8')
for k in range(7): box('step', (1.2, 0.3, 0.17), (DX - 1.15, 2.4 - k * 0.3, FD - 0.085 - k * 0.17), '#7a7a72')
box('rail', (0.04, 2.2, 0.04), (DX - 0.52, 1.5, FD + 0.6), '#3a2a22', rot=(0.5, 0, 0))
for k in range(4): box('mailbox', (0.3, 0.2, 0.3), (DX + 1.65, 1.2 + k * 0.35, FD + 1.2), '#5a6a7a')
cyl('bcord', 0.006, 0.4, (DX, 1.6, FD + 2.8), '#222222'); sphere('bulb', (0.05, 0.05, 0.07), (DX, 1.6, FD + 2.55), '#fff4d0', emit=14.0)
L_BULB = point('bulbl', (DX, 1.6, FD + 2.45), '#ffe0a8', 55.0, radius=0.05)
L_STAIRGLOW = point('stairglow', (DX + 0.9, 2.7, FD + 1.9), '#ff7a2a', 30.0, radius=0.5)
L_HALL = point('hall', (DX + 0.4, -1.6, FD + 2.3), '#8a8ab8', 12.0, radius=0.6)
box('dback', (2.3, 0.24, 2.7), (DX, -3.12, FD + 1.35), '#ffffff', img='ch_wall_warm.png', tile=0.9)
box('dpic', (0.6, 0.03, 0.45), (DX + 0.3, -2.99, FD + 1.6), '#5a3a22'); box('dpicin', (0.52, 0.035, 0.37), (DX + 0.3, -2.985, FD + 1.6), '#7a9ab8')
box('dlamp', (0.3, 0.3, 0.05), (DX, -2.2, FD + 2.62), '#f0e8d0', emit=3.0)
L_HALL2 = point('hall2', (DX, -2.3, FD + 2.3), '#ffd9a0', 35.0, radius=0.3)
MAMA_D = Person('mamad', skin='#efc29e', top='#3f7a52', legs='#3f7a52', hair='#5a3a22', hairstyle='bun', female=True, stola=True, h=0.98)
MAMA_D.who = 'MAMA'
MISHA = Person('misha', skin='#efc4a0', top='#c8282a', legs='#2a3a6a', hair='#3d2617', hairstyle='short', jacket='#c8282a', h=0.94)
MISHA.who = 'MISHA'
sphere('mhat', (0.18, 0.2, 0.15), (0, 0.01, 0.1), '#2a4fa8', MISHA.head, seg=16, ring=8); cyl('mhatrim', 0.175, 0.06, (0, 0.01, 0.06), '#24448e', MISHA.head, verts=18)
for sx in (-1, 1): box('mstripe', (0.02, 0.26, 0.5), (sx * 0.215, 0, 0.33), '#f0f0f0', MISHA.torso)

finalize_batches()
DYNSCALE = set(o.name for o in [FLASH, FIREB, COLUMN, GLOW, BALL, GLASS, WATER] + SMOKE + SMOKE_LIT + SM_DAY + PLUME + SPRAY + [a['fa'] for a in ARMS])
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
    if o.type == 'MESH' and 'jaw' in o.name:   # the jaw sphere z-fights the skull in toon shading: drop it
        o.hide_render = True; o.hide_viewport = True; o.scale = (0.001, 0.001, 0.001)
# outlines on everything but skies/glows/spray
for o in list(bpy.data.objects):
    if o.type != 'MESH' or o.name in NOLINE or o.name in DYNSCALE or o.name.startswith('dome') or o.name.startswith('pov_') or o.name.startswith('smoke') or o.name.startswith('dsmoke') or o.name.startswith('plume'): continue
    big = o.name.startswith('batch_')
    outline(o, 0.022 if big else 0.009)
for a in ARMS:
    for k_ in ('cuff', 'fist', 'knk'): outline(a[k_], 0.004)
    outline(a['fa'], 0.004 / 0.052)
for o in list(BIKE.children_recursive): outline(o, 0.004)
CHARS = [KATYA, MAMA_K, MAMA_L, MAMA_D, PETROV, MISHA] + KIDS + PEDS
SETCHARS = {'S1': [KATYA], 'S3': [KATYA], 'S2': [MAMA_K], 'S4': [PETROV] + KIDS + PEDS, 'S5': [MAMA_L], 'S6': [MISHA, MAMA_D]}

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
def explosion(t):
    e = t - BOOM
    if e < 0:
        for o in [FLASH, FIREB, COLUMN, GLOW] + SMOKE + SMOKE_LIT: o.scale = (0.001,) * 3
        L_BOOM.data.energy = 0.0; L_GLOW.data.energy = 0.0; return
    fl = math.exp(-e * 5.0)
    FLASH.scale = (120 + 420 * (1 - fl),) * 3; FLASH.location.z = 120
    for m_ in FLASH.material_slots: pass
    FLASH.hide_render = e > 0.9
    fb = min(1, e / 1.4); fr = 60 + 170 * fb - 70 * ss(3.0, 7.0, e)
    FIREB.scale = (fr, fr, fr * 0.85); FIREB.location.z = 90 + 120 * fb
    col_h = 1100 * ss(0.3, 3.0, e) + 150
    COLUMN.scale = (26 + 4 * math.sin(e * 3), 26 + 4 * math.sin(e * 3), col_h); COLUMN.location.z = col_h / 2 + 40
    GLOW.scale = (130, 130, 70); GLOW.location.z = 40
    for k, o in enumerate(SMOKE):
        u = min(1.0, max(0.0, e - 0.4 - k * 0.12) / 14.0); r_ = 90 + 170 * u + (k % 5) * 20
        o.location = (PX + math.sin(k * 1.7) * 60 + 220 * u * (1 + k % 3), PY + math.cos(k * 2.3) * 60, 200 + 1300 * u + (k % 4) * 80)
        o.scale = (r_, r_, r_ * 0.8) if u > 0 else (0.001,) * 3
    for k, o in enumerate(SMOKE_LIT):
        u = min(1.0, max(0.0, e - 0.3 - k * 0.15) / 10.0); r_ = 110 + 90 * u
        o.location = (PX + math.sin(k * 2.1) * 50, PY + math.cos(k * 1.3) * 50, 180 + 280 * u + k * 30)
        o.scale = (r_, r_, r_ * 0.7) if u > 0 else (0.001,) * 3
    L_BOOM.data.energy = 8e7 * fl + 2.5e6
    L_GLOW.data.energy = 2600 * ss(0.0, 0.6, e) * (0.9 + 0.1 * math.sin(t * 7.3) * math.sin(t * 3.1))
def street_trucks(t):
    for g, lr, lb, k in TRUCKS:
        y = 5 + (t - 15.8 - k * 1.2) * 15.0
        g.location = (BX + 11.5 + (k % 2) * 4.5, y, 0); g.rotation_euler = (0, 0, math.pi)
        on = int(t * 6 + k) % 2 == 0
        for o, c in ((lr, on), (lb, not on)): o.scale = (0.22, 0.22, 0.14) if c else (0.05, 0.05, 0.03)
def _angblend(a, b, w):
    d = (b - a + math.pi) % (2 * math.pi) - math.pi; return a + d * w
def mover(P, t, keys, face_idle, z=0.0, **kw):
    """move a character along (t,x,y) keys: walk cycle while moving, faces travel direction, eases back to face_idle"""
    x, y = spath(keys, t); x1, y1 = spath(keys, t + 0.06); x0, y0 = spath(keys, t - 0.06)
    vx, vy = (x1 - x0) / 0.12, (y1 - y0) / 0.12; spd = math.hypot(vx, vy)
    w = ss(0.08, 0.3, spd); fdir = yaw_to(vx, vy) if spd > 1e-4 else face_idle
    face = _angblend(face_idle, fdir, w)
    mode = kw.pop('mode', 'walk' if spd > 0.12 else 'idle')
    P.pose(t, x, y, face, mode=mode, speed=max(0.6, min(1.6, spd / 1.1)), z=z, **kw)
def animate(t):
    sh = shot_of(t) or 'S1'
    for c in CHARS: hide([c.root] + list(c.root.children_recursive), c not in SETCHARS.get(sh, []))
    hide([BIKE] + list(BIKE.children_recursive), sh != 'S4'); hide([GLASS, WATER], sh != 'S5')
    hide([g for g, *_ in TRUCKS] + [o for g, *_ in TRUCKS for o in g.children_recursive], sh != 'S3')
    hide([WT] + list(WT.children_recursive) + SPRAY + [BALL] + SM_DAY + CARS + [o for g in CARS for o in g.children_recursive], sh != 'S4'); hide(PLUME, sh != 'S5')
    night = sh in ('S1', 'S2', 'S3', 'S6')
    SUN.data.energy = 0.0 if night else (3.2 if sh == 'S4' else 1.2)
    if sh == 'S5': SUN.rotation_euler = (math.radians(84), 0, math.radians(200)); SUN.data.color = lin('#ffb070')
    else: SUN.rotation_euler = (math.radians(42), 0, math.radians(150)); SUN.data.color = (1, 1, 1)
    if _bg: _bg.inputs[1].default_value = 0.06 if night else 0.45
    explosion(t if sh in ('S1', 'S3') else 30.0)
    if sh in ('S1', 'S3'):
        # Katya at the left of the window, turning to the glow / to you / down to the street
        fc = sched(t, [(0, yaw_to(0.4, 1)), (1.0, yaw_to(0.6, 1)), (1.6, yaw_to(0.95, -0.6)), (4.1, yaw_to(0.45, 1)), (15.8, yaw_to(0.5, 1)), (17.4, yaw_to(0.9, -0.5)), (19.3, yaw_to(0.4, 1))], 0.25)
        KK = [(0.0, BX - 1.22, yNB - 0.5), (0.72, BX - 1.22, yNB - 0.5), (1.05, BX - 1.32, yNB - 0.88), (3.9, BX - 1.32, yNB - 0.88), (4.55, BX - 0.98, yNB - 0.36), (7.0, BX - 0.98, yNB - 0.38),
              (15.8, BX - 1.3, yNB - 0.8), (16.25, BX - 1.3, yNB - 0.8), (16.9, BX - 0.92, yNB - 0.46), (22.5, BX - 0.92, yNB - 0.46)]
        mover(KATYA, t, KK, fc, z=FB, panic=sched(t, [(0, 0.0), (0.8, 0.85), (1.7, 0.15), (3.6, 0.0), (15.8, 0.3), (17.0, 0.0)], 0.2), tilt=0.25 if sh == 'S3' and 17.0 < t < 17.4 else 0.0,
              reachL=sched(t, [(0, 0.0), (4.6, 0.6), (6.4, 0.0), (20.2, 0.0), (20.6, 0.55), (22.0, 0.3)], 0.35), look=0.25 * math.sin(t * 1.7))
        street_trucks(t)
        L_MOON.data.energy = 25.0 * (1 - 0.6 * ss(0.7, 1.5, t))
    if sh == 'S2':
        L_SIREN.data.energy = 900.0 * (0.5 + 0.5 * math.sin(t * 7.0)) ** 2
        L_SIREN.data.color = lin('#ff2020') if int(t * 2.3) % 2 == 0 else lin('#2a5aff')
        MK = [(7.0, KX - 0.28, yNK - 0.55), (8.5, KX - 0.28, yNK - 0.55), (9.25, KX + 0.18, yNK - 0.62), (10.7, KX + 0.18, yNK - 0.62), (11.45, KX - 0.36, yNK - 0.52), (15.8, KX - 0.36, yNK - 0.52)]
        mover(MAMA_K, t, MK, yaw_to(0.1, -1), z=FK, phone=sched(t, [(0, 0.95), (12.2, 0.95), (12.8, 0.25)], 0.4),
                    look=sched(t, [(7.0, -0.35), (7.25, 0.0), (9.4, -0.5), (10.0, 0.3), (12.3, 0.0), (13.6, 0.0), (14.0, -0.4), (14.8, 0.0)], 0.25), tilt=sched(t, [(7, 0.0), (11.6, 0.18), (12.4, 0.0)], 0.3),
              reachL=sched(t, [(7, 0.0), (12.6, 0.0), (13.0, 0.5), (15.0, 0.4)], 0.3))
    if sh == 'S4':
        mover(PETROV, t, [(24.0, SX + 1.1, 5.0), (25.7, SX + 0.55, 0.9), (35.5, SX + 0.55, 0.9)], yaw_to(-0.5, -1), reach=sched(t, [(24, 0.3), (25.8, 0.95), (34.8, 0.95)], 0.45), look=sched(t, [(24, 0.3), (24.5, 0.0), (27.6, -0.4), (28.9, 0.0), (30.0, 0.6), (31.0, 0.0), (33.5, 0.4), (34.3, 0.0)], 0.3),
                    reachL=sched(t, [(24, 0.0), (30.0, 0.0), (30.4, 0.7), (31.2, 0.0), (32.6, 0.0), (33.0, 0.4), (33.8, 0.0)], 0.25), tilt=sched(t, [(24, 0.0), (27.7, 0.25), (29.0, -0.05)], 0.3))
        NEEDLE.rotation_euler = (0, sched(t, [(24, -0.9), (26.0, -0.6), (27.9, -0.5), (29.4, 0.95), (35.5, 0.95)], 0.6) + 0.05 * math.sin(t * 23) * ss(29.0, 29.6, t), 0)
        for k, kd in enumerate(KIDS):
            a = t * (1.6 + 0.3 * k) + k * 2.1
            kx, ky = SX - 8.0 + math.sin(a) * 1.4, 11 + k * 1.3 + math.cos(a * 0.7) * 1.2
            kd.pose(t, kx, ky, a + math.pi / 2, mode='run', speed=0.8)
        BALL.location = (SX - 8.0 + math.sin(t * 2.4) * 1.8, 12 + math.cos(t * 1.9) * 1.5, 0.12 + abs(math.sin(t * 4.6)) * 1.1)
        wy = 26 - (t - 24) * 1.4; WT.location = (SX + 2.2, wy, 0); WT.rotation_euler = (0, 0, 0)
        for k, o in enumerate(SPRAY):
            u = ((t * 1.7 + k / len(SPRAY)) % 1.0); side = 1 if k % 2 else -1
            o.location = (SX + 2.2 + side * (1.3 + 2.6 * u), wy - 3.0 + 0.4 * math.sin(k), 0.9 + 1.4 * u - 2.4 * u * u); o.scale = (0.06 + 0.05 * u,) * 3
        for k, o in enumerate(SM_DAY):
            u = (k / len(SM_DAY)); r_ = 16 + 34 * u
            o.location = (SX + 420 + 60 * u * u + 6 * math.sin(t * 0.3 + k), 3200, 40 + 520 * u); o.scale = (r_, r_, r_ * 1.2)
        for k, g in enumerate(CARS):
            g.location = (SX - 2.5, 6 + k * 34 + (t - 24.0) * 7.5, 0); g.rotation_euler = (0, 0, 0)
        for k, p in enumerate(PEDS):
            d_ = 1 if k % 2 else -1; y0 = -40 + k * 23
            p.pose(t, SX + d_ * (5.2 + 0.6 * (k % 3)), y0 + d_ * (t - 24) * (1.2 + 0.25 * (k % 3)), 0.0 if d_ > 0 else math.pi, mode='walk' if k % 4 else 'run', speed=1.0)
    if sh == 'S5':
        fcL = sched(t, [(35.5, yaw_to(-0.25, -1)), (37.3, yaw_to(-0.25, -1)), (37.7, yaw_to(0.2, 1)), (39.4, yaw_to(0.2, 1)), (39.9, yaw_to(-0.3, -1))], 0.3)
        mover(MAMA_L, t, [(35.5, LX + 0.25, yNL - 0.8), (37.4, LX + 0.25, yNL - 0.8), (38.1, LX + 0.5, yNL - 0.5), (39.5, LX + 0.5, yNL - 0.5), (40.3, LX + 0.2, yNL - 0.82), (41.3, LX + 0.2, yNL - 0.82)],
              fcL, z=FL_, look=sched(t, [(35.5, 0.9), (35.8, 0.0), (36.4, 0.3), (36.9, 0.0), (38.6, 0.3), (39.2, -0.2), (40.0, 0.0)], 0.3))
        cr = sched(t, [(35.5, 1.0), (41.3, 1.0)])
        for k, sx in enumerate((-1, 1)):
            MAMA_L.arms[k].rotation_euler = (-0.85 - 0.1 * k, 0, -sx * 0.25 * cr); MAMA_L.fore[k].rotation_euler = (-1.4 * cr, 0, -sx * 1.4 * cr)
        for k, o in enumerate(PLUME):
            u = k / len(PLUME); r_ = 30 + 90 * u
            o.location = (LX + 420 + 260 * u * u + 10 * math.sin(t * 0.4 + k), 3200 + 40 * u, 60 + 620 * u); o.scale = (r_, r_, r_ * 0.9)
    if sh == 'S6':
        HINGE.rotation_euler = (0, 0, math.radians(112) * ss(42.2, 43.3, t))
        hop = 0.035 * abs(math.sin(t * 5.2)) * (1 - ss(46.2, 46.5, t))
        mover(MISHA, t, [(41.3, DX + 0.18, 1.2), (44.5, DX + 0.18, 1.2), (45.1, DX + 0.12, 0.9), (46.3, DX + 0.12, 0.9), (46.9, DX + 0.25, 1.25), (49.6, DX + 0.25, 1.25)],
              yaw_to(-0.12, -1), z=FD + hop, wave=sched(t, [(41.3, 0.0), (42.6, 0.9), (44.6, 0.9), (45.4, 0.0)], 0.35),
                   point=sched(t, [(41.3, 0.0), (44.4, 0.0), (45.0, 0.7), (46.2, 0.0)], 0.3), look=sched(t, [(41.3, 0.0), (43.0, 0.9), (43.5, 0.0), (44.8, 0.55), (45.8, 0.0), (47.2, 0.8), (47.8, 0.0), (48.6, 0.7), (49.2, 0.0)], 0.25),
                   panic=sched(t, [(41.3, 0.0), (46.3, 0.0), (46.8, 0.45), (48.6, 0.2)], 0.25))
        mover(MAMA_D, t, [(41.3, DX - 0.15, -2.45), (46.0, DX - 0.15, -2.45), (46.8, DX - 0.05, -2.2), (49.6, DX - 0.05, -2.2)], yaw_to(0.05, 1), z=FD,
              point=sched(t, [(41.3, 0.0), (46.5, 0.0), (46.8, 0.85), (48.2, 0.85), (48.6, 0.3)], 0.2), panic=sched(t, [(41.3, 0.2), (46.5, 0.4)], 0.2))

def handheld(t, amp=1.0):
    amp *= 2.4
    return Vector((0.008 * math.sin(t * 1.9) + 0.004 * math.sin(t * 4.3) + 0.002 * math.sin(t * 9.1), 0.006 * math.sin(t * 1.4 + 1), 0.007 * math.sin(t * 2.6 + 2) + 0.004 * abs(math.sin(t * 3.4)))) * amp
def shake(t, t0, dur, amp):
    if not (t0 <= t < t0 + dur): return Vector((0, 0, 0))
    e = (t - t0) / dur; a = amp * (1 - e) ** 2
    return Vector((a * math.sin(t * 61), a * 0.8 * math.sin(t * 47 + 1), a * 0.6 * math.sin(t * 53 + 2)))
def lookpath(keys, t):
    return Vector(spath(keys, t))
def head_of(P): return P.head.matrix_world.translation.copy() + Vector((0, 0, -0.03))
def set_cam(t):
    sh = shot_of(t) or 'S1'; bpy.context.view_layer.update()
    if sh == 'S1':
        lean = ss(4.8, 6.8, t)
        loc = Vector((BX + 0.05, yNB - 1.15 + 0.28 * lean, FB + 1.36 + 0.04 * lean)) + handheld(t) + shake(t, BOOM, 1.5, 0.09)
        far = lookpath([(0.0, BX + 0.25, yNB + 30, FB + 1.0), (0.7, BX + 0.35, yNB + 30, FB + 1.3), (1.4, BX + 0.4, yNB + 30, FB + 1.6), (4.25, BX + 0.5, yNB + 30, FB + 1.6), (7.0, BX + 0.6, yNB + 30, FB + 1.9)], t)
        wK = sched(t, [(0, 0.0), (1.45, 0.0), (1.65, 1.0), (4.05, 1.0), (4.3, 0.0)], 0.18)
        lk = far.lerp(head_of(KATYA), wK)
        CAM.data.lens = 17.5
        fists = [('w', (BX - 0.24, yNB - 0.3, FB + BWIN[2] + 0.06)), ('w', (BX + 0.26, yNB - 0.3, FB + BWIN[2] + 0.06))]
    elif sh == 'S3':
        lean = ss(15.8, 16.6, t) * (1 - ss(17.3, 17.6, t)) + ss(19.6, 20.2, t)
        loc = Vector((BX + 0.12, yNB - 0.74 + 0.16 * lean, FB + 1.45 + 0.05 * lean)) + handheld(t, 1.2)
        tr = TRUCKS[0][0].location.copy() + Vector((0, 4.0, 1.5)); tr.y = min(tr.y, yNB + 160)
        wK = sched(t, [(15.8, 0.0), (17.35, 0.0), (17.6, 1.0), (19.35, 1.0), (19.6, 0.0)], 0.18)
        lk = tr.lerp(head_of(KATYA), wK)
        CAM.data.lens = 17.5
        fists = [('w', (BX - 0.2, yNB - 0.27, FB + BWIN[2] + 0.06)), ('w', (BX + 0.3, yNB - 0.27, FB + BWIN[2] + 0.06))]
    elif sh == 'S2':
        up = ss(12.6, 13.3, t)
        loc = Vector((KX + 0.05, -1.05 - 0.12 * up, FK + 1.15 + 0.42 * up)) + handheld(t)
        cup = Vector((KX + 0.25, -0.15, FK + 0.82)); win = Vector((KX + 0.75, yNK, FK + 1.5))
        mama = head_of(MAMA_K)
        wC = sched(t, [(7, 0.0), (8.35, 0.0), (8.5, 1.0), (8.95, 1.0), (9.1, 0.0)], 0.12)
        wW = sched(t, [(7, 0.0), (10.3, 0.0), (10.45, 1.0), (11.3, 1.0), (11.5, 0.0), (14.1, 0.0), (14.25, 1.0), (14.75, 1.0), (14.95, 0.0)], 0.13)
        lk = mama.lerp(cup, wC).lerp(win, wW)
        CAM.data.lens = 16.5
        Pw = [Vector((KX - 0.22, -0.2, FK + 0.86)), Vector((KX + 0.2, -0.18, FK + 0.86))]
        fists = [('v', Pw[0].lerp(cam_local((-0.3, -0.38, -0.55)), up)), ('v', Pw[1].lerp(cam_local((0.3, -0.38, -0.55)), up))]
    elif sh == 'S4':
        ride = ss(24.0, 26.0, t)
        loc = Vector((SX - 0.4, L(-14.0, -1.05, ride), 1.62)) + handheld(t) + Vector((0.02 * math.sin(t * 4.5) * (1 - ride), 0, 0.018 * abs(math.sin(t * 9)) * (1 - ride)))
        pet = head_of(PETROV); dosi = DOSI.matrix_world.translation.copy()
        smoke = Vector((SX + 420, 3200, 380)); kids = Vector((SX - 8.0, 12.0, 0.9)); wtk = WT.location.copy() + Vector((0, 0, 1.6)); ahead = Vector((SX, 30, 1.6))
        lk = ahead.lerp(pet, ss(24.4, 24.9, t))
        for (a0, a1, b0, b1, tgt) in ((26.3, 26.45, 26.85, 27.0, kids), (27.8, 27.95, 29.5, 29.7, dosi), (30.0, 30.12, 30.95, 31.1, smoke), (31.25, 31.4, 31.85, 32.0, kids),
                                      (33.55, 33.7, 34.15, 34.3, wtk)):
            lk = lk.lerp(tgt, ss(a0, a1, t) * (1 - ss(b0, b1, t)))
        CAM.data.lens = 17.5
        fists = [('c', (-0.27, -0.36, -0.6)), ('c', (0.27, -0.36, -0.6))]
    elif sh == 'S5':
        loc = Vector((LX - 0.1, -0.95, FL_ + 1.55)) + handheld(t)
        mama = head_of(MAMA_L); tv = Vector((LX + 1.35, 1.2, FL_ + 0.85)); plume = Vector((LX + 600, 3200, 500))
        lk = mama.lerp(tv, ss(36.4, 36.55, t) * (1 - ss(36.95, 37.1, t))).lerp(plume, ss(38.25, 38.45, t) * (1 - ss(39.5, 39.7, t)))
        CAM.data.lens = 17.5
        low = ss(37.2, 39.4, t)
        fists = [('c', (-0.34, -0.36, -0.6)), ('c', (0.2, L(-0.12, -0.42, low), -0.45))]
    else:  # S6
        loc = Vector((DX + 0.05, -1.25, FD + 1.6)) + handheld(t, 1.3) + shake(t, 46.25, 0.9, 0.05)
        door = Vector((DX + 0.1, 0.0, FD + 1.45)); misha = head_of(MISHA); mama = head_of(MAMA_D)
        lk = door.lerp(misha, ss(42.3, 42.6, t))
        back = ss(46.45, 46.72, t) * (1 - ss(48.05, 48.32, t))
        if back > 0:   # whip round to Mama behind you, then back to Misha (rotate the look about the camera)
            ang = math.pi * back
            d0 = (lk - loc); d1 = (mama - loc)
            yaw0 = math.atan2(d0.y, d0.x); yaw1 = math.atan2(d1.y, d1.x)
            dyaw = (yaw1 - yaw0 + math.pi) % (2 * math.pi) - math.pi
            if dyaw > 0: dyaw -= 2 * math.pi        # turn over the left shoulder
            yaw = yaw0 + dyaw * back; zt = L(d0.z, d1.z, back); r = 2.0
            lk = loc + Vector((math.cos(yaw) * r, math.sin(yaw) * r, zt * r / max(0.5, d0.length)))
        CAM.data.lens = 17.5
        fists = [('c', (-0.38, -0.36, -0.58)), ('w', tuple(HANDLE.matrix_world.translation + Vector((0.0, -0.05, -0.02)))) if t < 42.75 else ('c', (0.3, L(-0.3, -0.5, ss(42.75, 43.5, t)), -0.5))]
    CAM.location = loc; e = look_at(loc, lk)
    e.x += 0.022 * math.sin(t * 1.1) + 0.011 * math.sin(t * 2.7 + 1); e.z += 0.03 * math.sin(t * 0.8 + 1) + 0.014 * math.sin(t * 2.3)   # eyes never sit still
    CAM.rotation_euler = e
    bpy.context.view_layer.update()
    # POV arms: elbow behind/below the camera, wrist at the target
    for a, (mode, p) in zip(ARMS, fists):
        P = p if mode == 'v' else (Vector(p) if mode == 'w' else cam_local(p))
        E = cam_local((a['side'] * 0.34, -0.62, -0.05))
        place_arm(a, P, E)
    if sh == 'S4':
        BIKE.location = cam_local((0, -0.36, -0.58)); BIKE.rotation_euler = CAM.rotation_euler.copy(); BIKE.rotation_euler.x -= math.pi / 2
    if sh == 'S5':
        fr = ARMS[1]['fist'].matrix_world.translation if False else ARMS[1]['fist'].location
        GLASS.location = Vector(fr) + Vector((0, 0, 0.07)); WATER.location = Vector(fr) + Vector((0, 0, 0.055))
    return loc

# ================================================================== collision check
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
        # POV fists must not sink into the sill/table/door: wrist point vs geometry
        for a in ARMS:
            fp = a['fist'].matrix_world.translation; h = tr.find_nearest(fp)
            if h[0] is not None and h[3] < 0.025 and sh in ('S1', 'S2', 'S3'):
                # resting on a surface is fine as long as the centre is above it
                if (fp - h[0]).dot(h[1]) < 0: bad.append((f, sh, 'fist_inside', round(h[3], 3)))
        prev = p.copy(); prevshot = sh
    return bad

# ================================================================== main
if __name__ == '__main__' and not os.environ.get('NORUN'):
    out = ARGS[0] if ARGS else '/tmp/fch/'
    a = int(ARGS[1]) if len(ARGS) > 1 else 0; b = int(ARGS[2]) if len(ARGS) > 2 else int(49.6 * FPS)
    step = int(ARGS[3]) if len(ARGS) > 3 else 1
    os.makedirs(out, exist_ok=True)
    if os.environ.get('MP4'):
        _last = [0.0]
        def _h(scene, *args):
            v = scene.frame_current / FPS; NOWV[0] = v
            if not shot_of(v): v = _last[0] if v < 24.0 else 24.0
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
