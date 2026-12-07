"""BLOCKY 3D — Trump Butler Part 1 AGENT-POV rebuild (Dillon 2026-12-07: bleacher cut too still).
YOU are a Secret Service agent posted at the stage edge by the podium steps.
Same blocky world/grade as sblocky1.py; new moving camera (scan/whip/sprint/pile/rise/escort).
60.0 s / 1800 frames / 1080x1920 / 30 fps. Cube-built everything, flat colours,
no textures, faces are geometry plates. ALL first-person POV from one bleacher
seat. Story grid mirrors strump1.py / tv1lines.json (same beats):
S01 settle 0-9 | S02 entrance+speech 9-20 | S03 chart 20-27 | S04 shots/drop
27-34 | S05 on the ground 34-44 | S06 rise+fist 44-52 | S07 escort 52-60.
Modes: env CHECK=1 -> gate only | env STILLS="24.0,27.8,..." -> still frames
| otherwise render frames [start..end] from argv to POV_Trump_Part1_agent_raw.mp4
Usage: blender -b --factory-startup -P sblocky1.py -- <outdir> <start> <end>
"""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUTDIR = argv[0] if len(argv) > 0 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'renders')
FSTART = int(argv[1]) if len(argv) > 1 else 0
FEND = int(argv[2]) if len(argv) > 2 else 1799
CHECK = os.environ.get('CHECK') == '1'
STILLS = os.environ.get('STILLS', '')
os.makedirs(OUTDIR, exist_ok=True)
FPS = 30
def F(t): return int(round(t * FPS))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = FPS
try:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 16 if STILLS else 8
try:
    scene.eevee.use_shadows = False          # flat look + speed; blob shadows fake grounding
except Exception:
    pass
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'Standard'

world = bpy.data.worlds.get('World') or bpy.data.worlds.new('World')
scene.world = world
world.use_nodes = True
_bg = world.node_tree.nodes['Background']
_bg.inputs[0].default_value = (0.96, 0.44, 0.07, 1.0)   # deep saturated orange sky; LOW strength: world ambient was the haze source
_bg.inputs[1].default_value = 0.30

sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
sun.data.energy = 4.5
sun.data.color = (1.0, 0.78, 0.55)   # warm evening sun — strong directional key so contrast survives
sun.data.angle = 0.4
sun.rotation_euler = (math.radians(38), math.radians(-12), math.radians(-28))
scene.collection.objects.link(sun)

# ---------------------------------------------------------------- materials
MATS = {}
def mat(name, rgb):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1.0)
    b.inputs['Roughness'].default_value = 1.0
    MATS[name] = m; return m

SKIN_TONES = [(0.92, 0.68, 0.50), (0.80, 0.53, 0.35), (0.55, 0.35, 0.22), (0.95, 0.75, 0.57)]
SHIRT_COLS = [(0.92, 0.08, 0.08), (0.05, 0.20, 0.92), (0.98, 0.98, 0.98), (0.08, 0.60, 0.18),
              (0.98, 0.52, 0.04), (0.48, 0.16, 0.85), (0.02, 0.66, 0.66), (0.94, 0.28, 0.48)]
NAVY = mat('navy', (0.03, 0.07, 0.42)); WHITE = mat('white', (0.97, 0.97, 0.97))
RED = mat('red', (0.95, 0.02, 0.05)); BLACK = mat('black', (0.04, 0.04, 0.05))
BLONDE = mat('blonde', (1.0, 0.84, 0.0)); BROWN = mat('brown', (0.40, 0.26, 0.14))
GREY = mat('grey', (0.45, 0.47, 0.50)); DARKGREY = mat('darkgrey', (0.22, 0.23, 0.25))
BLOB = mat('blob', (0.22, 0.25, 0.20))
SKIN_MATS = [mat('skin%d' % i, c) for i, c in enumerate(SKIN_TONES)]
SHIRT_MATS = [mat('shirt%d' % i, c) for i, c in enumerate(SHIRT_COLS)]
GRASS = mat('grass', (0.16, 0.50, 0.13)); DECKM = mat('deck', (0.42, 0.28, 0.18))
CHART_BLUE = mat('chartblue', (0.10, 0.30, 0.95)); ARROW = mat('arrow', (0.95, 0.55, 0.10))

# ---------------------------------------------------------------- helpers
def box(name, loc, size, material, rot=(0.0, 0.0, 0.0), parent=None, coll=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object; o.name = name; o.dimensions = size; o.rotation_euler = rot
    if material: o.data.materials.append(material)
    if parent:
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()
    if coll is not None: coll.append(o)
    return o

def beam(name, p1, p2, thick, material, coll=None, parent=None):
    p1, p2 = Vector(p1), Vector(p2); mid = (p1 + p2) / 2.0; d = p2 - p1
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=mid)
    o = bpy.context.active_object; o.name = name; o.dimensions = (thick, thick, d.length)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    if material: o.data.materials.append(material)
    if parent:
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()
    if coll is not None: coll.append(o)
    return o

def disc(name, loc, radius, material, coll=None, parent=None, depth=0.014):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc,
                                        rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; o.name = name
    if material: o.data.materials.append(material)
    if parent:
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()
    if coll is not None: coll.append(o)
    return o

def torus(name, loc, major, minor, material, coll=None, parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, location=loc,
                                     rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; o.name = name
    if material: o.data.materials.append(material)
    if parent:
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()
    if coll is not None: coll.append(o)
    return o

def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    scene.collection.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o

def K(obj, frame, loc=None, rot=None):
    if loc is not None:
        obj.location = loc; obj.keyframe_insert('location', frame=frame)
    if rot is not None:
        obj.rotation_euler = rot; obj.keyframe_insert('rotation_euler', frame=frame)

def KV(objs, frame, visible):
    for o in objs:
        o.hide_render = not visible
        o.keyframe_insert('hide_render', frame=frame)

def ss(a, b, t):
    """smoothstep 0..1 between a and b"""
    if t <= a: return 0.0
    if t >= b: return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)

def L(a, b, u): return a + (b - a) * u

