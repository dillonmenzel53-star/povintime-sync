"""tprops.py — shared world for the Trump Butler rally episode (exec after chcore.py + povworld.py).
Butler Farm Show grounds, Sat 13 Jul 2024, golden hour. Layout (metres, ground z=0):
stage deck centred (0,0) top z=DECK, main crowd field at -Y, backdrop bleachers at +Y
(YOU sit row 4), AGR building far -Y. Characters are modern 2024 rally crowd — povworld's
LIFE.npc wardrobe is period tunic/stola, wrong here, so the crowd is hand-built like Harambe's."""
import random
DECK = 1.1
TRUMP_XY = (0.8, 0.35); PODIUM_XY = (0.8, -0.05)
def ROWTOP(k): return 0.5 + 0.48 * k
def ROWY(k): return 6.9 + 1.06 * k
SEAT = (0.5, ROWY(3)); EYE_Z = ROWTOP(3) + 1.62
TOWER_POS = [(-21, -6), (21, -6), (-21, -46), (21, -46), (-30, -20), (30, -20), (-14, -44), (14, -44)]
RALLY_TOPS = ['#c8102e', '#f4f4f2', '#1b2a4a', '#c8102e', '#e8e2d4', '#2a4a7a', '#8a2a2a', '#f4f4f2', '#3a5f9a', '#d88a3a']
RALLY_LEGS = ['#2a3a5c', '#1e1e22', '#6a5a42', '#3a4a6a', '#c8c0b0', '#2a2a38']

def set_sun(energy=3.4, az_south=0.35, el=0.62, col='#fff1dc'):
    d = Vector((math.sin(az_south), -math.cos(az_south), 0)) * math.cos(el) + Vector((0, 0, math.sin(el)))
    SUN.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); SUN.data.energy = energy; SUN.data.color = lin(col)

def finish_build():
    """shared post-build fixes (same pattern as hprops.finish_build)"""
    for _o in bpy.data.objects:
        if _o.name.startswith(('dome', 'hz_', 'mtn')): _o.visible_shadow = False
    if ENGINE == 'EEVEE':
        try: S.eevee.use_raytracing = False
        except Exception: pass
        for k_, v_ in (('shadow_maximum_resolution', 0.003), ('use_shadow_jitter', False)):
            try: setattr(SUN.data, k_, v_)
            except Exception: pass
        for k_, v_ in (('shadow_ray_count', 1), ('shadow_step_count', 4), ('use_shadows', True)):
            try: setattr(S.eevee, k_, v_)
            except Exception: pass

# ------------------------------------------------------------------ people
def _cap(P, name, col):
    box(name + 'cap', (0.21, 0.24, 0.09), (0, 0.01, 0.17), col, P.head, bevel=0.03)
    box(name + 'brim', (0.2, 0.14, 0.02), (0, -0.2, 0.13), col, P.head)

def rallygoer(name, seed):
    r = random.Random(seed)
    fem = r.random() < 0.45; kid = r.random() < 0.10
    P = Person(name, skin=r.choice(SKINS[1:6]), top=r.choice(RALLY_TOPS), legs=r.choice(RALLY_LEGS), shoes='#3a2a1a',
               hair=r.choice(HAIRS[:5]), hairstyle='bun' if fem else 'short', female=fem, kid=kid,
               h=0.6 if kid else r.uniform(0.94, 1.03))
    if r.random() < 0.45: _cap(P, name, '#c8102e' if r.random() < 0.75 else '#1b2a4a')
    return P

def trump():
    P = Person('trump', skin='#e8b48a', top='#f4f4f6', legs='#1a2744', shoes='#14100c', hair='#e8c57a',
               hairstyle='short', jacket='#1a2744', tie='#c41e3a', w=1.18, h=1.0)
    sphere('trumpswoop', (0.175, 0.19, 0.125), (0.01, -0.05, 0.115), '#e8c57a', P.head, seg=14, ring=8, rough=0.9)
    box('trumppin', (0.035, 0.014, 0.05), (0.13, -0.148, 0.44), '#d8b040', P.torso, emit=0.6)
    P.who = 'TRUMP'
    return P

