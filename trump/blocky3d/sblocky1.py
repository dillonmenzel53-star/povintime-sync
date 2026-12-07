"""BLOCKY 3D test stills — Trump Butler Part 1, "Roblox kit" direction.
Real Blender 3D but cube-built and simple: flat colours, no textures, faces are
geometry plates on the cube heads. Renders 3 stills only (chart / shock / rise).
Usage: blender -b --factory-startup -P sblocky1.py -- <outdir>
Env BLOCKY_DRY=1 builds shot 1 only and skips rendering (VM logic check).
"""
import bpy, os, sys, math, random
from mathutils import Vector

# ---------------------------------------------------------------- args / setup
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUTDIR = argv[0] if argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stills')
DRY = os.environ.get('BLOCKY_DRY') == '1'
os.makedirs(OUTDIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
try:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 16
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'Standard'

world = bpy.data.worlds.get('World') or bpy.data.worlds.new('World')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs[0].default_value = (0.42, 0.64, 0.96, 1.0)   # flat sky blue
bg.inputs[1].default_value = 1.15

sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
sun.data.energy = 2.6
sun.data.angle = 0.35
sun.rotation_euler = (math.radians(52), math.radians(-12), math.radians(-28))
scene.collection.objects.link(sun)

# ---------------------------------------------------------------- materials
MATS = {}
def mat(name, rgb):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*rgb, 1.0)
    bsdf.inputs['Roughness'].default_value = 1.0
    MATS[name] = m
    return m

SKIN_TONES = [(0.96, 0.78, 0.62), (0.85, 0.62, 0.45), (0.62, 0.42, 0.28), (0.98, 0.85, 0.70)]
SHIRT_COLS = [(0.85, 0.20, 0.20), (0.20, 0.35, 0.85), (0.95, 0.95, 0.95), (0.25, 0.65, 0.30),
              (0.95, 0.60, 0.15), (0.55, 0.30, 0.75), (0.15, 0.70, 0.70), (0.90, 0.45, 0.60)]
NAVY = mat('navy', (0.07, 0.12, 0.32)); WHITE = mat('white', (0.97, 0.97, 0.97))
RED = mat('red', (0.80, 0.08, 0.12)); BLACK = mat('black', (0.05, 0.05, 0.06))
BLONDE = mat('blonde', (0.98, 0.80, 0.25)); BROWN = mat('brown', (0.40, 0.26, 0.14))
GREY = mat('grey', (0.45, 0.47, 0.50)); DARKGREY = mat('darkgrey', (0.22, 0.23, 0.25))
SKIN_MATS = [mat('skin%d' % i, c) for i, c in enumerate(SKIN_TONES)]
SHIRT_MATS = [mat('shirt%d' % i, c) for i, c in enumerate(SHIRT_COLS)]
GRASS = mat('grass', (0.30, 0.62, 0.25)); DECKM = mat('deck', (0.55, 0.42, 0.32))
CHART_BLUE = mat('chartblue', (0.15, 0.35, 0.90))

# ---------------------------------------------------------------- helpers
def box(name, loc, size, material, rot=(0.0, 0.0, 0.0), parent=None, coll=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.dimensions = size
    o.rotation_euler = rot
    if material:
        o.data.materials.append(material)
    if parent:
        o.parent = parent
        # keep world transform when parenting
        o.matrix_parent_inverse = parent.matrix_world.inverted()
    if coll is not None:
        coll.append(o)
    return o

def beam(name, p1, p2, thick, material, coll=None):
    """Box stretched between two points (arms, poles, flag sticks)."""
    p1, p2 = Vector(p1), Vector(p2)
    mid = (p1 + p2) / 2.0
    d = p2 - p1
    length = d.length
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=mid)
    o = bpy.context.active_object
    o.name = name
    o.dimensions = (thick, thick, length)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    if material:
        o.data.materials.append(material)
    if coll is not None:
        coll.append(o)
    return o