# ---------------------------------------------------------------- faces (local to head anchor)
def trump_face(anchor, expr):
    """Face parts parented to the head anchor; offsets rel. head centre, front = -Y."""
    hx, hy, hz = anchor.matrix_world.translation
    g = []
    fy = hy - 0.228
    if expr in ('grin', 'shock'):
        r = 0.058 if expr == 'shock' else 0.050
        for sx in (-1, 1):
            disc('eye', (hx + sx * 0.088, fy, hz + 0.03), r, WHITE, g, parent=anchor)
            disc('pupil', (hx + sx * 0.088, fy - 0.010, hz + 0.03), 0.023, BLACK, g, parent=anchor)
    else:
        for sx in (-1, 1):
            box('eye', (hx + sx * 0.088, fy, hz + 0.03), (0.085, 0.016, 0.020), BLACK, parent=anchor, coll=g)
    if expr == 'grin':
        for sx in (-1, 1):
            box('brow', (hx + sx * 0.088, fy, hz + 0.125), (0.105, 0.018, 0.026), BROWN,
                rot=(0, 0, sx * 0.18), parent=anchor, coll=g)
        box('mouthbk', (hx, fy + 0.002, hz - 0.105), (0.200, 0.014, 0.082), BLACK, parent=anchor, coll=g)
        box('mouth', (hx, fy - 0.006, hz - 0.105), (0.180, 0.014, 0.062), WHITE, parent=anchor, coll=g)
        box('mouthln', (hx, fy - 0.014, hz - 0.105), (0.180, 0.010, 0.012), BLACK, parent=anchor, coll=g)
    elif expr == 'shock':
        for sx in (-1, 1):
            box('brow', (hx + sx * 0.088, fy, hz + 0.150), (0.105, 0.018, 0.026), BROWN,
                rot=(0, 0, -sx * 0.30), parent=anchor, coll=g)
        torus('mouth', (hx, fy - 0.004, hz - 0.105), 0.036, 0.013, BLACK, g, parent=anchor)
    else:  # gritted
        for sx in (-1, 1):
            box('brow', (hx + sx * 0.085, fy, hz + 0.118), (0.110, 0.018, 0.028), BROWN,
                rot=(0, 0, sx * 0.48), parent=anchor, coll=g)
        mz = hz - 0.105
        box('mouthbk', (hx, fy + 0.002, mz), (0.210, 0.014, 0.075), BLACK, parent=anchor, coll=g)
        box('mouth', (hx, fy - 0.006, mz), (0.190, 0.014, 0.056), WHITE, parent=anchor, coll=g)
        for gx in (-0.055, 0.0, 0.055):
            box('tooth', (hx + gx, fy - 0.014, mz), (0.013, 0.010, 0.056), BLACK, parent=anchor, coll=g)
        box('mouthln', (hx, fy - 0.014, mz + 0.002), (0.190, 0.010, 0.011), BLACK, parent=anchor, coll=g)
    return g

def agent_face(anchor):
    hx, hy, hz = anchor.matrix_world.translation
    g = []
    fy = hy - 0.218
    box('shades', (hx, fy, hz + 0.035), (0.40, 0.018, 0.095), BLACK, parent=anchor, coll=g)
    for sx in (-1, 1):
        box('frown', (hx + sx * 0.052, fy, hz - 0.115), (0.095, 0.015, 0.020), BLACK,
            rot=(0, 0, sx * 0.38), parent=anchor, coll=g)
    box('earpiece', (hx + 0.225, hy, hz + 0.01), (0.03, 0.06, 0.07), BLACK, parent=anchor, coll=g)
    return g

def crowd_face(parent, head_c):
    hx, hy, hz = head_c
    g = []
    fy = hy - 0.185
    for sx in (-1, 1):
        box('ceye', (hx + sx * 0.062, fy, hz + 0.025), (0.030, 0.010, 0.042), BLACK, parent=parent, coll=g)
    box('cmouth', (hx, fy, hz - 0.075), (0.075, 0.010, 0.016), BLACK, parent=parent, coll=g)
    return g

# ---------------------------------------------------------------- character rigs
def trump_rig(x, y, z):
    bpy.context.view_layer.update()
    root = empty('TRUMP_ROOT', (x, y, z))
    bpy.context.view_layer.update()
    R = {'root': root}
    disc('blob', (x, y, z + 0.02), 0.55, BLOB, parent=root, depth=0.02)
    for sname, sx in (('legL', -0.13), ('legR', 0.13)):
        piv = empty('t_' + sname, (x + sx, y, z + 0.62), parent=root)
        bpy.context.view_layer.update()
        box('t_leg', (x + sx, y, z + 0.31), (0.19, 0.26, 0.62), NAVY, parent=piv)
        R[sname] = piv
    torsoG = empty('t_torsoG', (x, y, z + 0.62), parent=root)
    bpy.context.view_layer.update()
    box('t_torso', (x, y, z + 0.99), (0.66, 0.37, 0.74), NAVY, parent=torsoG)
    box('t_shirt', (x, y - 0.175, z + 1.04), (0.30, 0.03, 0.52), WHITE, parent=torsoG)
    box('t_tie', (x, y - 0.195, z + 1.02), (0.11, 0.03, 0.46), RED, parent=torsoG)
    R['torsoG'] = torsoG
    for aname, sx in (('armL', -0.41), ('armR', 0.41)):
        piv = empty('t_' + aname, (x + sx, y, z + 1.24), parent=torsoG)
        bpy.context.view_layer.update()
        box('t_arm', (x + sx, y, z + 0.97), (0.15, 0.15, 0.54), NAVY, parent=piv)
        box('t_hand', (x + sx, y, z + 0.66), (0.16, 0.16, 0.16), SKIN_MATS[0], parent=piv)
        R[aname] = piv
    headG = empty('t_headG', (x, y, z + 1.36), parent=torsoG)
    bpy.context.view_layer.update()
    box('t_head', (x, y, z + 1.59), (0.44, 0.44, 0.46), SKIN_MATS[0], parent=headG)
    box('t_hair_top', (x, y + 0.02, z + 1.85), (0.48, 0.48, 0.13), BLONDE, parent=headG)
    box('t_hair_front', (x, y - 0.17, z + 1.76), (0.48, 0.15, 0.17), BLONDE,
        rot=(math.radians(-18), 0, 0), parent=headG)
    anchor = empty('t_face_anchor', (x, y, z + 1.59), parent=headG)
    bpy.context.view_layer.update()
    R['headG'] = headG
    R['faces'] = {e: trump_face(anchor, e) for e in ('grin', 'shock', 'gritted')}
    return R

def agent_rig(x, y, z, skin_i):
    bpy.context.view_layer.update()
    root = empty('AG_ROOT', (x, y, z))
    bpy.context.view_layer.update()
    R = {'root': root}
    skin = SKIN_MATS[skin_i % len(SKIN_MATS)]
    disc('blob', (x, y, z + 0.02), 0.5, BLOB, parent=root, depth=0.02)
    for sname, sx in (('legL', -0.13), ('legR', 0.13)):
        piv = empty('a_' + sname, (x + sx, y, z + 0.60), parent=root)
        bpy.context.view_layer.update()
        box('a_leg', (x + sx, y, z + 0.30), (0.18, 0.25, 0.60), BLACK, parent=piv)
        R[sname] = piv
    torsoG = empty('a_torsoG', (x, y, z + 0.60), parent=root)
    bpy.context.view_layer.update()
    box('a_torso', (x, y, z + 0.96), (0.62, 0.36, 0.72), BLACK, parent=torsoG)
    box('a_shirt', (x, y - 0.175, z + 1.00), (0.24, 0.03, 0.50), WHITE, parent=torsoG)
    box('a_tie', (x, y - 0.19, z + 1.00), (0.09, 0.03, 0.42), BLACK, parent=torsoG)
    R['torsoG'] = torsoG
    for aname, sx in (('armL', -0.39), ('armR', 0.39)):
        piv = empty('a_' + aname, (x + sx, y, z + 1.20), parent=torsoG)
        bpy.context.view_layer.update()
        box('a_arm', (x + sx, y, z + 0.94), (0.13, 0.13, 0.52), BLACK, parent=piv)
        box('a_hand', (x + sx, y, z + 0.64), (0.14, 0.14, 0.14), skin, parent=piv)
        R[aname] = piv
    headG = empty('a_headG', (x, y, z + 1.32), parent=torsoG)
    bpy.context.view_layer.update()
    box('a_head', (x, y, z + 1.54), (0.42, 0.42, 0.44), skin, parent=headG)
    box('a_hair', (x, y + 0.03, z + 1.79), (0.44, 0.44, 0.09), BLACK, parent=headG)
    anchor = empty('a_face_anchor', (x, y, z + 1.54), parent=headG)
    bpy.context.view_layer.update()
    R['headG'] = headG
    agent_face(anchor)
    return R