def agent(name, female=False, skin='#e8b48a', hair='#1a1410'):
    P = Person(name, skin=skin, top='#f4f4f6', legs='#101014', shoes='#0c0c0e', hair=hair,
               hairstyle='bun' if female else 'short', female=female, jacket='#101014', tie='#101014')
    box(name + 'shades', (0.20, 0.03, 0.055), (0, -0.178, 0.045), '#0a0a0c', P.head)
    box(name + 'earpc', (0.03, 0.025, 0.05), (0.172, 0.01, 0.0), '#141414', P.head)
    box(name + 'radio', (0.06, 0.035, 0.13), (0.17, 0.135, 0.40), '#141414', P.torso)
    return P

def medic(name):
    P = Person(name, skin='#d29a6c', top='#f0f0ea', legs='#2a3446', shoes='#2a2018', hair='#3d2617', hairstyle='short')
    box(name + 'crossV', (0.05, 0.02, 0.17), (0, -0.132, 0.36), '#c8102e', P.torso)
    box(name + 'crossH', (0.17, 0.02, 0.05), (0, -0.132, 0.36), '#c8102e', P.torso)
    return P

HAIRCOLS = ['#2a1c10', '#4a3220', '#7a5a34', '#a8845c', '#c8b088', '#585048', '#8a8a86', '#1a1410']

def _doll_headgear(r, name, g, hz, face):
    """cap with brim OR hair on a doll head centred z=hz; face=+1 looks toward +Y, -1 toward -Y"""
    if r.random() < 0.42:
        col = '#c8102e' if r.random() < 0.7 else r.choice(['#1b2a4a', '#f4f4f2', '#2a4a7a'])
        box(name + 'cap', (0.21, 0.23, 0.085), (0, 0, hz + 0.13), col, g, bevel=0.03)
        box(name + 'brm', (0.2, 0.13, 0.02), (0, 0.155 * face, hz + 0.09), col, g)
    else:
        sphere(name + 'har', (0.165, 0.18, 0.13), (0, -0.015 * face, hz + 0.075), r.choice(HAIRCOLS), g, seg=9, ring=6)

def crowd_doll(name, seed, seated=False, face=1, gear=True):
    """cheap crowd figure on one root (7-9 parts, shared materials) — detailed enough to
    read as a person with arms/hair/cap at rally distance, costs nothing in the gate.
    Standing: root at ground. Seated: root at bench top, thighs forward."""
    r = random.Random(seed)
    g = empty(name)
    top = r.choice(RALLY_TOPS); legs = r.choice(RALLY_LEGS); skin = r.choice(SKINS[1:6])
    if seated:
        box(name + 'hip', (0.36, 0.26, 0.24), (0, 0, 0.30), legs, g, bevel=0.04)
        box(name + 'thi', (0.34, 0.52, 0.13), (0, -0.26 * face, 0.24), legs, g, bevel=0.03, rot=(0.35 * face, 0, 0))
        box(name + 'bod', (0.42, 0.25, 0.60), (0, 0, 0.72), top, g, bevel=0.05)
        box(name + 'arL', (0.11, 0.13, 0.5), (-0.285, 0, 0.66), top, g, bevel=0.03, rot=(0, 0, 0.10))
        box(name + 'arR', (0.11, 0.13, 0.5), (0.285, 0, 0.66), top, g, bevel=0.03, rot=(0, 0, -0.10))
        sphere(name + 'hed', (0.155, 0.17, 0.19), (0, 0, 1.24), skin, g, seg=10, ring=7)
        _doll_headgear(r, name, g, 1.24, face)
    else:
        box(name + 'leg', (0.34, 0.2, 0.8), (0, 0, 0.4), legs, g, bevel=0.03)
        box(name + 'bod', (0.42, 0.25, 0.62), (0, 0, 1.09), top, g, bevel=0.05)
        box(name + 'arL', (0.11, 0.13, 0.58), (-0.285, 0, 1.0), top, g, bevel=0.03, rot=(0, 0, 0.10))
        box(name + 'arR', (0.11, 0.13, 0.58), (0.285, 0, 1.0), top, g, bevel=0.03, rot=(0, 0, -0.10))
        sphere(name + 'hed', (0.155, 0.17, 0.19), (0, 0, 1.62), skin, g, seg=10, ring=7)
        _doll_headgear(r, name, g, 1.62, face)
        u = r.random() if gear else 0.5
        if u < 0.09:   # plain-colour sign on a stick (NO text)
            cyl(name + 'stk', 0.018, 1.05, (0.36, 0, 1.55), '#8a7355', g, verts=6)
            box(name + 'sgn', (0.54, 0.03, 0.38), (0.36, 0, 2.2), r.choice(['#f4f4f2', '#c8102e', '#1b2a4a', '#e8e2d4']), g, bevel=0.01)
        elif u < 0.16:   # small banner-flag on a stick
            cyl(name + 'stk', 0.016, 0.95, (-0.36, 0, 1.5), '#8a7355', g, verts=6)
            box(name + 'flg', (0.38, 0.02, 0.25), (-0.55, 0, 1.86), '#ffffff', g, img='t_banner.png')
    return g