def disc(name, loc, radius, material, coll=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=0.014, location=loc,
                                        rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object
    o.name = name
    if material:
        o.data.materials.append(material)
    if coll is not None:
        coll.append(o)
    return o

def torus(name, loc, major, minor, material, coll=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, location=loc,
                                     rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object
    o.name = name
    if material:
        o.data.materials.append(material)
    if coll is not None:
        coll.append(o)
    return o

def delete_all(objs):
    for o in list(objs):
        bpy.data.objects.remove(o, do_unlink=True)

def look(cam, target):
    d = Vector(target) - cam.location
    cam.rotation_mode = 'QUATERNION'
    cam.rotation_quaternion = d.to_track_quat('-Z', 'Y')

def new_camera(name, loc, target, lens):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cam = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(cam)
    cam.location = loc
    look(cam, target)
    return cam

# ---------------------------------------------------------------- faces
def trump_face(head_c, expr, coll):
    """Flat geometry face on the front (-Y) of Trump's head cube (0.44 wide)."""
    hx, hy, hz = head_c
    fy = hy - 0.228                      # just proud of the head front
    if expr in ('grin', 'shock'):
        r = 0.058 if expr == 'shock' else 0.050
        for sx in (-1, 1):
            disc('eye', (hx + sx * 0.088, fy, hz + 0.03), r, WHITE, coll)
            disc('pupil', (hx + sx * 0.088, fy - 0.010, hz + 0.03), 0.023, BLACK, coll)
    else:  # gritted: slit eyes
        for sx in (-1, 1):
            box('eye', (hx + sx * 0.088, fy, hz + 0.03), (0.085, 0.016, 0.020), BLACK, coll=coll)
    # brows
    if expr == 'grin':
        for sx in (-1, 1):
            box('brow', (hx + sx * 0.088, fy, hz + 0.125), (0.105, 0.018, 0.026), BROWN,
                rot=(0, 0, sx * 0.18), coll=coll)
    elif expr == 'shock':
        for sx in (-1, 1):
            box('brow', (hx + sx * 0.088, fy, hz + 0.150), (0.105, 0.018, 0.026), BROWN,
                rot=(0, 0, -sx * 0.30), coll=coll)
    else:  # gritted: brows angled down toward centre
        for sx in (-1, 1):
            box('brow', (hx + sx * 0.085, fy, hz + 0.118), (0.110, 0.018, 0.028), BROWN,
                rot=(0, 0, sx * 0.48), coll=coll)
    # mouth
    mz = hz - 0.105
    if expr == 'grin':   # white teeth plate + black outline = big grin
        box('mouthbk', (hx, fy + 0.002, mz), (0.200, 0.014, 0.082), BLACK, coll=coll)
        box('mouth', (hx, fy - 0.006, mz), (0.180, 0.014, 0.062), WHITE, coll=coll)
        box('mouthln', (hx, fy - 0.014, mz), (0.180, 0.010, 0.012), BLACK, coll=coll)
    elif expr == 'shock':  # O mouth
        torus('mouth', (hx, fy - 0.004, mz), 0.036, 0.013, BLACK, coll)
    else:  # gritted teeth
        box('mouthbk', (hx, fy + 0.002, mz), (0.210, 0.014, 0.075), BLACK, coll=coll)
        box('mouth', (hx, fy - 0.006, mz), (0.190, 0.014, 0.056), WHITE, coll=coll)
        for gx in (-0.055, 0.0, 0.055):
            box('tooth', (hx + gx, fy - 0.014, mz), (0.013, 0.010, 0.056), BLACK, coll=coll)
        box('mouthln', (hx, fy - 0.014, mz + 0.002), (0.190, 0.010, 0.011), BLACK, coll=coll)

def agent_face(head_c, coll):
    hx, hy, hz = head_c
    fy = hy - 0.218
    box('shades', (hx, fy, hz + 0.035), (0.40, 0.018, 0.095), BLACK, coll=coll)
    # frown: two short boxes angled like an inverted V (low in the middle)
    for sx in (-1, 1):
        box('frown', (hx + sx * 0.052, fy, hz - 0.115), (0.095, 0.015, 0.020), BLACK,
            rot=(0, 0, sx * 0.38), coll=coll)
    box('earpiece', (hx + 0.225, hy, hz + 0.01), (0.03, 0.06, 0.07), BLACK, coll=coll)

def crowd_face(head_c, coll, happy=True):
    hx, hy, hz = head_c
    fy = hy - 0.185
    for sx in (-1, 1):
        box('ceye', (hx + sx * 0.062, fy, hz + 0.025), (0.030, 0.010, 0.042), BLACK, coll=coll)
    if happy:
        box('cmouth', (hx, fy, hz - 0.075), (0.075, 0.010, 0.016), BLACK, coll=coll)
    else:
        torus('cmouth', (hx, fy - 0.002, hz - 0.075), 0.026, 0.010, BLACK, coll)

# ---------------------------------------------------------------- people
def trump_figure(x, y, z, pose, expr, coll):
    """Blocky Trump standing with feet at z. pose: point / duck / fist."""
    g = []
    skin = SKIN_MATS[0]
    if pose == 'duck':
        # crouched behind podium: torso low, head just above podium line
        box('t_legs', (x, y, z + 0.22), (0.44, 0.30, 0.44), NAVY, coll=g)
        box('t_torso', (x, y, z + 0.62), (0.64, 0.36, 0.55), NAVY, coll=g)
        head_c = (x, y, z + 1.06)
    else:
        box('t_legL', (x - 0.13, y, z + 0.30), (0.19, 0.26, 0.60), NAVY, coll=g)
        box('t_legR', (x + 0.13, y, z + 0.30), (0.19, 0.26, 0.60), NAVY, coll=g)
        box('t_torso', (x, y, z + 0.97), (0.66, 0.37, 0.74), NAVY, coll=g)
        head_c = (x, y, z + 1.62)
    box('t_shirt', (x, y - 0.175, head_c[2] - 0.42), (0.30, 0.03, 0.52), WHITE, coll=g)
    box('t_tie', (x, y - 0.195, head_c[2] - 0.44), (0.11, 0.03, 0.46), RED, coll=g)
    box('t_head', head_c, (0.44, 0.44, 0.46), skin, coll=g)
    # blonde sweep: top slab + front slab
    box('t_hair_top', (head_c[0], head_c[1] + 0.02, head_c[2] + 0.26), (0.48, 0.48, 0.13), BLONDE, coll=g)
    box('t_hair_front', (head_c[0], head_c[1] - 0.17, head_c[2] + 0.17), (0.48, 0.15, 0.17), BLONDE,
        rot=(math.radians(-18), 0, 0), coll=g)
    trump_face(head_c, expr, g)
    sh = (head_c[2] - 0.30)  # shoulder height
    if pose == 'point':
        beam('t_arm_point', (x + 0.38, y, sh), (x + 1.05, y - 0.10, sh + 0.06), 0.15, NAVY, g)
        beam('t_arm_down', (x - 0.38, y, sh), (x - 0.46, y, sh - 0.52), 0.15, NAVY, g)
    elif pose == 'fist':
        beam('t_arm_fist', (x + 0.38, y, sh), (x + 0.44, y, sh + 0.62), 0.15, NAVY, g)
        box('t_fist', (x + 0.44, y, sh + 0.70), (0.17, 0.17, 0.17), skin, coll=g)
        beam('t_arm_down', (x - 0.38, y, sh), (x - 0.46, y, sh - 0.52), 0.15, NAVY, g)
    else:  # duck: arms braced down on podium
        beam('t_armL', (x - 0.38, y, sh), (x - 0.42, y - 0.38, sh - 0.34), 0.14, NAVY, g)
        beam('t_armR', (x + 0.38, y, sh), (x + 0.42, y - 0.38, sh - 0.34), 0.14, NAVY, g)
    coll.extend(g)
    return g

def agent_figure(x, y, z, pose, skin_i, coll):
    g = []
    skin = SKIN_MATS[skin_i % len(SKIN_MATS)]
    suit = BLACK
    if pose == 'lunge':
        box('a_torso', (x, y, z + 0.86), (0.60, 0.36, 0.72), suit, rot=(math.radians(-16), 0, 0), coll=g)
        box('a_legL', (x - 0.14, y + 0.10, z + 0.26), (0.18, 0.26, 0.55), suit, rot=(math.radians(18), 0, 0), coll=g)
        box('a_legR', (x + 0.14, y - 0.08, z + 0.26), (0.18, 0.26, 0.55), suit, rot=(math.radians(-14), 0, 0), coll=g)
        head_c = (x, y - 0.10, z + 1.48)
        beam('a_armL', (x - 0.36, y - 0.05, z + 1.12), (x - 0.40, y - 0.55, z + 0.95), 0.13, suit, g)
        beam('a_armR', (x + 0.36, y - 0.05, z + 1.12), (x + 0.40, y - 0.55, z + 0.95), 0.13, suit, g)
    else:
        box('a_legL', (x - 0.13, y, z + 0.29), (0.18, 0.25, 0.58), suit, coll=g)
        box('a_legR', (x + 0.13, y, z + 0.29), (0.18, 0.25, 0.58), suit, coll=g)
        box('a_torso', (x, y, z + 0.94), (0.62, 0.36, 0.72), suit, coll=g)
        box('a_shirt', (x, y - 0.175, z + 0.98), (0.24, 0.03, 0.5), WHITE, coll=g)
        box('a_tie', (x, y - 0.19, z + 0.98), (0.09, 0.03, 0.42), BLACK, coll=g)
        head_c = (x, y, z + 1.56)
        beam('a_armL', (x - 0.37, y, z + 1.22), (x - 0.43, y, z + 0.68), 0.13, suit, g)
        beam('a_armR', (x + 0.37, y, z + 1.22), (x + 0.43, y, z + 0.68), 0.13, suit, g)
    box('a_head', head_c, (0.42, 0.42, 0.44), skin, coll=g)
    box('a_hair', (head_c[0], head_c[1] + 0.03, head_c[2] + 0.235), (0.44, 0.44, 0.09), BLACK, coll=g)
    agent_face(head_c, g)
    coll.extend(g)
    return g

def crowd_person(x, y, z, rng, coll, face=False, cheer=False, duck=False):
    g = []
    shirt = SHIRT_MATS[rng.randrange(len(SHIRT_MATS))]
    skin = SKIN_MATS[rng.randrange(len(SKIN_MATS))]
    h = rng.uniform(0.94, 1.05)
    drop = 0.28 if duck else 0.0
    box('c_body', (x, y, z + (0.52 * h) - drop), (0.46, 0.28, 0.78 * h), shirt, coll=g)
    head_c = (x, y, z + (1.10 * h) - drop)
    box('c_head', head_c, (0.36, 0.36, 0.38), skin, coll=g)
    if rng.random() < 0.62:  # red cap slab
        box('c_cap', (head_c[0], head_c[1] - 0.03, head_c[2] + 0.20), (0.40, 0.40, 0.09), RED, coll=g)
        box('c_brim', (head_c[0], head_c[1] - 0.24, head_c[2] + 0.17), (0.38, 0.10, 0.04), RED, coll=g)
    if cheer:
        for sx in (-1, 1):
            beam('c_arm', (x + sx * 0.28, y, head_c[2] - 0.05), (x + sx * 0.40, y, head_c[2] + 0.52), 0.10, shirt, g)
    if face:
        crowd_face(head_c, g, happy=not duck)
    coll.extend(g)
    return g

# ---------------------------------------------------------------- static set
STATIC = []
# ground + apron
box('ground', (0, 2, -0.25), (90, 90, 0.5), GRASS, coll=STATIC)
box('apron', (0, 3.4, 0.02), (30, 7.5, 0.06), mat('dirt', (0.62, 0.52, 0.38)), coll=STATIC)
# stage deck + backdrop
box('deck', (0, 9.0, 0.50), (17, 6.5, 1.0), DECKM, coll=STATIC)
box('backdrop', (0, 12.4, 2.6), (17, 0.5, 5.2), mat('backdropc', (0.75, 0.78, 0.82)), coll=STATIC)
box('banner', (0, 12.12, 3.6), (10, 0.06, 1.1), NAVY, coll=STATIC)
# podium
box('podium', (0.8, 7.45, 1.55), (0.95, 0.6, 1.1), BROWN, coll=STATIC)
box('podium_top', (0.8, 7.45, 2.13), (1.1, 0.75, 0.08), BROWN, coll=STATIC)
# chart screen (audience right) + bars + arrow
box('screen', (5.1, 9.6, 3.1), (6.4, 0.35, 4.3), WHITE, coll=STATIC)
box('screen_frame', (5.1, 9.82, 3.1), (6.7, 0.18, 4.6), DARKGREY, coll=STATIC)
bar_data = [(-2.2, 1.1, RED), (-1.25, 1.9, CHART_BLUE), (-0.3, 2.9, RED), (0.65, 2.2, CHART_BLUE), (1.6, 3.3, RED)]
for bx, bh, bm in bar_data:
    box('bar', (5.1 + bx, 9.40, 1.55 + bh / 2.0), (0.62, 0.06, bh), bm, coll=STATIC)
beam('arrow1', (3.3, 9.38, 2.2), (5.6, 9.38, 4.1), 0.14, mat('arrow', (0.95, 0.55, 0.10)), STATIC)
beam('arrow2', (5.6, 9.38, 4.1), (6.9, 9.38, 4.75), 0.14, mat('arrow', (0.95, 0.55, 0.10)), STATIC)
box('arrowhead', (6.95, 9.38, 4.85), (0.42, 0.06, 0.42), mat('arrow', (0.95, 0.55, 0.10)), rot=(0, 0, math.radians(45)), coll=STATIC)
# flags flanking the stage
for fx in (-7.6, 8.6):
    beam('pole', (fx, 10.6, 0), (fx, 10.6, 5.6), 0.09, GREY, STATIC)
    for i in range(7):  # stripes
        m = RED if i % 2 == 0 else WHITE
        box('stripe', (fx + 0.85, 10.6, 5.15 - i * 0.155), (1.7, 0.04, 0.15), m, coll=STATIC)
    box('canton', (fx + 0.44, 10.58, 4.90), (0.82, 0.05, 0.55), CHART_BLUE, coll=STATIC)
# far background: two barns + block clouds
for bx, bw in ((-24, 10), (26, 12)):
    box('barn', (bx, 30, 2.2), (bw, 6, 4.4), mat('barn', (0.72, 0.66, 0.58)), coll=STATIC)
    box('barnroof', (bx, 30, 4.7), (bw + 1, 6.6, 0.7), mat('roof', (0.45, 0.30, 0.22)), coll=STATIC)
for cx, cy, cz, s in ((-18, 26, 17, 3.2), (14, 30, 19, 4.0), (30, 18, 15, 2.6), (-30, 14, 16, 2.8)):
    box('cloud', (cx, cy, cz), (s * 1.8, s * 0.8, s * 0.55), WHITE, coll=STATIC)
    box('cloud2', (cx + s * 0.7, cy, cz + s * 0.3), (s * 1.1, s * 0.7, s * 0.5), WHITE, coll=STATIC)

DECK_Z = 1.0

def render_shot(fname, cam):
    scene.camera = cam
    scene.render.filepath = os.path.join(OUTDIR, fname)
    bpy.ops.render.render(write_still=True)
    print('BLOCKY3D still written:', scene.render.filepath)

# ---------------------------------------------------------------- SHOT 1: chart
rng = random.Random(11)
shot = []
trump_figure(0.8, 8.35, DECK_Z, 'point', 'grin', shot)
agent_figure(-2.6, 8.6, DECK_Z, 'stand', 1, shot)
agent_figure(3.4, 10.9, DECK_Z, 'stand', 2, shot)
# crowd backs in front of the stage (facing +Y, away from camera)
for row in range(7):
    y = 3.4 - row * 1.35
    z = 0.0
    n = 13 - (row % 3)
    for i in range(n):
        x = -8.5 + i * (17.0 / max(n - 1, 1)) + rng.uniform(-0.3, 0.3)
        crowd_person(x, y + rng.uniform(-0.2, 0.2), z, rng, shot)
cam1 = new_camera('cam_chart', (0.4, -9.5, 3.6), (1.2, 8.6, 2.3), 30)
shot.append(cam1)
if DRY:
    print('BLOCKY3D_DRY objects:', len(bpy.data.objects))
    sys.exit(0)
render_shot('blocky_chart.png', cam1)
delete_all(shot)

# ---------------------------------------------------------------- SHOT 2: shock / drop
rng = random.Random(23)
shot = []
trump_figure(0.8, 8.15, DECK_Z + 0.12, 'duck', 'shock', shot)
agent_figure(-0.9, 7.7, DECK_Z, 'lunge', 1, shot)
agent_figure(2.6, 7.7, DECK_Z, 'lunge', 3, shot)
agent_figure(3.6, 9.6, DECK_Z, 'stand', 2, shot)
for row in range(6):
    y = 3.2 - row * 1.35
    n = 12 - (row % 3)
    for i in range(n):
        x = -8.0 + i * (16.0 / max(n - 1, 1)) + rng.uniform(-0.3, 0.3)
        crowd_person(x, y + rng.uniform(-0.2, 0.2), 0.0, rng, shot, duck=(rng.random() < 0.45))
cam2 = new_camera('cam_shock', (1.6, -4.6, 2.9), (0.9, 8.0, 1.9), 36)
shot.append(cam2)
render_shot('blocky_shock.png', cam2)
delete_all(shot)

# ---------------------------------------------------------------- SHOT 3: the rise
rng = random.Random(37)
shot = []
trump_figure(0.8, 7.1, DECK_Z, 'fist', 'gritted', shot)
agent_figure(-0.75, 7.25, DECK_Z, 'stand', 1, shot)
agent_figure(2.35, 7.25, DECK_Z, 'stand', 3, shot)
# cheering crowd on the deck behind + below the stage front, faces to camera
for i in range(9):
    x = -7.6 + i * 1.9 + rng.uniform(-0.25, 0.25)
    if abs(x - 0.8) < 1.6:
        continue
    crowd_person(x, 9.9, DECK_Z, rng, shot, face=True, cheer=True)
for row in range(3):
    y = 4.9 - row * 1.5
    for i in range(11):
        x = -8.2 + i * 1.65 + rng.uniform(-0.25, 0.25)
        crowd_person(x, y, 0.0, rng, shot, face=True, cheer=(rng.random() < 0.7))
cam3 = new_camera('cam_rise', (0.8, 0.4, 2.5), (0.8, 7.2, 2.35), 40)
shot.append(cam3)
render_shot('blocky_rise.png', cam3)
delete_all(shot)

print('BLOCKY3D_DONE stills=3 outdir=' + OUTDIR)