# ---------------------------------------------------------------- crowd builders
def crowd_person(parent, x, y, z, rng, face=False):
    shirt = SHIRT_MATS[rng.randrange(len(SHIRT_MATS))]
    skin = SKIN_MATS[rng.randrange(len(SKIN_MATS))]
    h = rng.uniform(0.94, 1.05)
    box('c_body', (x, y, z + 0.52 * h), (0.46, 0.28, 0.78 * h), shirt, parent=parent)
    head_c = (x, y, z + 1.10 * h)
    box('c_head', head_c, (0.36, 0.36, 0.38), skin, parent=parent)
    if rng.random() < 0.62:
        box('c_cap', (head_c[0], head_c[1] - 0.03, head_c[2] + 0.20), (0.40, 0.40, 0.09), RED, parent=parent)
        box('c_brim', (head_c[0], head_c[1] - 0.24, head_c[2] + 0.17), (0.38, 0.10, 0.04), RED, parent=parent)
    if face:
        crowd_face(parent, head_c)

def cheer_person(parent, x, y, z, rng):
    """Foreground figure with pivoted arms (keyframed cheering). Returns arm pivots."""
    shirt = SHIRT_MATS[rng.randrange(len(SHIRT_MATS))]
    skin = SKIN_MATS[rng.randrange(len(SKIN_MATS))]
    box('c_body', (x, y, z + 0.52), (0.46, 0.28, 0.78), shirt, parent=parent)
    head_c = (x, y, z + 1.10)
    box('c_head', head_c, (0.36, 0.36, 0.38), skin, parent=parent)
    if rng.random() < 0.7:
        box('c_cap', (head_c[0], head_c[1] - 0.03, head_c[2] + 0.20), (0.40, 0.40, 0.09), RED, parent=parent)
        box('c_brim', (head_c[0], head_c[1] - 0.24, head_c[2] + 0.17), (0.38, 0.10, 0.04), RED, parent=parent)
    arms = []
    bpy.context.view_layer.update()
    for sx in (-0.29, 0.29):
        piv = empty('c_armpiv', (x + sx, y, z + 0.86), parent=parent)
        bpy.context.view_layer.update()
        box('c_arm', (x + sx, y, z + 0.60), (0.11, 0.11, 0.52), shirt, parent=piv)
        arms.append(piv)
    return arms

def doll(x, y, z, rng):
    shirt = SHIRT_MATS[rng.randrange(len(SHIRT_MATS))]
    skin = SKIN_MATS[rng.randrange(len(SKIN_MATS))]
    h = rng.uniform(0.92, 1.06)
    box('d_body', (x, y, z + 0.52 * h), (0.46, 0.28, 0.80 * h), shirt)
    box('d_head', (x, y, z + 1.12 * h), (0.36, 0.36, 0.38), skin)
    if rng.random() < 0.35:
        box('d_cap', (x, y - 0.03, z + 1.12 * h + 0.20), (0.40, 0.40, 0.09), RED)

# ---------------------------------------------------------------- static set
DECK_Z = 1.0
box('ground', (0, 2, -0.25), (110, 110, 0.5), GRASS)
box('apron', (0, 3.4, 0.02), (34, 8.0, 0.06), mat('dirt', (0.62, 0.52, 0.38)))
box('deck', (0, 9.0, 0.50), (17, 6.5, 1.0), DECKM)
box('backdrop', (0, 12.4, 2.6), (17, 0.5, 5.2), mat('backdropc', (0.24, 0.34, 0.68)))
# emissive sky backdrop: flat saturated orange, unlit — decouples sky brightness from world ambient
def emit_mat(name, rgb):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*rgb, 1.0)
    em.inputs['Strength'].default_value = 1.0
    out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    return m
box('sky', (0, 55, 26), (420, 0.5, 130), emit_mat('sky', (1.0, 0.50, 0.12)))
box('banner', (0, 12.12, 3.6), (10, 0.06, 1.1), NAVY)
box('podium', (0.8, 7.45, 1.44), (0.95, 0.6, 0.88), BROWN)
box('podium_top', (0.8, 7.45, 1.92), (1.1, 0.75, 0.08), BROWN)
box('podium_blob', (0.8, 6.9, 1.03), (1.6, 1.2, 0.03), BLOB)
# chart screen + bars + arrow
box('screen_frame', (5.1, 9.82, 3.1), (6.7, 0.18, 4.6), DARKGREY)
box('screen', (5.1, 9.6, 3.1), (6.4, 0.35, 4.3), WHITE)
for bx, bh, bm in [(-2.2, 1.1, RED), (-1.25, 1.9, CHART_BLUE), (-0.3, 2.9, RED), (0.65, 2.2, CHART_BLUE), (1.6, 3.3, RED)]:
    box('bar', (5.1 + bx, 9.40, 1.55 + bh / 2.0), (0.62, 0.06, bh), bm)
beam('arrow1', (3.3, 9.38, 2.2), (5.6, 9.38, 4.1), 0.14, ARROW)
beam('arrow2', (5.6, 9.38, 4.1), (6.9, 9.38, 4.75), 0.14, ARROW)
box('arrowhead', (6.95, 9.38, 4.85), (0.42, 0.06, 0.42), ARROW, rot=(0, 0, math.radians(45)))
# flags
for fx in (-7.6, 8.6):
    beam('pole', (fx, 10.6, 0), (fx, 10.6, 5.6), 0.09, GREY)
    for i in range(7):
        box('stripe', (fx + 0.85, 10.6, 5.15 - i * 0.155), (1.7, 0.04, 0.15), RED if i % 2 == 0 else WHITE)
    box('canton', (fx + 0.44, 10.58, 4.90), (0.82, 0.05, 0.55), CHART_BLUE)
