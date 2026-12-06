"""Shared core for the PovInTime Chernobyl 3D toon episodes (Parts 2+). An episode script sets LINES_FILE, SHOTS, then execs this file,
builds its sets/characters, defines animate(t) and set_cam(t) -> (loc, lk, fists), SETCHARS, FISTCHK, END_T, then calls post_build() and run_main()."""
import os
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, 'pombase.py')).read()
_src = _src.replace("LINES = json.load(open(os.path.join(HERE, 'pp%dlines.json' % PART)))", "LINES = json.load(open(os.path.join(HERE, LINES_FILE)))")
_src = _src.replace("_WF = os.path.join(HERE, 'pp%dwarp.json' % PART)", "_WF = os.path.join(HERE, 'pch1warp_none.json')")
__file__ = os.path.join(_here, 'pombase.py')
exec(_src)
HERE = _here
import bpy, math, json
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

def shot_of(v):
    for n, a, b in SHOTS:
        if a <= v < b: return n
    return None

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
    if any(md.name.startswith('ol') and md.type == 'SOLIDIFY' for md in o.modifiers): return   # never double-hull (flips the shell to black)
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
SLEEVE = globals().get('SLEEVE_C', '#2c58b0'); CUFF = globals().get('CUFF_C', '#24489a'); SKIN_Y = globals().get('SKIN_C', '#f0c4a0')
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
def shot_of(v):
    for n, a, b in SHOTS:
        if a <= v < b: return n
    return None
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
def facade_with_hole(cx, y, fl, win, img, W_=60.0, H_=30.0):
    x0, x1, z0, z1 = win
    box('fac', (W_ / 2 + x0, 0.4, H_), (cx + (-W_ / 2 + x0) / 2, y, H_ / 2), '#ffffff', img=img, tile=12.0)
    box('fac', (W_ / 2 - x1, 0.4, H_), (cx + (x1 + W_ / 2) / 2, y, H_ / 2), '#ffffff', img=img, tile=12.0)
    box('fac', (x1 - x0, 0.4, fl + z0), (cx + (x0 + x1) / 2, y, (fl + z0) / 2), '#ffffff', img=img, tile=12.0)
    box('fac', (x1 - x0, 0.4, H_ - fl - z1), (cx + (x0 + x1) / 2, y, (fl + z1 + H_) / 2), '#ffffff', img=img, tile=12.0)
DARKBG = 0.03
# ================================================================== shared props
def dog(name, col='#c8904a', col2='#f0e0c8'):
    """Bublik: low-poly mutt. Returns dict with root + parts for run/wag/sit animation."""
    g = empty(name); body = empty(name + 'b', (0, 0, 0.36), g)
    sphere(name + 'torso', (0.13, 0.30, 0.14), (0, 0, 0), col, body, seg=14, ring=8)
    sphere(name + 'chest', (0.11, 0.08, 0.10), (0, -0.22, -0.03), col2, body, seg=10, ring=6)
    hd = empty(name + 'h', (0, -0.33, 0.13), body)
    sphere(name + 'skull', (0.10, 0.11, 0.095), (0, 0, 0), col, hd, seg=14, ring=8)
    sphere(name + 'snout', (0.05, 0.08, 0.045), (0, -0.10, -0.03), col2, hd, seg=10, ring=6)
    sphere(name + 'nosetip', (0.022, 0.018, 0.016), (0, -0.175, -0.01), '#1a1410', hd, seg=8, ring=5)
    for sx in (-1, 1):
        sphere(name + 'eye', (0.018, 0.012, 0.02), (sx * 0.045, -0.085, 0.03), '#1a1410', hd, seg=8, ring=5)
        sphere(name + 'ear', (0.035, 0.02, 0.07), (sx * 0.075, 0.01, 0.06), '#7a4a22', hd, seg=8, ring=5)
    legs = []
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        hp = empty(name + 'hp', (sx * 0.075, sy * 0.19, -0.06), body)
        cyl(name + 'leg', 0.03, 0.30, (0, 0, -0.15), col, hp, verts=8); sphere(name + 'paw', (0.035, 0.045, 0.025), (0, -0.015, -0.30), col2, hp, seg=8, ring=5)
        legs.append(hp)
    tl = empty(name + 'tl', (0, 0.29, 0.06), body); cyl(name + 'tail', 0.022, 0.2, (0, 0.06, 0.08), col, tl, rot=(-0.7, 0, 0), verts=8)
    return dict(root=g, body=body, head=hd, legs=legs, tail=tl)
