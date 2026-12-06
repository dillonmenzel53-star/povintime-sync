"""POV Pompeii AD 79 — shared base (setup, materials, batching, people). Lucius the baker (fictional).
Usage: blender -b --factory-startup -P s911.py -- OUTDIR START END [STEP]
  env ENGINE = WORKBENCH (default, CPU) | EEVEE | CYCLES (GPU on an RTX PC)
  env RES    = 720x1280 (default)
  env CHECK  = 1 -> only run the camera-collision check, render nothing
Video time v (seconds) == frame / 30. Every frame renders a full RGBA image; the sky is composited behind alpha later.
"""
import bpy, bmesh, math, json, os, sys, random
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.environ.get('ENGINE', 'WORKBENCH').upper()
RES = [int(x) for x in os.environ.get('RES', '720x1280').split('x')]
FPS = 30
R = random.Random(79)

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.resolution_x, S.render.resolution_y = RES
S.render.film_transparent = True
S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.image_settings.compression = 15
S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'
W0 = bpy.data.worlds.new('w'); S.world = W0
if ENGINE == 'WORKBENCH':
    S.render.engine = 'BLENDER_WORKBENCH'
    sh = S.display.shading
    sh.light = 'STUDIO'; sh.studio_light = 'rim.sl'; sh.color_type = 'TEXTURE'
    sh.show_shadows = True; sh.shadow_intensity = 0.42
    sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.cavity_ridge_factor = 0.5; sh.cavity_valley_factor = 0.8
    sh.curvature_ridge_factor = 0.4; sh.curvature_valley_factor = 0.6
    sh.show_specular_highlight = True
    S.display.shadow_focus = 0.15; S.display.light_direction = (0.45, -0.35, 0.82)
    S.display.render_aa = '8'
    S.view_settings.exposure = 0.9
    W0.color = (0.5, 0.6, 0.75)
else:
    S.render.engine = 'BLENDER_EEVEE' if ENGINE == 'EEVEE' else 'CYCLES'
    W0.use_nodes = True
    bg = W0.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.55, 0.72, 0.95, 1); bg.inputs[1].default_value = 0.9
    if ENGINE == 'EEVEE':
        S.eevee.taa_render_samples = int(os.environ.get('SAMPLES', '48'))
        try: S.eevee.use_raytracing = True
        except Exception: pass
    else:
        S.cycles.samples = 96; S.cycles.use_denoising = True
        prefs = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('OPTIX', 'CUDA'):
            try:
                prefs.compute_device_type = kind; prefs.get_devices()
                for d in prefs.devices: d.use = True
                S.cycles.device = 'GPU'; break
            except Exception: continue
    S.view_settings.view_transform = 'AgX'
    for lk in ('AgX - Punchy', 'Punchy', 'None'):
        try: S.view_settings.look = lk; break
        except Exception: pass
    S.render.film_transparent = False
    AZ, EL = math.radians(140), math.radians(48)
    SUND = Vector((math.sin(AZ) * math.cos(EL), math.cos(AZ) * math.cos(EL), math.sin(EL)))
    nt = W0.node_tree; sky = nt.nodes.new('ShaderNodeTexSky')
    for st in ('MULTIPLE_SCATTERING', 'SINGLE_SCATTERING', 'NISHITA', 'HOSEK_WILKIE'):
        try: sky.sky_type = st; break
        except Exception: continue
    try:
        sky.sun_elevation = EL; sky.sun_rotation = math.atan2(SUND.x, SUND.y) * -1 + math.pi / 2
        sky.altitude = 30; sky.air_density = 1.2; sky.dust_density = 0.15
    except Exception: pass
    nt.links.new(sky.outputs['Color'], bg.inputs[0]); bg.inputs[1].default_value = 0.35
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 50)); sun = bpy.context.object
    for k_, v_ in (('shadow_maximum_resolution', 0.0005), ('use_shadow_jitter', True), ('shadow_jitter_overblur', 0.3)):
        try: setattr(sun.data, k_, v_)
        except Exception: pass
    sun.data.energy = 3.0; sun.rotation_euler = SUND.to_track_quat('Z', 'Y').to_euler(); sun.data.angle = math.radians(1.0)