# SUV (escort target, stage-left front)
suv = empty('SUV', (-9.8, 2.6, 0))
bpy.context.view_layer.update()
box('suv_body', (-9.8, 2.6, 0.75), (2.0, 4.6, 1.1), BLACK, parent=suv)
box('suv_cab', (-9.8, 2.35, 1.55), (1.85, 2.6, 0.6), BLACK, parent=suv)
box('suv_glass', (-9.8, 2.35, 1.58), (1.90, 2.2, 0.4), DARKGREY, parent=suv)
for wx, wy in ((-0.95, 1.5), (0.95, 1.5), (-0.95, -1.5), (0.95, -1.5)):
    disc('suv_wheel', (-9.8 + wx, 2.6 + wy, 0.42), 0.42, DARKGREY, parent=suv, depth=0.18)
disc('suv_blob', (-9.8, 2.6, 0.03), 2.2, BLOB, parent=suv, depth=0.02)
# light towers + press riser
for tx in (-14.5, 14.5):
    beam('tower', (tx, -1.0, 0), (tx, -1.0, 7.5), 0.18, GREY)
    box('tower_head', (tx, -1.0, 7.7), (1.6, 0.4, 0.9), DARKGREY)
    for lx in (-0.5, 0.17):
        box('tower_lamp', (tx + lx + 0.33, -1.25, 7.7), (0.55, 0.06, 0.6), WHITE)
box('riser', (12.5, 4.5, 0.4), (3.5, 2.5, 0.8), DARKGREY)
# barns + clouds
for bx, bw in ((-24, 10), (26, 12)):
    box('barn', (bx, 30, 2.2), (bw, 6, 4.4), mat('barn', (0.72, 0.66, 0.58)))
    box('barnroof', (bx, 30, 4.7), (bw + 1, 6.6, 0.7), mat('roof', (0.45, 0.30, 0.22)))
for cx, cy, cz, s in ((-18, 26, 17, 3.2), (14, 30, 19, 4.0), (30, 18, 15, 2.6), (-30, 14, 16, 2.8)):
    box('cloud', (cx, cy, cz), (s * 1.8, s * 0.8, s * 0.55), WHITE)
    box('cloud2', (cx + s * 0.7, cy, cz + s * 0.3), (s * 1.1, s * 0.7, s * 0.5), WHITE)

# AGR building — the rooftop across the field (whip/scan target), no figure (restraint)
box('agr_body', (17, -19, 3.25), (11, 13, 6.5), mat('agr', (0.52, 0.53, 0.55)))
box('agr_band', (17, -12.42, 4.6), (10.5, 0.12, 1.1), DARKGREY)
box('agr_roof', (17, -19, 6.65), (11.6, 13.6, 0.3), DARKGREY)
box('agr_parapet', (17, -12.75, 7.05), (11.6, 0.35, 0.75), GREY)
box('agr_slope', (17, -16.5, 7.55), (9.5, 6.5, 0.16), DARKGREY, rot=(math.radians(-16), 0, 0))
box('agr_vent', (14.5, -20, 7.3), (1.6, 1.6, 1.0), GREY)
box('agr_vent2', (19.5, -17, 7.15), (1.2, 1.2, 0.7), DARKGREY)
box('sky2', (0, -60, 26), (420, 0.5, 130), emit_mat('sky2', (1.0, 0.50, 0.12)))
# bleacher rail at the POV seat
beam('rail', (-1.8, -5.35, 2.52), (2.8, -5.35, 2.52), 0.07, GREY)
for px in (-1.5, 2.5):
    beam('railpost', (px, -5.35, 2.52), (px, -5.35, 1.62), 0.06, GREY)

# ---------------------------------------------------------------- crowds
EYE = (0.5, -6.4, 3.45)
ROW_EMPTIES = []
CHEER_ARMS = []          # (arm_pivot, phase)
rng = random.Random(11)
for row in range(7):
    y = 3.4 - row * 1.35
    z = (3.4 - y) / 1.35 * 0.22
    re_ = empty('ROW%d' % row, (0, y, z))
    bpy.context.view_layer.update()
    ROW_EMPTIES.append(re_)
    n = 13 - (row % 3)
    for i in range(n):
        x = -8.5 + i * (17.0 / max(n - 1, 1)) + rng.uniform(-0.3, 0.3)
        yy = y + rng.uniform(-0.2, 0.2)
        if row <= 1 and i in (2, 5, 8, 10):
            for a in cheer_person(re_, x, yy, z, rng):
                CHEER_ARMS.append((a, i * 1.37 + row))
        else:
            crowd_person(re_, x, yy, z, rng)
# deck crowd behind Trump (faces to camera, arms up, static beams)
rngd = random.Random(41)
for i in range(8):
    x = -7.4 + i * 2.1 + rngd.uniform(-0.25, 0.25)
    if abs(x - 0.8) < 1.7: continue
    crowd_person(None, x, 10.45, DECK_Z, rngd, face=True)
    beam('dc_arm', (x - 0.29, 10.45, DECK_Z + 0.86), (x - 0.42, 10.45, DECK_Z + 1.55), 0.10, SHIRT_MATS[i % len(SHIRT_MATS)])
    beam('dc_arm', (x + 0.29, 10.45, DECK_Z + 0.86), (x + 0.42, 10.45, DECK_Z + 1.55), 0.10, SHIRT_MATS[i % len(SHIRT_MATS)])
# side field crowds (simple dolls)
rngf = random.Random(97)
for side in (-1, 1):
    for r2 in range(5):
        for i in range(9):
            x = side * (12.0 + r2 * 2.6 + rngf.uniform(-0.5, 0.5))
            y = -4.5 + i * 1.35 + rngf.uniform(-0.35, 0.35)
            doll(x, y, 0.0, rngf)
    for i in range(7):
        doll(side * (13.0 + i * 1.8), 14.5 + rngf.uniform(-0.4, 0.4), 0.0, rngf)
# mid-field crowd: standing rows on the apron between the bleachers and the stage
rngm = random.Random(53)
for fy in (4.9, 6.0):
    fx = -13.0
    while fx < 13.0:
        doll(fx + rngm.uniform(-0.25, 0.25), fy + rngm.uniform(-0.2, 0.2), 0.05, rngm)
        fx += 1.15

# ---------------------------------------------------------------- characters
TRUMP = trump_rig(9.6, 9.2, DECK_Z)
AGENTS = [agent_rig(-2.4, 8.4, DECK_Z, 1), agent_rig(4.0, 8.4, DECK_Z, 2),
          agent_rig(-1.2, 10.6, DECK_Z, 3), agent_rig(2.8, 10.6, DECK_Z, 0)]