def dog_pose(D, t, x, y, face, z=0.0, run=0.0, wag=1.0, look=0.0, up=0.0, sit=0.0):
    D['root'].location = (x, y, z); D['root'].rotation_euler = (0, 0, face)
    ph = t * 2 * math.pi * 2.6
    for k, hp in enumerate(D['legs']):
        a = math.sin(ph + (0 if k in (0, 3) else math.pi)) * 0.8 * run
        if sit and k >= 2: a = -1.3 * sit
        hp.rotation_euler = (a, 0, 0)
    D['body'].location.z = 0.36 + abs(math.sin(ph)) * 0.05 * run - 0.08 * sit
    D['body'].rotation_euler = (-0.45 * sit, 0, 0)
    D['tail'].rotation_euler = (0, 0, 0.6 * math.sin(t * 14) * wag)
    D['head'].rotation_euler = (0.35 * up + 0.4 * sit, 0, look)
def heli(name):
    """Mi-8 style transport helicopter with a slung net bag; returns (root, rotor, bag)"""
    g = empty(name)
    sphere(name + 'fus', (1.4, 4.2, 1.6), (0, 0, 0), '#4e5a3a', g, seg=16, ring=8)
    sphere(name + 'nose', (1.2, 1.2, 1.1), (0, -3.6, -0.2), '#9ab0c0', g, seg=12, ring=6)
    cyl(name + 'boom', 0.35, 7.5, (0, 7.2, 0.6), '#4e5a3a', g, rot=(math.pi / 2 - 0.08, 0, 0), verts=10)
    box(name + 'fin', (0.15, 1.2, 2.0), (0, 10.6, 1.4), '#4e5a3a', g)
    sphere(name + 'star', (0.05, 0.5, 0.5), (1.38, 0.5, 0.2), '#c82020', g, seg=8, ring=5); sphere(name + 'star2', (0.05, 0.5, 0.5), (-1.38, 0.5, 0.2), '#c82020', g, seg=8, ring=5)
    cyl(name + 'mast', 0.25, 0.8, (0, 0, 1.9), '#2a2a2a', g, verts=8)
    rot = empty(name + 'rot', (0, 0, 2.35), g)
    for k in range(5): box(name + 'blade', (0.5, 10.5, 0.06), (0, 5.25, 0), '#1c1c1c', empty(name + 'bh%d' % k, (0, 0, 0), rot)) if False else None
    for k in range(5):
        h_ = empty(name + 'bh%d' % k, (0, 0, 0), rot); h_.rotation_euler = (0, 0, k * math.tau / 5)
        box(name + 'blade', (0.5, 10.5, 0.06), (0, 5.25, 0), '#1c1c1c', h_)
    cyl(name + 'rope', 0.04, 6.0, (0, 0, -4.4), '#2a2a2a', g, verts=6)
    bag = sphere(name + 'bag', (1.1, 1.1, 1.0), (0, 0, -7.6), '#8a7a5a', g, seg=10, ring=6)
    return g, rot, bag