def _tent(x, y, col):
    for dx in (-1.6, 1.6):
        for dy in (-1.3, 1.3):
            cyl('tpole', 0.04, 2.4, (x + dx, y + dy, 1.2), '#6a6e73', verts=6)
    box('tcan', (3.8, 3.2, 0.14), (x, y, 2.5), col)
    box('tpeak', (2.2, 1.8, 0.5), (x, y, 2.8), col)
    box('tcnt', (3.0, 0.8, 0.9), (x, y + 0.9, 0.45), '#7a6a52')

def _car(x, y, rot, col):
    g = empty('car'); g.location = (x, y, 0); g.rotation_euler = (0, 0, rot)
    box('carbod', (1.72, 4.3, 0.58), (0, 0, 0.58), col, g, bevel=0.09)
    box('carcab', (1.56, 2.1, 0.52), (0, -0.25, 1.1), '#232a33', g, bevel=0.07)
    for sx in (-1, 1):
        for sy in (-1.45, 1.45):
            cyl('carwh', 0.34, 0.22, (sx * 0.85, sy, 0.34), '#131315', g, rot=(0, math.pi / 2, 0), verts=12)
    return g

def _hall(x, y, w, d, h, col, roof):
    box('hall', (w, d, h), (x, y, h / 2), col)
    box('hallr', (w + 1.2, d + 1.2, 0.35), (x, y, h + 0.18), roof)
    box('halld', (3.2, 0.15, 2.6), (x - w / 4, y - d / 2 - 0.05, 1.3), '#3a3630')
    for wx in (-w / 3, 0, w / 3):
        box('hallw', (3.6, 0.12, 1.6), (x + wx, y - d / 2 - 0.04, h * 0.62), '#45403a')

def tree(x, y, s=1.0, col='#3e6a3a'):
    cyl('trunk', 0.14 * s, 2.2 * s, (x, y, 1.1 * s), '#5a4030', verts=8)
    sphere('canopy', (1.5 * s, 1.5 * s, 1.3 * s), (x, y, 2.9 * s), col, seg=10, ring=7)
    sphere('canopy2', (1.0 * s, 1.0 * s, 0.9 * s), (x + 0.8 * s, y + 0.3 * s, 2.3 * s), col, seg=9, ring=6)

# ------------------------------------------------------------------ the set
def _flag(x, y, z0):
    """US flag panel flying +X from its pole, canton at the +X (frame-left from the
    bleacher camera) top corner so it READS correctly on screen — v1 had the canton
    at the pole end, which the behind-stage camera saw mirrored."""
    cyl('fpole', 0.03, 3.3, (x, y, z0 + 1.65), '#c8c8ce', verts=8)
    cols = ['#b22234', '#f4f4f6', '#b22234', '#f4f4f6', '#b22234']
    for k, c in enumerate(cols):
        box('flagst', (1.05, 0.03, 0.156), (x + 0.55, y, z0 + 3.22 - k * 0.156), c)
    box('flagcan', (0.44, 0.035, 0.32), (x + 0.845, y, z0 + 3.06), '#3c3b6e')