AG_POST = [(-2.4, 8.4), (4.0, 8.4), (-1.2, 10.6), (2.8, 10.6)]
AG_RING = [(-0.6, 9.1), (2.35, 8.1), (0.05, 9.05), (1.6, 9.05)]
AG_ESC = [(-5.2, 5.0), (-4.4, 6.9), (-7.3, 6.7), (-7.7, 4.7)]
MEDIC = empty('MEDIC_ROOT', (11.5, -1.0, 0))
bpy.context.view_layer.update()
box('m_body', (11.5, -1.0, 0.55), (0.48, 0.30, 0.85), WHITE, parent=MEDIC)
box('m_head', (11.5, -1.0, 1.22), (0.36, 0.36, 0.38), SKIN_MATS[1], parent=MEDIC)
box('m_cross_v', (11.5, -1.17, 0.62), (0.10, 0.02, 0.34), RED, parent=MEDIC)
box('m_cross_h', (11.5, -1.17, 0.62), (0.30, 0.02, 0.10), RED, parent=MEDIC)
FIG_ROOTS = [TRUMP['root']] + [a['root'] for a in AGENTS] + [MEDIC] + ROW_EMPTIES

# ---------------------------------------------------------------- camera + POV arms
CAMTGT = empty('CAMTGT', (1.2, 8.6, 2.4))
camd = bpy.data.cameras.new('CAM'); camd.lens = 24
CAM = bpy.data.objects.new('CAM', camd)
scene.collection.objects.link(CAM)
CAM.location = EYE
con = CAM.constraints.new('TRACK_TO')
con.target = CAMTGT; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
scene.camera = CAM
bpy.context.view_layer.update()