def bus(name, col='#e8c24a', stripe='#c83a2a', parent=None):
    """LAZ/Ikarus-style city bus exterior; origin at ground centre, front toward -Y"""
    g = empty(name, (0, 0, 0), parent)
    box(name + 'body', (2.5, 11.0, 2.4), (0, 0, 1.75), col, g, bevel=0.15)
    box(name + 'stripe', (2.54, 10.6, 0.25), (0, 0, 1.25), stripe, g)
    for sx in (-1, 1):
        box(name + 'win', (0.04, 9.4, 0.85), (sx * 1.26, 0.3, 2.3), '#2a3644', g)
        for yy in (-3.6, 3.4): cyl(name + 'wh', 0.5, 0.36, (sx * 1.12, yy, 0.5), '#1a1a1a', g, rot=(0, math.pi / 2, 0))
    box(name + 'wind', (2.2, 0.05, 1.1), (0, -5.51, 2.2), '#3a4a5a', g)
    box(name + 'roofc', (2.2, 10.0, 0.12), (0, 0, 2.98), '#f0ece0', g)
    for sx in (-1, 1): sphere(name + 'lamp', (0.14, 0.05, 0.14), (sx * 0.85, -5.52, 1.0), '#fff2c0', g, emit=3.0, seg=8, ring=5)
    return g
def apc(name):
    g = empty(name)
    box(name + 'hull', (2.8, 7.4, 1.5), (0, 0, 1.55), '#4a5636', g, bevel=0.2); box(name + 'nose', (2.6, 1.6, 0.9), (0, -4.1, 1.2), '#4a5636', g, rot=(0.5, 0, 0))
    cyl(name + 'tur', 0.6, 0.5, (0, -0.8, 2.5), '#3e4a2e', g, verts=14); cyl(name + 'gun', 0.07, 1.6, (0, -1.7, 2.55), '#2a2a2a', g, rot=(math.pi / 2, 0, 0), verts=8)
    for sx in (-1, 1):
        for yy in (-2.6, -0.9, 0.9, 2.6): cyl(name + 'wh', 0.55, 0.4, (sx * 1.45, yy, 0.55), '#1a1a1a', g, rot=(0, math.pi / 2, 0))
    return g
def soldier(name):
    P = Person(name, skin='#e8b894', top='#5a6440', legs='#4a5236', hair='#3d2617', hairstyle='short', jacket='#5a6440', h=1.0)
    box(name + 'pilotka', (0.2, 0.36, 0.1), (0, 0.0, 0.19), '#4e5838', P.head, bevel=0.03)
    sphere(name + 'resp', (0.085, 0.06, 0.07), (0, -0.19, -0.06), '#f0f0ea', P.head, seg=10, ring=6)
    box(name + 'belt', (0.42, 0.26, 0.06), (0, 0, 0.12), '#3a2a1a', P.torso)
    return P
def ash_flakes(n, name='ash'):
    fl = [sphere(name, (0.024, 0.024, 0.008), (0, 0, 0), '#d8d4cc', dyn=True, emit=1.4, seg=6, ring=4) for k in range(n)]
    for o in fl: NOLINE.add(o.name)
    return fl
def ash_update(fl, t, center, spread=4.0, top=4.0, fall=0.35):
    cx, cy, cz = center
    for k, o in enumerate(fl):
        r = random.Random(k * 7919)
        u = ((t * fall / top) + r.random()) % 1.0
        o.location = (cx + r.uniform(-spread, spread) + 0.3 * math.sin(t * 0.9 + k), cy + r.uniform(-spread * 0.6, spread), cz + top - u * top * 1.2)
        o.rotation_euler = (t * 2 + k, t * 1.3 + k, 0)
def fire_glow(px, py, beam=True, name='fg'):
    """steady burning reactor at night: orange core glow, faint blue ionised-air beam, lit smoke"""
    G = sphere(name + 'core', (110, 110, 60), (px, py, 50), '#ff5a14', dyn=True, emit=10.0, seg=14, ring=8)
    B = cyl(name + 'beam', 22.0, 900.0, (px, py, 500), '#6ab8ff', dyn=True, static=False, emit=5.0, verts=20) if beam else None
    SM = [sphere(name + 'smk', (1, 1, 1), (px, py, 0), R.choice(['#7a3418', '#5a2a14', '#3a2622']), dyn=True, emit=1.4, seg=12, ring=8) for k in range(14)]
    for o in [G] + ([B] if B else []) + SM: NOLINE.add(o.name)
    return dict(G=G, B=B, SM=SM, px=px, py=py)