def rally_grounds():
    box('ground', (500, 500, 0.2), (0, 0, -0.1), '#86a860', img='nat_grass.png', tile=7.0)
    box('apron', (76, 30, 0.05), (0, -17, 0.025), '#b9bdc2', img='l_asphalt.png', tile=3.0)
    box('gravel', (26, 15, 0.04), (0, 0, 0.02), '#8a857c')
    # ---- stage
    box('deck', (18, 8, DECK), (0, 0, DECK / 2), '#3a3f46')
    box('decktop', (18, 8, 0.06), (0, 0, DECK + 0.03), '#4a5058')
    box('skirt', (18, 0.12, 0.95), (0, -4.03, 0.58), '#ffffff', img='t_banner.png')
    for sx in (-8.6, 8.6): box('truss', (0.18, 0.18, 5.2), (sx, 2.8, DECK + 2.6), '#6a7076')
    box('trussbar', (17.4, 0.18, 0.18), (0, 2.8, DECK + 5.2), '#6a7076')
    for fx in (-7.6, -5.2, 5.2, 7.6): _flag(fx, 2.9, DECK)
    # podium + mics + seal
    px, py = PODIUM_XY
    box('podium', (0.62, 0.34, 1.32), (px, py, DECK + 0.66), '#141c2c')
    box('podtop', (0.62, 0.42, 0.07), (px, py + 0.02, DECK + 1.34), '#1c2940', rot=(0.3, 0, 0))
    cyl('mic', 0.012, 0.42, (px - 0.12, py + 0.2, DECK + 1.49), '#0c0c0e', rot=(0.8, 0, 0), verts=6)
    cyl('mic2', 0.012, 0.42, (px + 0.12, py + 0.2, DECK + 1.49), '#0c0c0e', rot=(0.8, 0, 0), verts=6)
    sphere('seal', (0.09, 0.02, 0.09), (px, py - 0.18, DECK + 0.82), '#d8b040', seg=12, ring=8, emit=0.5)
    # teleprompters
    for tx in (0.0, 1.7):
        cyl('tpstand', 0.02, 1.0, (tx, -1.3, DECK + 0.5), '#2a2a2e', verts=6)
        box('tpglass', (0.55, 0.04, 0.75), (tx, -1.3, DECK + 1.18), '#aebfd0', rot=(-0.5, 0, 0), emit=0.25)
    # chart screen swung ~27 deg toward the bleachers so its FACE (not the black back)
    # reads from the POV seat; abstract bars only, no text
    box('scrframe', (5.6, 0.22, 3.5), (-6.2, -0.6, DECK + 1.95), '#101216', rot=(0, 0, -0.47))
    box('scrface', (5.2, 0.06, 3.1), (-6.14, -0.48, DECK + 1.95), '#ffffff', img='t_chart.png', rot=(0, 0, -0.47))
    box('scrleg', (0.14, 0.14, 1.25), (-8.2, -1.65, DECK + 0.62), '#2a2a2e')
    box('scrleg', (0.14, 0.14, 1.25), (-4.2, 0.45, DECK + 0.62), '#2a2a2e')
    # ---- bleachers behind the stage (8 rows)
    for k in range(8):
        box('bleacher', (26, 1.15, 0.5), (0, ROWY(k), 0.25 + 0.48 * k), '#878d94')
        box('bleachedge', (26, 1.15, 0.05), (0, ROWY(k), ROWTOP(k) + 0.025), '#6d7278')
    for k in (2, 3, 4):   # front rails (row 3's is YOUR grip rail)
        for px_ in range(-12, 13, 3):
            cyl('railpost', 0.03, 1.05, (px_, ROWY(k) - 0.52, ROWTOP(k) + 0.52), '#c8ccd0', verts=6)
        box('rail', (26, 0.07, 0.07), (0, ROWY(k) - 0.52, ROWTOP(k) + 1.05), '#d5d9dd')
    box('backfence', (26, 0.06, 1.1), (0, ROWY(7) + 1.3, ROWTOP(7) + 0.4), '#7a7f85')
    # ---- crowd barrier in front of the stage
    for px_ in range(-15, 16, 3):
        cyl('barpost', 0.035, 1.1, (px_, -7, 0.55), '#b9bec4', verts=6)
    box('barrail', (30, 0.05, 0.05), (0, -7, 1.05), '#c9ced3')
    box('barrail', (30, 0.05, 0.05), (0, -7, 0.6), '#c9ced3')
    # ---- SUV at stage right
    g = empty('suv'); g.location = (11.8, -1.0, 0); g.rotation_euler = (0, 0, -0.15)
    box('suvbody', (2.05, 5.0, 1.35), (0, 0, 1.0), '#0b0b0d', g, bevel=0.12)
    box('suvcab', (1.9, 2.9, 0.6), (0, -0.3, 1.92), '#101216', g, bevel=0.08)
    box('suvwin', (1.94, 2.7, 0.46), (0, -0.3, 1.95), '#2c3a48', g)
    for sx in (-1, 1):
        for sy in (-1.7, 1.7):
            cyl('suvwh', 0.42, 0.24, (sx * 1.02, sy, 0.42), '#131315', g, rot=(0, math.pi / 2, 0), verts=14)
    DYN_SUV = g
    # ---- press riser
    box('riser', (6, 3, 1.6), (24, -24, 0.8), '#5a6068')
    box('riserrail', (6, 0.06, 0.9), (24, -22.6, 2.05), '#3c4046')
    for cx_ in (22.6, 25.4):
        box('cambox', (0.5, 0.7, 0.45), (cx_, -24.3, 1.85), '#14161a')
        cyl('tripod', 0.03, 1.1, (cx_, -24.3, 1.05), '#1c1e22', verts=6)
    # ---- light towers
    for tx, ty in TOWER_POS:
        cyl('ltpole', 0.09, 8.5, (tx, ty, 4.25), '#4a4e54', verts=8)
        box('lthead', (1.5, 0.3, 0.5), (tx, ty, 8.55), '#2c2f33')
        for lx in (-0.5, 0, 0.5):
            sphere('ltlamp', (0.13, 0.1, 0.13), (tx + lx, ty - 0.2, 8.5), '#e8e4da', seg=8, ring=5, emit=0.5)
    # ---- AGR building, far front-left (wide shots only)
    box('agr', (55, 22, 11), (-48, -150, 5.5), '#7d6f5c')
    box('agrroof', (57, 24, 0.5), (-48, -150, 11.25), '#5d5348')
    for wx in range(-24, 25, 8):
        box('agrwin', (4.5, 0.1, 2.2), (-48 + wx, -138.9, 7.5), '#3a3630')
    cyl('silo', 3.0, 14, (-80, -148, 7), '#9aa0a4', verts=16)
    sphere('silocap', (3.0, 3.0, 1.6), (-80, -148, 14.2), '#878d91', seg=14, ring=7)
    # ---- countersniper barn, mid-field right
    box('barn', (11, 7, 5.5), (20, -58, 2.75), '#6e4a38')
    box('barnroof', (12, 4.6, 0.25), (20, -59.9, 6.6), '#4e3428', rot=(0.62, 0, 0))
    box('barnroof', (12, 4.6, 0.25), (20, -56.1, 6.6), '#4e3428', rot=(-0.62, 0, 0))
    # ---- fair buildings behind the bleachers + trees
    box('fair1', (16, 6, 4.2), (-20, 32, 2.1), '#8a4a3a')
    box('fair1r', (17, 7, 0.3), (-20, 32, 4.5), '#5d3428', rot=(0, 0, 0))
    box('fair2', (13, 5, 3.6), (22, 34, 1.8), '#a08a6a')
    box('fair2r', (14, 6, 0.3), (22, 34, 3.9), '#6a5a44')
    for tx, ty, ts in ((-38, 18, 1.3), (36, 14, 1.1), (-44, -18, 1.4), (42, -30, 1.2), (-34, -52, 1.5),
                       (48, -64, 1.3), (-58, -84, 1.6), (58, -96, 1.4), (-16, 44, 1.2), (14, 46, 1.35)):
        tree(tx, ty, ts)
    # ---- pass 2 (Dillon: "more buildings, more detail — it's a rally"): fairground depth
    # vendor tents along the far side of the field
    for i, tx in enumerate((-27, -18, -9, 0, 9, 18, 27)):
        _tent(tx, -46, ['#b22234', '#f4f4f6', '#1b2a4a'][i % 3])
    # exhibition halls filling the mid-vista + behind the bleachers
    _hall(-52, -95, 34, 14, 7, '#9a8a72', '#6a5a44')
    _hall(44, -105, 30, 12, 6.5, '#8a7a64', '#5d4f3c')
    _hall(-36, 40, 20, 8, 5, '#8a4a3a', '#5d3428')
    _hall(38, 44, 24, 9, 5.5, '#a08a6a', '#6a5a44')
    # expanded AGR complex: second + third plant buildings, extra silos
    box('agr2', (48, 18, 9), (-100, -118, 4.5), '#84755f', rot=(0, 0, 0.15))
    box('agr2r', (50, 20, 0.5), (-100, -118, 9.25), '#5d5348', rot=(0, 0, 0.15))
    box('agr3', (52, 20, 10), (26, -165, 5), '#7d6f5c')
    box('agr3r', (54, 22, 0.5), (26, -165, 10.25), '#5d5348')
    cyl('silo2', 2.6, 12, (-118, -140, 6), '#9aa0a4', verts=14)
    cyl('silo3', 2.6, 12, (58, -150, 6), '#9aa0a4', verts=14)
    # parked-vehicle lots on both flanks + pickups by the barn
    _car(35.5, -26, 0.3, '#7a2020'); _car(40, -26.5, 0.25, '#2a4a7a'); _car(36, -31.5, 0.35, '#c8c0b0')
    _car(40.5, -32, 0.3, '#3a3f46')
    _car(-36, -22, -0.25, '#2a2a38'); _car(-40.5, -22.5, -0.3, '#a8845c'); _car(-36.5, -27.5, -0.2, '#7a2020')
    _car(-41, -28, -0.28, '#4a5058'); _car(14, -52.5, 1.35, '#c8c0b0'); _car(27, -52.5, 1.5, '#3a3f46')
    # perimeter fences down both sides of the field
    for sx in (-33, 33):
        for pz in range(0, 9):
            cyl('fpost', 0.035, 1.05, (sx, -8 - pz * 4.25, 0.52), '#9aa0a4', verts=6)
        box('frail', (0.05, 34.5, 0.05), (sx, -25, 0.98), '#b9bec4')
        box('frail', (0.05, 34.5, 0.05), (sx, -25, 0.55), '#b9bec4')
    # a second small grandstand, front-right, plus more tree lines
    for j in range(4):
        box('gstep', (10, 1.05, 0.45), (46, -34 + 1.05 * j, 0.22 + 0.45 * j), '#878d94')
    box('grail', (10, 0.06, 0.06), (46, -34 - 0.55, 1.05), '#d5d9dd')
    for tx, ty, ts in ((-64, -40, 1.5), (66, -48, 1.45), (-72, -70, 1.6), (74, -78, 1.5), (-46, -108, 1.4),
                       (62, -122, 1.55), (-88, -100, 1.5), (90, -110, 1.4), (-26, 58, 1.3), (30, 60, 1.45),
                       (-56, 30, 1.25), (58, 26, 1.35), (-14, -58, 1.2), (16, -62, 1.25)):
        tree(tx, ty, ts)
    return DYN_SUV