def lbox(name, parent, loc, size, material, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    o = bpy.context.active_object; o.name = name; o.dimensions = size
    o.parent = parent; o.matrix_parent_inverse = Matrix.Identity(4)
    o.location = loc; o.rotation_euler = rot
    if material: o.data.materials.append(material)
    return o

POVARMS = empty('POVARMS', (0, 0, 0), parent=CAM)
POVARMS.matrix_parent_inverse = Matrix.Identity(4)
POVARMS.location = (0, 0, 0)
def make_hand(side):
    g = empty('HAND_' + side, (0, 0, 0), parent=POVARMS)
    g.matrix_parent_inverse = Matrix.Identity(4)
    parts = [g]
    parts.append(lbox('pov_sleeve', g, (0, 0, 0.10), (0.17, 0.17, 0.24), BLACK))
    parts.append(lbox('pov_forearm', g, (0, 0.02, -0.16), (0.13, 0.13, 0.36), SKIN_MATS[0]))
    parts.append(lbox('pov_hand', g, (0, 0.03, -0.38), (0.19, 0.14, 0.20), SKIN_MATS[0]))
    return g, parts
HAND_L, PARTS_L = make_hand('L')
HAND_R, PARTS_R = make_hand('R')
PHONE_PARTS = [lbox('phone', HAND_R, (0, 0.115, -0.40), (0.10, 0.02, 0.18), BLACK, rot=(math.radians(-25), 0, 0)),
               lbox('phone_scr', HAND_R, (0, 0.128, -0.40), (0.085, 0.012, 0.155), WHITE, rot=(math.radians(-25), 0, 0))]
PARTS_R_ALL = PARTS_R + PHONE_PARTS

# ---------------------------------------------------------------- animation
def walk_keys(root, legL, legR, path, zbase):
    """path: [(t, x, y), ...]. Inserts root loc keys w/ bob + leg swing keys."""
    t0 = path[0][0]
    K(root, F(t0), loc=(path[0][1], path[0][2], zbase))
    if legL: K(legL, F(t0), rot=(0, 0, 0)); K(legR, F(t0), rot=(0, 0, 0))
    for (ta, xa, ya), (tb, xb, yb) in zip(path, path[1:]):
        steps = max(2, int((tb - ta) / 0.15))
        for i in range(1, steps + 1):
            t = ta + (tb - ta) * i / steps
            u = i / steps
            bob = 0.035 * abs(math.sin((t - t0) * math.pi * 1.7))
            K(root, F(t), loc=(L(xa, xb, u), L(ya, yb, u), zbase + bob))
            if legL:
                ph = math.sin((t - t0) * 2 * math.pi / 1.176)
                K(legL, F(t), rot=(0.42 * ph, 0, 0)); K(legR, F(t), rot=(-0.42 * ph, 0, 0))
    te = path[-1][0]
    if legL: K(legL, F(te) + 1, rot=(0, 0, 0)); K(legR, F(te) + 1, rot=(0, 0, 0))

# ---- TRUMP: at the podium from frame 0 (rally already live), escort delayed to 57
TRUMP_ALL = [TRUMP['root']] + list(TRUMP['root'].children_recursive)
for e in ('shock', 'gritted'):
    for o in TRUMP['faces'][e]: o.hide_render = True
KV(TRUMP['faces']['grin'], 0, True); KV(TRUMP['faces']['shock'], 0, False); KV(TRUMP['faces']['gritted'], 0, False)
KV(TRUMP['faces']['grin'], F(27.2), False); KV(TRUMP['faces']['shock'], F(27.2), True)
KV(TRUMP['faces']['shock'], F(48.6), False); KV(TRUMP['faces']['gritted'], F(48.6), True)
K(TRUMP['root'], 0, loc=(0.8, 8.35, DECK_Z))
K(TRUMP['root'], F(57.0), loc=(0.8, 8.35, DECK_Z))
walk_keys(TRUMP['root'], TRUMP['legL'], TRUMP['legR'], [(57.0, 0.8, 8.35), (59.9, -3.2, 6.7)], DECK_Z)
K(TRUMP['root'], F(59.97), loc=(-3.2, 6.7, DECK_Z))
# ---- TRUMP torso (crouch / bend) — local keys
TG = TRUMP['torsoG']
TG0 = TG.location.copy()   # build-local base (keep-transform parenting): keyframe TG0 + root-frame deltas ONLY
K(TG, 0, loc=TG0, rot=(0, 0, 0))
K(TG, F(28.6), loc=TG0, rot=(0, 0, 0))
K(TG, F(30.0), loc=(TG0.x, TG0.y - 0.07, TG0.z - 0.32), rot=(0.55, 0, 0))
K(TG, F(44.0), loc=(TG0.x, TG0.y - 0.07, TG0.z - 0.32), rot=(0.55, 0, 0))
K(TG, F(46.0), loc=TG0, rot=(0, 0, 0))
K(TG, F(47.4), loc=TG0, rot=(0, 0, 0))
K(TG, F(47.9), loc=(TG0.x, TG0.y - 0.05, TG0.z - 0.15), rot=(0.50, 0, 0))   # shoes bend
K(TG, F(48.9), loc=TG0, rot=(0, 0, 0))
K(TG, F(59.97), loc=TG0, rot=(0, 0, 0))
# ---- TRUMP head looks (scanning the crowd while he speaks; chart turn 22-25)
HG = TRUMP['headG']
for fr, rz in ((0, 0.0), (F(3), 0.10), (F(6), -0.08), (F(9), 0.06), (F(13), 0.12), (F(16), -0.10), (F(19), 0.08), (F(20.5), 0.10),
               (F(22), 0.48), (F(25), 0.48), (F(25.8), 0.0), (F(27.2), 0.0)):
    K(HG, fr, rot=(0, 0, rz))
K(HG, F(27.8), rot=(0.15, 0, -0.20))
K(HG, F(30.0), rot=(0.35, 0, 0.0))
K(HG, F(46.0), rot=(0.10, 0, 0.0))
K(HG, F(49.2), rot=(-0.08, 0, 0.0))
K(HG, F(59.97), rot=(-0.08, 0, 0.0))
# ---- TRUMP arms (gestures through the speech; point at chart; fist at the rise)
AR = TRUMP['armR']
for fr, rx, rz in ((0, 0.0, 0.0), (F(5), -0.5, 0.0), (F(6.5), 0.0, 0.0), (F(9), -0.6, -0.1),
                   (F(11), -0.2, 0.0), (F(13), -0.55, 0.0), (F(14.5), 0.0, 0.0), (F(17), -0.5, 0.0), (F(19), -0.2, 0.0),
                   (F(20), -0.2, 0.0), (F(21), -1.30, -0.25), (F(24.5), -1.30, -0.25),
                   (F(25.5), -0.3, 0.0), (F(27), 0.0, 0.0), (F(27.4), -1.9, 0.3),
                   (F(28.2), -0.8, 0.0), (F(30), -0.4, 0.0), (F(46), -0.4, 0.0),
                   (F(47.9), -0.9, 0.0), (F(48.9), -0.4, 0.0), (F(49.2), -2.95, 0.0),
                   (F(50), -2.85, 0.0), (F(51), -2.95, 0.0), (F(52), -2.90, 0.0),
                   (F(57), -2.90, 0.0), (F(58.5), -0.6, 0.0), (F(59.97), -0.3, 0.0)):
    K(AR, fr, rot=(rx, 0, rz))
AL = TRUMP['armL']
for fr, rx in ((0, 0.0), (F(30), -0.7), (F(46), 0.0), (F(49.5), -0.5), (F(52), 0.0), (F(59.97), 0.0)):
    K(AL, fr, rot=(rx, 0, 0))
# ---- AGENTS: posts -> head scans -> converge with the sprint -> pile -> escort
AG_ESC_AGENT = [(-4.6, 5.7), (-1.9, 7.9), (-4.8, 7.7), (-2.3, 7.9)]
for ai, A in enumerate(AGENTS):
    px, py = AG_POST[ai]; rx, ry = AG_RING[ai]; ex, ey = AG_ESC_AGENT[ai]
    K(A['root'], 0, loc=(px, py, DECK_Z))
    K(A['root'], F(30.5), loc=(px, py, DECK_Z))
    walk_keys(A['root'], A['legL'], A['legR'], [(30.5, px, py), (35.5, rx, ry)], DECK_Z)
    K(A['root'], F(57.0), loc=(rx, ry, DECK_Z))
    walk_keys(A['root'], A['legL'], A['legR'], [(57.0, rx, ry), (59.9, ex, ey)], DECK_Z)
    K(A['root'], F(59.97), loc=(ex, ey, DECK_Z))
    TG2 = A['torsoG']
    A0 = TG2.location.copy()   # build-local base (keep-transform parenting)
    K(TG2, 0, loc=A0, rot=(0, 0, 0))
    K(TG2, F(35.5), loc=A0, rot=(0, 0, 0))
    K(TG2, F(37.0), loc=(A0.x, A0.y - 0.05, A0.z - 0.26), rot=(0.50, 0, 0))
    K(TG2, F(46.5), loc=(A0.x, A0.y - 0.05, A0.z - 0.26), rot=(0.50, 0, 0))
    K(TG2, F(48.0), loc=A0, rot=(0, 0, 0))
    K(TG2, F(59.97), loc=A0, rot=(0, 0, 0))
    for arm in ('armL', 'armR'):
        K(A[arm], 0, rot=(0, 0, 0))
        K(A[arm], F(35.5), rot=(0, 0, 0))
        K(A[arm], F(37.0), rot=(-0.85, 0, 0))
        K(A[arm], F(46.5), rot=(-0.85, 0, 0))
        K(A[arm], F(48.0), rot=(-0.30, 0, 0))
        K(A[arm], F(52.0), rot=(0, 0, 0))
        K(A[arm], F(59.97), rot=(0, 0, 0))
    AHG = A['headG']   # idle head scans on post; snap to the rooftop at the pops; down in the pile
    for tt_ in (0.0, 3.5, 7.0, 10.5, 14.0, 17.5, 21.0, 24.5):
        K(AHG, F(tt_), rot=(0, 0, round(0.28 * math.sin(tt_ * 0.45 + ai * 1.7), 3)))
    K(AHG, F(27.4), rot=(0, 0, -0.50))
    K(AHG, F(29.5), rot=(0, 0, -0.20))
    K(AHG, F(31.0), rot=(0, 0, 0.0))
    K(AHG, F(37.0), rot=(0.30, 0, 0.0))
    K(AHG, F(46.5), rot=(0.30, 0, 0.0))
    K(AHG, F(48.5), rot=(0, 0, 0.0))
    K(AHG, F(59.97), rot=(0, 0, 0.15 if ai % 2 == 0 else -0.15))
# ---- MEDIC
K(MEDIC, 0, loc=(11.5, -1.0, 0))
walk_keys(MEDIC, None, None, [(36.0, 11.5, -1.0), (42.0, 9.8, 2.6)], 0)
K(MEDIC, F(59.97), loc=(9.8, 2.6, 0))
# ---- CROWD rows: constant idle sway + duck 28.5-44.5
for ri, re_ in enumerate(ROW_EMPTIES):
    y = 3.4 - ri * 1.35; z = (3.4 - y) / 1.35 * 0.22
    dip = min(0.18, max(0.0, z - 0.02))   # never sink a row below its ground/step level
    _ts = [x * 2.5 for x in range(24)] + [28.5, 30.0, 43.0, 44.5, 59.97]
    for t in sorted(set(_ts)):
        duck = ss(28.5, 30.0, t) * (1 - ss(43.0, 44.5, t))
        zo = 0.02 * math.sin(t * 0.55 + ri * 1.3) - dip * duck
        K(re_, F(t), loc=(0, y, z + zo), rot=(0.10 * duck, 0, 0.008 * math.sin(t * 0.4 + ri)))
# ---- CHEER arms: opening swell + mid cheer + USA 48.8-56
for piv, ph in CHEER_ARMS:
    K(piv, 0, rot=(0, 0, 0))
    K(piv, F(1.2), rot=(0, 0, 0))
    K(piv, F(1.8), rot=(-2.5, 0, 0))
    K(piv, F(4.6), rot=(-2.5, 0, 0))
    K(piv, F(5.4), rot=(0, 0, 0))
    K(piv, F(18.0), rot=(0, 0, 0))
    K(piv, F(18.6), rot=(-2.4, 0, 0))
    K(piv, F(20.5), rot=(-2.4, 0, 0))
    K(piv, F(21.2), rot=(0, 0, 0))
    K(piv, F(48.8), rot=(0, 0, 0))
    K(piv, F(49.4), rot=(-2.6, 0, 0))
    K(piv, F(55.0), rot=(-2.6, 0, 0))
    K(piv, F(56.0), rot=(0, 0, 0))
    K(piv, F(59.97), rot=(0, 0, 0))
# ---- CAMERA: AGENT POV — posted at the stage edge, then whip / sprint / pile / rise / escort.
# Continuous path: keys sampled every 3 frames from piecewise key lists + handheld noise.
def interp_keys(keys, t, smooth=True):
    if t <= keys[0][0]: return keys[0][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if ta <= t <= tb:
            u = (t - ta) / (tb - ta)
            if smooth: u = u * u * (3 - 2 * u)
            return va + (vb - va) * u if isinstance(va, Vector) else va + (vb - va) * u
    return keys[-1][1]

TH_S = Vector((0.8, 8.35, 2.59))    # Trump head, standing
POS_KEYS = [
    (0.0, Vector((3.4, 6.3, 2.62))), (11.0, Vector((3.4, 6.3, 2.62))),
    (13.0, Vector((3.15, 6.15, 2.60))), (26.0, Vector((3.3, 6.25, 2.62))),
    (27.2, Vector((3.3, 6.25, 2.62))), (27.6, Vector((3.3, 6.25, 2.50))),
    (28.6, Vector((3.3, 6.25, 2.62))), (31.0, Vector((3.3, 6.25, 2.62))),
    (32.0, Vector((3.05, 5.85, 2.58))), (33.0, Vector((2.45, 6.0, 2.60))),
    (34.0, Vector((1.5, 6.5, 2.45))), (35.0, Vector((0.5, 6.7, 2.15))),
    (36.0, Vector((-0.55, 7.05, 1.92))), (37.0, Vector((-1.05, 7.25, 1.85))),
    (44.0, Vector((-1.05, 7.25, 1.83))), (47.0, Vector((-0.95, 7.15, 2.0))),
    (49.0, Vector((-0.55, 6.95, 2.35))), (52.0, Vector((-0.5, 7.0, 2.36))),
    (57.0, Vector((-0.45, 7.05, 2.36))), (58.5, Vector((-1.2, 6.5, 2.42))),
    (59.97, Vector((-2.2, 5.95, 2.45))),
]
TGT_KEYS = [
    (0.0, TH_S), (2.8, TH_S),
    (4.2, Vector((-1.5, 0.5, 1.7))), (6.0, Vector((-5.5, -3.0, 1.5))),
    (7.5, Vector((-1.0, 2.0, 1.9))), (9.0, TH_S), (11.5, TH_S),
    (13.0, Vector((7.0, -10.0, 4.5))), (14.5, Vector((17.0, -19.0, 6.9))),
    (16.0, Vector((10.0, -8.0, 3.5))), (17.5, TH_S), (21.5, TH_S),
    (23.0, Vector((3.2, 9.0, 2.9))), (24.3, Vector((3.2, 9.0, 2.9))),
    (25.2, TH_S), (27.2, TH_S),
    (27.5, Vector((17.0, -19.0, 6.9))), (28.6, Vector((17.0, -19.0, 6.9))),
    (29.0, Vector((0.8, 8.3, 2.3))), (31.0, Vector((0.9, 8.0, 2.1))),
    (32.5, Vector((1.0, 7.9, 2.05))), (36.0, Vector((0.8, 8.25, 2.0))),
    (44.0, Vector((0.8, 8.25, 2.0))), (47.0, Vector((0.8, 8.3, 2.2))),
    (49.0, TH_S), (57.0, TH_S),
    (58.5, Vector((-1.0, 7.5, 2.45))), (59.97, Vector((-3.0, 6.8, 2.4))),
]
LENS_KEYS = [(0.0, 40.0), (2.8, 38.0), (4.2, 30.0), (7.5, 34.0), (9.0, 42.0), (11.5, 42.0),
             (13.0, 50.0), (14.5, 58.0), (16.0, 46.0), (17.5, 42.0), (21.5, 44.0),
             (23.0, 34.0), (24.3, 34.0), (25.2, 46.0), (27.2, 44.0), (27.5, 40.0),
             (28.6, 40.0), (29.0, 40.0), (31.0, 26.0), (36.0, 30.0), (44.0, 30.0),
             (47.0, 34.0), (49.0, 40.0), (57.0, 38.0), (59.97, 34.0)]

def handheld_pos(t):
    v = Vector((0.012 * math.sin(t * 0.9 + 1.0), 0.010 * math.sin(t * 1.13 + 0.4),
                0.008 * math.sin(t * 0.71 + 2.0)))
    for p in (27.2, 27.6, 28.1):   # shot flinches
        if p <= t < p + 0.6:
            d = t - p
            amp = 0.045 * math.exp(-d / 0.18)
            v.x += amp * math.sin(47 * d); v.z += amp * math.cos(39 * d)
    if 31.0 <= t < 36.0:           # running bob + sway
        ph = (t - 31.0) * 2 * math.pi * 1.85
        v.z += 0.055 * abs(math.sin(ph)); v.x += 0.025 * math.sin(ph)
    if 36.0 <= t < 48.0:           # pile breathing
        v.z += 0.016 * math.sin((t - 36.0) * 2 * math.pi * 0.30)
        v.x += 0.010 * math.sin((t - 36.0) * 2 * math.pi * 0.30 + 1.0)
    return v

def handheld_tgt(t):
    s = 0.4 if 36.0 <= t < 48.0 else (2.0 if 31.0 <= t < 36.0 else 1.0)
    return Vector((0.020 * s * math.sin(t * 1.7), 0.015 * s * math.sin(t * 1.3 + 1.0),
                   0.012 * s * math.sin(t * 1.9 + 0.5)))

_key_frames = set(range(0, 1800, 3)) | {1799}
for _kl in (POS_KEYS, TGT_KEYS, LENS_KEYS):
    for _kt, _ in _kl:
        _key_frames.add(F(_kt))
for f in sorted(_key_frames):
    if f < 0 or f > 1799: continue
    t = f / FPS
    CAM.location = interp_keys(POS_KEYS, t, smooth=False) + handheld_pos(t)
    CAM.keyframe_insert('location', frame=f)
    CAMTGT.location = interp_keys(TGT_KEYS, t, smooth=True) + handheld_tgt(t)
    CAMTGT.keyframe_insert('location', frame=f)
    CAM.data.lens = interp_keys(LENS_KEYS, t, smooth=False)
    CAM.data.keyframe_insert('lens', frame=f)
# ---- POV HANDS (camera-parented): agent's own suit arms — post / radio / startle / sprint pump / pile cover / escort
LOW_L = ((-0.36, -0.46, -0.50), (0.20, 0, 0.10)); LOW_R = ((0.36, -0.46, -0.50), (0.20, 0, -0.10))
RADIO_R = ((0.30, -0.05, -0.35), (0.50, 0, -0.20))
UP_L = ((-0.30, -0.10, -0.45), (0.40, 0, 0.15)); UP_R = ((0.30, -0.10, -0.45), (0.40, 0, -0.15))
COVER_L = ((-0.17, -0.16, -0.52), (0.85, 0, 0.05)); COVER_R = ((0.17, -0.16, -0.52), (0.85, 0, -0.05))
BACK_R = ((0.26, -0.14, -0.55), (0.70, 0, -0.10)); GUARD_L = ((-0.30, -0.08, -0.45), (0.45, 0, 0.20))
for parts in (PARTS_L, PARTS_R_ALL):
    for o in parts: o.hide_render = True
K(HAND_L, 0, loc=LOW_L[0], rot=LOW_L[1]); KV(PARTS_L, 0, True)
K(HAND_R, 0, loc=LOW_R[0], rot=LOW_R[1]); KV(PARTS_R, 0, True)
K(HAND_R, F(8.2), loc=LOW_R[0], rot=LOW_R[1])
K(HAND_R, F(8.6), loc=RADIO_R[0], rot=RADIO_R[1])      # earpiece check-in
K(HAND_R, F(9.6), loc=RADIO_R[0], rot=RADIO_R[1])
K(HAND_R, F(10.1), loc=LOW_R[0], rot=LOW_R[1])
K(HAND_L, F(27.3), loc=LOW_L[0], rot=LOW_L[1]); K(HAND_R, F(27.3), loc=LOW_R[0], rot=LOW_R[1])
K(HAND_L, F(27.55), loc=UP_L[0], rot=UP_L[1]); K(HAND_R, F(27.55), loc=UP_R[0], rot=UP_R[1])   # startle
K(HAND_R, F(28.4), loc=RADIO_R[0], rot=RADIO_R[1])     # hand to earpiece for the radio calls
K(HAND_R, F(30.6), loc=RADIO_R[0], rot=RADIO_R[1])
# sprint pump 31-36: alternating swings
PUMP_FL = ((-0.30, -0.28, -0.60), (0.55, 0, 0.08)); PUMP_BL = ((-0.37, -0.50, -0.40), (0.05, 0, 0.08))
PUMP_FR = ((0.30, -0.28, -0.60), (0.55, 0, -0.08)); PUMP_BR = ((0.37, -0.50, -0.40), (0.05, 0, -0.08))
_tt = 31.0; _ph = 0
while _tt <= 35.95:
    if _ph % 2 == 0:
        K(HAND_L, F(_tt), loc=PUMP_FL[0], rot=PUMP_FL[1]); K(HAND_R, F(_tt), loc=PUMP_BR[0], rot=PUMP_BR[1])
    else:
        K(HAND_L, F(_tt), loc=PUMP_BL[0], rot=PUMP_BL[1]); K(HAND_R, F(_tt), loc=PUMP_FR[0], rot=PUMP_FR[1])
    _tt += 0.27; _ph += 1
K(HAND_L, F(36.2), loc=COVER_L[0], rot=COVER_L[1]); K(HAND_R, F(36.2), loc=COVER_R[0], rot=COVER_R[1])   # the pile: arms over him
for _tt, _dz in ((40.0, -0.55), (44.0, -0.52), (47.0, -0.54)):
    K(HAND_L, F(_tt), loc=(COVER_L[0][0], COVER_L[0][1], _dz), rot=COVER_L[1])
    K(HAND_R, F(_tt), loc=(COVER_R[0][0], COVER_R[0][1], _dz), rot=COVER_R[1])
K(HAND_R, F(48.2), loc=BACK_R[0], rot=BACK_R[1])       # right hand to his back for the rise
K(HAND_L, F(49.5), loc=GUARD_L[0], rot=GUARD_L[1])     # left hand up, scanning
K(HAND_L, F(59.97), loc=GUARD_L[0], rot=GUARD_L[1])
K(HAND_R, F(59.97), loc=BACK_R[0], rot=BACK_R[1])      # still on his back at the steps
# ---- force LINEAR interpolation everywhere (cuts stay cuts)
try:
    for act in bpy.data.actions:
        for layer in act.layers:
            for strip in layer.strips:
                for fc in strip.channelbag.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
except Exception:
    try:
        for act in bpy.data.actions:
            for fc in act.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    except Exception:
        pass

# ---------------------------------------------------------------- modes
scene.frame_start = 0
scene.frame_end = 1799
if CHECK:
    problems = 0; samples = 0
    dg = bpy.context.evaluated_depsgraph_get()
    for f in range(0, 1800, 20):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        samples += 1
        cam_pos = CAM.matrix_world.translation
        for R in [TRUMP] + AGENTS:
            rp = R['root'].matrix_world.translation; hp = R['headG'].matrix_world.translation
            if ((hp.x - rp.x) ** 2 + (hp.y - rp.y) ** 2) ** 0.5 > 1.3 or hp.z < rp.z + 0.8:
                problems += 1
                print('BLOCKY_CHECK rig-displaced frame', f, R['root'].name,
                      tuple(round(v, 2) for v in hp), tuple(round(v, 2) for v in rp))
        for root in FIG_ROOTS:
            if root.matrix_world.translation.z < -0.02:
                problems += 1
                print('BLOCKY_CHECK below-ground frame', f, root.name, root.matrix_world.translation.z)
            for o in [root] + list(root.children_recursive):
                if o.type != 'MESH': continue
                c = o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8.0)
                if (c - cam_pos).length < 0.55:
                    problems += 1
                    print('BLOCKY_CHECK hit frame', f, o.name, (c - cam_pos).length)
    print('BLOCKY_CHECK %d frames %d problems' % (samples, problems))
elif STILLS:
    scene.render.image_settings.file_format = 'PNG'
    for ts in STILLS.split(','):
        t = float(ts); f = F(t)
        scene.frame_set(f)
        scene.render.filepath = os.path.join(OUTDIR, 'f_%05d.png' % f)
        bpy.ops.render.render(write_still=True)
        print('BLOCKY3D still written:', scene.render.filepath)
    print('BLOCKY3D_STILLS_DONE')
else:
    scene.frame_start = FSTART; scene.frame_end = FEND
    try: scene.render.image_settings.media_type = 'VIDEO'   # Blender 5.x: unlocks the FFMPEG file_format enum
    except Exception: pass
    scene.render.image_settings.file_format = 'FFMPEG'
    scene.render.ffmpeg.format = 'MPEG4'
    scene.render.ffmpeg.codec = 'H264'
    scene.render.ffmpeg.constant_rate_factor = 'HIGH'
    scene.render.ffmpeg.ffmpeg_preset = 'GOOD'
    out = os.path.join(OUTDIR, 'POV_Trump_Part1_agent_raw.mp4')
    scene.render.filepath = out
    bpy.ops.render.render(animation=True)
    open(out + '.done', 'w').write('done frames %d..%d\n' % (FSTART, FEND))
    print('BLOCKY3D_RENDER_DONE', out)