# ------------------------------------------------------------------ materials
_mats = {}
def lin(c):
    if isinstance(c, str):
        h = c.lstrip('#'); c = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        return tuple(x ** 2.2 for x in c)
    return c
def mat(color, rough=0.6, metal=0.0, emit=0.0, img=None, tile=0.0):
    rgb = lin(color); key = (tuple(round(c, 3) for c in rgb), rough, metal, emit, img, tile)
    if key in _mats: return _mats[key]
    m = bpy.data.materials.new('m%d' % len(_mats)); m.diffuse_color = (*rgb, 1); m.roughness = rough; m.metallic = metal
    m.use_nodes = True
    nt = m.node_tree; p = nt.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*rgb, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if emit:
        p.inputs['Emission Color'].default_value = (*rgb, 1); p.inputs['Emission Strength'].default_value = emit
    if img:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(HERE, 'tex', img), check_existing=True)
        if tile:
            tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / tile,) * 3
            nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
            t.projection = 'BOX'; t.projection_blend = 0.3
        if color != '#ffffff':
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
            nt.links.new(t.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (*[min(1, c * 1.0) for c in rgb], 1)
            nt.links.new(mx.outputs[2], p.inputs['Base Color'])
        else:
            nt.links.new(t.outputs['Color'], p.inputs['Base Color'])
        nt.nodes.active = t
    _mats[key] = m; return m

STATIC = []   # objects used for the camera collision check
# ---- static geometry is batched into one mesh per material (thousands of boxes -> a few hundred draw calls)
BATCH = {}
def _batch_add(kind, m, matrix, static, smooth):
    key = (m.name, static)
    if key not in BATCH: BATCH[key] = [bmesh.new(), m, static]
    bm = BATCH[key][0]
    if kind == 'cube': r = bmesh.ops.create_cube(bm, size=1.0, matrix=matrix)
    elif kind == 'sph': r = bmesh.ops.create_uvsphere(bm, u_segments=smooth[1], v_segments=smooth[2], radius=1.0, matrix=matrix)
    elif kind == 'cyl': r = bmesh.ops.create_cone(bm, cap_ends=True, segments=smooth[1], radius1=1, radius2=1, depth=1, matrix=matrix)
    elif kind == 'cone': r = bmesh.ops.create_cone(bm, cap_ends=True, segments=smooth[1], radius1=1, radius2=0, depth=1, matrix=matrix)
    if smooth[0]:
        vs = set(r['verts'])
        for f in bm.faces:
            if f.verts[0] in vs and (kind == 'sph' or len(f.verts) == 4): f.smooth = True
def _mtx(loc, rot, scale): return Matrix.LocRotScale(Vector(loc), Euler(rot), Vector(scale))
def finalize_batches():
    for (mn, static), (bm, m, st) in BATCH.items():
        me = bpy.data.meshes.new('batch'); bm.to_mesh(me); bm.free(); me.materials.append(m)
        o = bpy.data.objects.new('batch_' + mn, me); link(o, None, st)
    BATCH.clear()

def link(o, parent=None, static=False):
    bpy.context.collection.objects.link(o)
    if parent: o.parent = parent
    if static and parent is None: STATIC.append(o)
    return o
def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); o.location = loc; return link(o, parent)

def _mesh_from_bm(name, bm, smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return me
_cube = None
def cube_mesh():
    global _cube
    if _cube is None:
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); _cube = _mesh_from_bm('cube', bm)
    return _cube