def fire_update(F, t):
    F['G'].scale = (1 + 0.06 * math.sin(t * 5.1), 1 + 0.06 * math.sin(t * 4.3), 1 + 0.1 * math.sin(t * 6.7))
    if F['B']: F['B'].scale = (1 + 0.15 * math.sin(t * 3.7), 1 + 0.15 * math.sin(t * 3.7), 1.0)
    for k, o in enumerate(F['SM']):
        u = ((t * 0.04 + k / len(F['SM'])) % 1.0); r_ = 90 + 200 * u
        o.location = (F['px'] + 260 * u * (1 + k % 3) + 30 * math.sin(k), F['py'] + 40 * math.cos(k * 2.3), 150 + 1100 * u); o.scale = (r_, r_, r_ * 0.75)

def hide(objs, h):
    for o in objs:
        o.hide_render = h; o.hide_viewport = h
def sched(t, keys, ease=0.3):
    v = keys[0][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if t >= tb: v = vb
        elif t >= ta: v = L(va, vb, ss(tb - ease, tb, t)) if tb - ta > ease else L(va, vb, ss(ta, tb, t)); break
    return v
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
def finish_cam(t, loc, lk, fists, wob=1.0):
    CAM.location = loc; e = look_at(loc, lk)
    e.x += wob * (0.022 * math.sin(t * 1.1) + 0.011 * math.sin(t * 2.7 + 1)); e.z += wob * (0.03 * math.sin(t * 0.8 + 1) + 0.014 * math.sin(t * 2.3))
    CAM.rotation_euler = e; bpy.context.view_layer.update()
    for a, (mode, p) in zip(ARMS, fists):
        if mode == 'hide':
            for k_ in ('fa', 'cuff', 'fist', 'knk'): a[k_].location = (0, 0, -9999)
            continue
        P = p if mode == 'v' else (Vector(p) if mode == 'w' else cam_local(p))
        place_arm(a, P, cam_local((a['side'] * 0.34, -0.62, -0.05)))
    return loc
def post_build(dyn_objs, outline_extra=()):
    finalize_batches()
    DYN = set(o.name for o in dyn_objs) | set(a['fa'].name for a in ARMS)
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or o.name.startswith('batch_') or o.name.startswith('dome') or o.name in DYN: continue
        if any(k in o.name for k in ('eyew', 'iris', 'mouth', 'jaw', 'lip')): NOLINE.add(o.name)
        if any(k in o.name for k in ('eyew', 'iris', 'mouth')): continue
        sc = Vector(o.scale)
        if (sc - Vector((1, 1, 1))).length < 1e-6: continue
        o.data = o.data.copy(); o.data.transform(Matrix.Diagonal((sc.x, sc.y, sc.z, 1.0))); o.scale = (1, 1, 1)
        for md in o.modifiers:
            if md.type == 'BEVEL': md.width *= (sc.x + sc.y + sc.z) / 3
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and 'jaw' in o.name: o.hide_render = True; o.hide_viewport = True; o.scale = (0.001, 0.001, 0.001)
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or o.name in NOLINE or o.name in DYN or o.name.startswith('dome') or o.name.startswith('pov_'): continue
        outline(o, 0.022 if o.name.startswith('batch_') else 0.009)
    for a in ARMS:
        for k_ in ('cuff', 'fist', 'knk'): outline(a[k_], 0.004)
        outline(a['fa'], 0.004 / 0.052)
    for g in outline_extra:
        for o in g.children_recursive: outline(o, 0.004)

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
                if (hw - p).length < 0.32: bad.append((f, sh, 'body:' + per.name, round((hw - p).length, 2), tuple(round(c, 2) for c in p)))
        # POV fists must not sink into the sill/table/door: wrist point vs geometry
        for a in ARMS:
            fp = a['fist'].matrix_world.translation; h = tr.find_nearest(fp)
            if h[0] is not None and h[3] < 0.025 and sh in FISTCHK:
                # resting on a surface is fine as long as the centre is above it
                if (fp - h[0]).dot(h[1]) < 0: bad.append((f, sh, 'fist_inside', round(h[3], 3)))
        # NPCs: walking through walls, through each other, or jumping (teleporting) between frames
        if os.environ.get('NPCCHECK'):
            ppl = [per for per in SETCHARS.get(sh, []) if not per.root.hide_render]
            for per in SETCHARS.get(sh, []):
                if per.root.hide_render: _NPCPREV.pop(per.name, None)   # hidden (off-screen wrap) -> no jump check on re-entry
            tors = {per.name: per.torso.matrix_world.translation.copy() for per in ppl}
            for per in ppl:
                tp = tors[per.name]
                if getattr(per, 'nowall', False): zoffs = ()
                else: zoffs = ((0.35,) if getattr(per, 'sitting', False) else ((0.0,) if per.kid else (0.0, -0.45)))
                for zoff in zoffs:   # seated: probe the chest, not the seat
                    q = tp + Vector((0, 0, zoff)); h = tr.find_nearest(q)
                    if h[0] is not None and h[3] < 0.16: bad.append((f, sh, 'npc_wall:' + per.name, round(h[3], 2), tuple(round(c, 2) for c in q), tuple(round(c, 2) for c in h[0]))); break
                lp_ = _NPCPREV.get(per.name)
                if lp_ is not None and lp_[0] == sh and f - lp_[1] > 0:
                    sp = (tp - lp_[2]).length / ((f - lp_[1]) / FPS)
                    if sp > 9.0 and not getattr(per, 'riding', False): bad.append((f, sh, 'npc_jump:' + per.name, round(sp, 1), tuple(round(c, 2) for c in tp)))
                _NPCPREV[per.name] = (sh, f, tp)
            names = list(tors); _PBYN = {per.name: per for per in ppl}
            for i in range(len(names)):
                for j in range(i + 1, len(names)):
                    d = (tors[names[i]] - tors[names[j]]); d.z = 0
                    if d.length < 0.38 and not (getattr(_PBYN[names[i]], 'riding', False) and getattr(_PBYN[names[j]], 'riding', False)): bad.append((f, sh, 'npc_overlap:%s/%s' % (names[i], names[j]), round(d.length, 2), tuple(round(c, 2) for c in tors[names[i]])))
        prev = p.copy(); prevshot = sh
    return bad
_NPCPREV = {}
def run_main():
    if not (__name__ == '__main__' and not os.environ.get('NORUN')): return
    out = ARGS[0] if ARGS else '/tmp/fch/'
    a = int(ARGS[1]) if len(ARGS) > 1 else 0; b = int(ARGS[2]) if len(ARGS) > 2 else int(END_T * FPS)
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
    if os.environ.get('STILLS'): frames = [int(round(float(x) * FPS)) for x in os.environ['STILLS'].split(',')]
    else: frames = [f for f in range(a, b, step) if shot_of(f / FPS)]
    if os.environ.get('CHECK'):
        bad = check(frames)
        print('COLLISION_CHECK', len(frames), 'frames', len(bad), 'problems')
        import collections
        print('BYKIND', collections.Counter((x[1], x[2].split(':')[0]) for x in bad))
        for x in bad[:int(os.environ.get('BADN', '120'))]: print('BAD', x)
        _seen = {}
        for x in bad:
            k_ = (x[1], x[2]); _seen.setdefault(k_, []).append(x)
        for k_, v_ in _seen.items(): print('GROUP', k_, len(v_), 'first', v_[0][0], v_[0][3:], 'last', v_[-1][0], v_[-1][3:])
        sys.exit(0)
    import time
    for f in frames:
        fp = os.path.join(out, 'f_%05d.png' % f)
        if os.path.exists(fp): continue
        t0 = time.time(); v = f / FPS; NOWV[0] = v
        animate(v); set_cam(v); S.render.filepath = fp
        bpy.ops.render.render(write_still=True); print('FRAME', f, round(time.time() - t0, 2), flush=True)