def box(name, size, loc, color, parent=None, rot=(0, 0, 0), static=None, bevel=0.0, dyn=False, **mk):
    if parent is None and not dyn and not bevel:
        _batch_add('cube', mat(color, **mk), _mtx(loc, rot, size), static if static is not None else True, (False,)); return None
    me = cube_mesh()
    if bevel:
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        me = _mesh_from_bm(name, bm)
    o = bpy.data.objects.new(name, me); o.location = loc; o.scale = size; o.rotation_euler = rot
    if me is cube_mesh():
        o.data.materials.clear() if False else None
        if not o.data.materials: o.data.materials.append(None)
        o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat(color, **mk)
    else:
        me.materials.append(mat(color, **mk))
        md = o.modifiers.new('bv', 'BEVEL'); md.width = bevel; md.segments = 2; md.limit_method = 'NONE'
        for p in me.polygons: p.use_smooth = True
    return link(o, parent, static if static is not None else parent is None)
_sph = {}
def sphere(name, radii, loc, color, parent=None, seg=18, ring=10, static=False, dyn=False, **mk):
    if parent is None and not dyn:
        _batch_add('sph', mat(color, **mk), _mtx(loc, (0, 0, 0), radii), static, (True, seg, ring)); return None
    key = (seg, ring)
    if key not in _sph:
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1.0); _sph[key] = _mesh_from_bm('sph', bm, True)
    o = bpy.data.objects.new(name, _sph[key]); o.location = loc; o.scale = radii
    if not o.data.materials: o.data.materials.append(None)
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat(color, **mk)
    return link(o, parent, static)
_cyl = {}
def cyl(name, r, depth, loc, color, parent=None, rot=(0, 0, 0), verts=14, static=None, dyn=False, **mk):
    if parent is None and not dyn:
        _batch_add('cyl', mat(color, **mk), _mtx(loc, rot, (r, r, depth)), static if static is not None else True, (True, verts)); return None
    if verts not in _cyl:
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=1, radius2=1, depth=1)
        me = _mesh_from_bm('cyl', bm)
        for p in me.polygons: p.use_smooth = len(p.vertices) == 4
        _cyl[verts] = me
    o = bpy.data.objects.new(name, _cyl[verts]); o.location = loc; o.scale = (r, r, depth); o.rotation_euler = rot
    if not o.data.materials: o.data.materials.append(None)
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat(color, **mk)
    return link(o, parent, static if static is not None else parent is None)
def capsule(name, r, length, top, color, parent=None, rz=None):
    """limb segment hanging down from `top` (local), length to next joint"""
    rz = rz or r
    cyl(name + 'c', r, length, (top[0], top[1], top[2] - length / 2), color, parent)
    sphere(name + 's', (r, r, rz), (top[0], top[1], top[2] - length), color, parent, seg=12, ring=6)

def plane_img(name, w, h, loc, rot, img, parent=None):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops: l[uv].uv = (l.vert.co.x + 0.5, l.vert.co.y + 0.5)
    me = _mesh_from_bm(name, bm); me.materials.append(mat('#ffffff', img=img, rough=0.8))
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot; o.scale = (w, h, 1)
    return link(o, parent, parent is None)

def L(a, b, u): return a + (b - a) * u
def ss(a, b, t):
    x = min(1, max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x)
def path(keys, t):
    if t <= keys[0][0]: return tuple(keys[0][1:])
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = ss(0, 1, (t - a[0]) / (b[0] - a[0])) if len(a) > 4 and a[4] == 's' else (t - a[0]) / (b[0] - a[0])
            return tuple(L(p, q, u) for p, q in zip(a[1:4], b[1:4]))
    return tuple(keys[-1][1:4])
def spath(keys, t):
    """smoothstep between every key (ease in/out at each stop)"""
    if t <= keys[0][0]: return tuple(keys[0][1:])
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = ss(a[0], b[0], t); return tuple(L(p, q, u) for p, q in zip(a[1:], b[1:]))
    return tuple(keys[-1][1:])
def yaw_to(dx, dy): return math.atan2(dx, -dy)

PART = int(os.environ.get('PART', '1'))
LINES = json.load(open(os.path.join(HERE, 'pp%dlines.json' % PART)))
# ---- pacing warp: output time (new, faster) -> story time (the keyframes below). Lines are in output time.
_WF = os.path.join(HERE, 'pp%dwarp.json' % PART)
WARP = json.load(open(_WF)) if os.path.exists(_WF) else [[0.0, 0.0], [1000.0, 1000.0]]
def _interp(x, xs, ys):
    if x <= xs[0]: return ys[0] + (x - xs[0])
    for k in range(1, len(xs)):
        if x <= xs[k]: return ys[k - 1] + (ys[k] - ys[k - 1]) * (x - xs[k - 1]) / (xs[k] - xs[k - 1])
    return ys[-1] + (x - xs[-1])
def W(tn): return _interp(tn, [a for a, b in WARP], [b for a, b in WARP])        # output -> story
def Winv(to): return _interp(to, [b for a, b in WARP], [a for a, b in WARP])     # story -> output
NOWV = [None]    # current output time, set by the frame handler
def talk(who, v):
    vv = NOWV[0] if NOWV[0] is not None else v
    for l in LINES:
        if l['who'] == who and l['v'] <= vv < l['v'] + l['dur']:
            i = int((vv - l['v']) * 30)
            return l['env'][min(i, len(l['env']) - 1)]
    return 0.0
def speak_w(who):
    """0..1 while this character is speaking (eased), in output time"""
    vv = NOWV[0]
    if vv is None: return 0.0
    g = 0.0
    for l in LINES:
        if l['who'] == who and l['v'] - 0.3 < vv < l['v'] + l['dur'] + 0.4:
            g = max(g, ss(l['v'] - 0.25, l['v'] + 0.15, vv) * (1 - ss(l['v'] + l['dur'] - 0.1, l['v'] + l['dur'] + 0.35, vv)))
    return g

# ------------------------------------------------------------------ people
SKINS = ['#f1c7a3', '#e8b48a', '#d29a6c', '#b57a52', '#8d5a3b', '#6a4129', '#f3d2b8']
HAIRS = ['#2a1b12', '#3d2617', '#5b3a22', '#1a1410', '#8a6a42', '#b98c4e', '#6b6b6b', '#c9c3b8']
class Person:
    def __init__(s, name, skin='#e8b48a', top='#3a5f9a', legs='#2b2f3a', shoes='#2a1e16', hair='#3a2416', h=1.0, w=1.0,
                 hairstyle='short', kid=False, turnout=False, helmet=False, scba=False, female=False, tie=None, jacket=None, bag=False,
                 tunic=False, stola=False, belt=None, beard=None, palla=None, apron=None):
        s.name = name; s.h = h; s.kid = kid; s.who = None
        hs = 1.25 if kid else 1.0
        s.root = empty(name)
        s.hip = empty(name + 'hip', (0, 0, 0.92 * h), s.root)
        s.torso = empty(name + 'torso', (0, 0, 0), s.hip)
        tw = (0.40 if not female else 0.36) * w; td = 0.24 * w
        coat = '#1d1d1f' if turnout else (jacket or top)
        box(name + 'pelvis', (tw * 0.95, td * 0.95, 0.20 * h), (0, 0, 0.02 * h), legs, s.torso, bevel=0.04)
        box(name + 'chest', (tw, td, 0.48 * h), (0, 0, 0.33 * h), coat, s.torso, bevel=0.06)
        s.stride = 1.0
        if tunic and not stola:   # knee-length tunic skirt
            box(name + 'skirt', (tw * 1.06, td * 1.18, 0.36 * h), (0, 0, -0.10 * h), coat, s.torso, bevel=0.05)
        if stola:                 # ankle-length stola: shorter steps so the feet stay under the hem
            box(name + 'stola', (tw * 1.16, td * 1.55, 0.80 * h), (0, 0.0, -0.33 * h), coat, s.torso, bevel=0.07); s.stride = 0.45
        if belt: box(name + 'belt', (tw * 1.08, td * 1.22, 0.05 * h), (0, 0, 0.10 * h), belt, s.torso)
        if apron: box(name + 'apron', (tw * 0.8, 0.02, 0.5 * h), (0, -td * 0.62, 0.0), apron, s.torso)
        if palla: box(name + 'palla', (tw * 1.12, td * 1.15, 0.22 * h), (0, 0.01, 0.50 * h), palla, s.torso, bevel=0.06)
        if jacket and tie:
            box(name + 'shirt', (0.11, 0.02, 0.30 * h), (0, -td / 2 - 0.006, 0.42 * h), '#f2f2f2', s.torso)
            box(name + 'tie', (0.045, 0.02, 0.27 * h), (0, -td / 2 - 0.014, 0.41 * h), tie, s.torso)
        if turnout:
            for z in (0.16, 0.50):
                box(name + 'band', (tw + 0.02, td + 0.02, 0.05), (0, 0, z * h), '#d8e23a', s.torso)
                box(name + 'bandS', (tw + 0.05, td + 0.05, 0.016), (0, 0, z * h), '#d0d4d8', s.torso, metal=0.4, rough=0.3)
            box(name + 'collar', (tw * 0.7, td + 0.03, 0.08), (0, 0.0, 0.58 * h), '#1d1d1f', s.torso)
        if scba:
            cyl(name + 'tank', 0.085, 0.55, (0, td / 2 + 0.1, 0.34 * h), '#c9cdd2', s.torso, metal=0.6, rough=0.35)
            box(name + 'strapL', (0.05, td + 0.03, 0.45), (-0.11, 0, 0.33 * h), '#2a2a2a', s.torso)
            box(name + 'strapR', (0.05, td + 0.03, 0.45), (0.11, 0, 0.33 * h), '#2a2a2a', s.torso)
        if bag:
            box(name + 'bag', (0.07, 0.30, 0.26), (tw / 2 + 0.05, 0.02, 0.22 * h), '#4a3526', s.torso, bevel=0.02)
        s.neck = empty(name + 'neck', (0, 0, 0.60 * h), s.torso)
        cyl(name + 'neckc', 0.06, 0.12, (0, 0, 0.04), skin, s.neck)
        s.head = empty(name + 'head', (0, 0, 0.21 * hs * (0.9 if kid else 1)), s.neck)
        hr = (0.165 * hs, 0.185 * hs, 0.215 * hs)
        sphere(name + 'skull', hr, (0, 0, 0), skin, s.head, seg=22, ring=12)
        sphere(name + 'jaw', (hr[0] * 0.82, hr[1] * 0.85, hr[2] * 0.5), (0, -0.01, -0.09 * hs), skin, s.head, seg=18, ring=8)
        for sx in (-1, 1):
            sphere(name + 'ear', (0.025, 0.045, 0.06 * hs), (sx * hr[0] * 0.98, 0.01, 0.0), skin, s.head, seg=10, ring=6)
            sphere(name + 'eyew', (0.03 * hs, 0.016, 0.022 * hs), (sx * 0.062 * hs, -hr[1] * 0.93, 0.035 * hs), '#f4f2ee', s.head, seg=10, ring=6)
            sphere(name + 'iris', (0.016 * hs, 0.008, 0.017 * hs), (sx * 0.062 * hs, -hr[1] * 0.93 - 0.012, 0.035 * hs), '#3b2a1e', s.head, seg=10, ring=6)
            box(name + 'brow', (0.06 * hs, 0.016, 0.014), (sx * 0.064 * hs, -hr[1] * 0.92, 0.085 * hs), hair if hairstyle != 'bald' else '#6b5a4a', s.head,
                rot=(0, sx * -0.12, 0))
        s.eyes = [o for o in s.head.children if o.name.startswith(name + 'eyew') or o.name.startswith(name + 'iris')]
        sphere(name + 'nose', (0.026 * (0.75 if kid else 1), 0.034 * (0.7 if kid else 1), 0.042 * (0.8 if kid else 1)), (0, -hr[1] * 0.99, -0.01 * hs), skin, s.head, seg=10, ring=6)
        if beard: sphere(name + 'beard', (hr[0] * 0.86, hr[1] * 0.80, hr[2] * 0.42), (0, -0.03, -0.10 * hs), beard, s.head, seg=14, ring=8, rough=0.9)
        sphere(name + 'lip', (0.05 * hs, 0.02, 0.012), (0, -hr[1] * 0.88, -0.085 * hs), '#a8645a', s.head, seg=10, ring=6)
        s.mouth = sphere(name + 'mouth', (0.04 * hs, 0.02, 0.004), (0, -hr[1] * 0.885, -0.098 * hs), '#3a1414', s.head, seg=10, ring=6)
        if hairstyle in ('short', 'long', 'bob', 'kid'):
            sphere(name + 'hair', (hr[0] * 1.04, hr[1] * 1.03, hr[2] * 0.86), (0, 0.022, 0.07 * hs), hair, s.head, seg=22, ring=12, rough=0.9)
        if hairstyle == 'long':
            box(name + 'hairback', (hr[0] * 2.0, 0.10, 0.42), (0, 0.13, -0.10), hair, s.head, bevel=0.05, rough=0.9)
        if hairstyle == 'bob':
            sphere(name + 'hairback', (hr[0] * 1.08, hr[1] * 0.9, hr[2] * 0.75), (0, 0.06, -0.03), hair, s.head, seg=18, ring=10, rough=0.9)
        if hairstyle == 'bun':
            sphere(name + 'hair', (hr[0] * 1.04, hr[1] * 1.03, hr[2] * 0.86), (0, 0.022, 0.07 * hs), hair, s.head, seg=22, ring=12, rough=0.9)
            sphere(name + 'bun', (0.07, 0.07, 0.07), (0, 0.15, 0.13), hair, s.head, rough=0.9)
        if helmet:
            sphere(name + 'helm', (hr[0] * 1.32, hr[1] * 1.32, hr[2] * 0.80), (0, 0.0, 0.17), '#141414', s.head, seg=22, ring=12, rough=0.35)
            cyl(name + 'brim', 0.30, 0.025, (0, 0.06, 0.105), '#141414', s.head, verts=24, rough=0.35, static=False)
            box(name + 'shield', (0.11, 0.02, 0.12), (0, -hr[1] * 1.28, 0.19), '#7a4b22', s.head, rot=(-0.25, 0, 0), static=False)
        s.arms = []; s.fore = []; s.legs = []; s.shin = []
        sleeve = coat
        for sx in (-1, 1):
            sp = empty(name + 'sh', (sx * (tw / 2 + 0.06), 0, 0.52 * h), s.torso)
            capsule(name + 'ua', 0.065 * w, 0.30 * h, (0, 0, 0), sleeve, sp)
            el = empty(name + 'el', (0, 0, -0.30 * h), sp)
            capsule(name + 'fa', 0.055 * w, 0.26 * h, (0, 0, 0), sleeve if (turnout or jacket) else skin, el)
            if turnout: box(name + 'cuff', (0.13, 0.13, 0.04), (0, 0, -0.20 * h), '#d8e23a', el)
            box(name + 'hand', (0.09, 0.05, 0.11), (0, 0, -0.32 * h), '#151515' if turnout else skin, el, bevel=0.02)
            s.arms.append(sp); s.fore.append(el)
            hp = empty(name + 'hp', (sx * tw * 0.27, 0, -0.04 * h), s.hip)
            capsule(name + 'th', 0.085 * w, 0.42 * h, (0, 0, 0), '#1d1d1f' if turnout else legs, hp)
            kn = empty(name + 'kn', (0, 0, -0.42 * h), hp)
            capsule(name + 'sn', 0.07 * w, 0.40 * h, (0, 0, 0), '#1d1d1f' if turnout else legs, kn)
            if turnout: box(name + 'legband', (0.17, 0.17, 0.045), (0, 0, -0.22 * h), '#d8e23a', kn)
            box(name + 'shoe', (0.11, 0.25, 0.09), (0, -0.05, -0.43 * h), '#111111' if turnout else shoes, kn, bevel=0.03)
            s.legs.append(hp); s.shin.append(kn)
        s.hand = empty(name + 'handpt', (0, -0.02, -0.34 * h), s.fore[1]); s.handL = empty(name + 'handptL', (0, -0.02, -0.34 * h), s.fore[0])
        s.ph = R.uniform(0, 6.28); s.blink = R.uniform(2.4, 4.2)

    def pose(s, t, x, y, face, mode='idle', speed=1.0, bend=0.0, look=0.0, tilt=0.0, reach=0.0, reachL=0.0, sit=False, z=0.0,
             point=0.0, wave=0.0, crouch=0.0, phone=0.0, talkv=0.0, shrug=0.0, panic=0.0, carry=0.0, salute=0.0, pipes=0.0):
        s.root.location = (x, y, z); s.root.rotation_euler = (0, 0, face)
        sw = 0.0; bob = 0.0; kneebend = [0.0, 0.0]; lean = 0.0; armamp = 0.9; elbow = 0.25
        if mode in ('walk', 'run'):
            f = (1.75 if mode == 'walk' else 2.7) * speed
            ph = t * 2 * math.pi * f + s.ph
            amp = (0.42 if mode == 'walk' else 0.8) * s.stride
            sw = math.sin(ph) * amp
            bob = abs(math.cos(ph)) * (0.035 if mode == 'walk' else 0.09)
            kneebend = [max(0, -math.cos(ph + math.pi * k)) * (0.6 if mode == 'walk' else 1.3) for k in (0, 1)]
            lean = 0.06 if mode == 'walk' else 0.22; armamp = 0.8 if mode == 'walk' else 1.2; elbow = 0.3 if mode == 'walk' else 1.2
        hz = 0.92 * s.h + bob - crouch * 0.35 * s.h
        if sit: hz = 0.47 * s.h + 0.02
        s.hip.location.z = hz
        if sit:
            for k in (0, 1):
                s.legs[k].rotation_euler = (-1.5, 0, 0); s.shin[k].rotation_euler = (1.45, 0, 0)
        else:
            s.legs[0].rotation_euler = (sw - crouch * 1.0, 0, 0); s.legs[1].rotation_euler = (-sw - crouch * 1.0, 0, 0)
            s.shin[0].rotation_euler = (kneebend[0] + crouch * 2.0, 0, 0); s.shin[1].rotation_euler = (kneebend[1] + crouch * 2.0, 0, 0)
        idle = 0.05 * math.sin(t * 1.5 + s.ph)
        aL = (-sw * armamp + idle, 0, -0.08); aR = (sw * armamp - idle, 0, 0.08)
        eL = elbow + 0.05; eR = elbow + 0.05
        if reach: aR = (L(aR[0], -1.25, reach), 0, L(0.08, -0.15, reach)); eR = L(eR, 0.3, reach)
        if reachL: aL = (L(aL[0], -1.2, reachL), 0, L(-0.08, 0.2, reachL)); eL = L(eL, 0.35, reachL)
        if point: aR = (L(aR[0], -2.6, point), 0, L(0.08, 0.25, point)); eR = L(eR, 0.05, point)
        if wave: aR = (L(aR[0], -2.9, wave), 0, 0.35 + 0.35 * math.sin(t * 9) * wave); eR = L(eR, 0.4, wave)
        if phone: aR = (L(aR[0], -0.4, phone), 0, L(0.08, 0.35, phone)); eR = L(eR, 2.6, phone)
        if shrug: aL = (aL[0], 0, -0.08 - 0.4 * shrug); aR = (aR[0], 0, 0.08 + 0.4 * shrug)
        if panic:   # hands on head / over mouth
            aL = (L(aL[0], -2.3, panic), 0, L(aL[2], -0.55, panic)); aR = (L(aR[0], -2.3, panic), 0, L(aR[2], 0.55, panic)); eL = L(eL, 2.1, panic); eR = L(eR, 2.1, panic)
        if carry: aR = (L(aR[0], -0.5, carry), 0, 0.15); eR = L(eR, 1.2, carry)
        if salute: aR = (L(aR[0], -1.55, salute), 0, L(aR[2], 1.15, salute)); eR = L(eR, 2.5, salute)
        if pipes: aL = (L(aL[0], -0.9, pipes), 0, L(aL[2], 0.5, pipes)); aR = (L(aR[0], -0.9, pipes), 0, L(aR[2], -0.5, pipes)); eL = L(eL, 1.3, pipes); eR = L(eR, 1.3, pipes)
        if sit and not reach: aR = (-0.7, 0, 0.1); eR = 1.0
        if sit and not reachL: aL = (-0.7, 0, -0.1); eL = 1.0
        s.arms[0].rotation_euler = aL; s.arms[1].rotation_euler = aR
        s.fore[0].rotation_euler = (-eL, 0, 0); s.fore[1].rotation_euler = (-eR, 0, 0)
        s.torso.rotation_euler = (bend * 0.9 + lean + crouch * 0.25, 0, 0)
        s.torso.scale = (1, 1, 1 + 0.012 * math.sin(t * 2.2 + s.ph))
        s.head.rotation_euler = (-bend * 0.3 - tilt - lean * 0.5, 0.03 * math.sin(t * 0.7 + s.ph), look + 0.06 * math.sin(t * 0.45 + s.ph))
        bl = ((t + s.ph) % s.blink) < 0.11
        for e in s.eyes: e.scale.z = (0.002 if bl else (0.022 if 'eyew' in e.name else 0.017)) * (1.25 if s.kid else 1)
        op = talkv
        if s.who: op = max(op, talk(s.who, t))
        s.mouth.scale.z = 0.004 + 0.028 * op
        # ---- energy: talking characters gesture with their hands and punch words with the head
        g = speak_w(s.who) if s.who else 0.0
        if g > 0.001:
            ph = (NOWV[0] or t) * 2 * math.pi * 1.35 + s.ph
            busyR = reach or point or wave or phone or carry or panic or salute or pipes
            if not busyR:
                s.arms[1].rotation_euler.x += -0.75 * g * (0.72 + 0.28 * math.sin(ph))
                s.arms[1].rotation_euler.z += 0.18 * g
                s.fore[1].rotation_euler.x -= 0.85 * g * (0.75 + 0.25 * math.sin(ph * 1.3 + 0.8))
            if not (reachL or panic or pipes or shrug):
                s.arms[0].rotation_euler.x += -0.4 * g * (0.65 + 0.35 * math.sin(ph + 1.9))
                s.fore[0].rotation_euler.x -= 0.45 * g * (0.6 + 0.4 * math.sin(ph * 0.8))
            s.head.rotation_euler.x += 0.07 * g * math.sin(ph * 2.1)
            s.head.rotation_euler.z += 0.06 * g * math.sin(ph * 0.9 + 0.4)
            s.torso.rotation_euler.x += 0.035 * g * (0.5 + 0.5 * math.sin(ph * 1.1))

def head_world(p):
    return p.head.matrix_world.translation.copy()

