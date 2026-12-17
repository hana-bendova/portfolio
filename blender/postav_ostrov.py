# Postaví ostrůvek a 8 objektů pro portfolio.
# Blender: Scripting → Open → tenhle soubor → Run Script (nebo Alt+P).
# Smaže všechno, co je ve scéně, takže ho spouštěj v novém souboru.
#
# Vychází z tvého ostrůvku se stromem (SOURCE): bere z něj strom, trsy trávy,
# plátky, jezírko, materiály a světlo. Tvůj soubor se nemění, jen se z něj kopíruje.

import bpy
import bmesh
from math import radians, sqrt, sin, cos, pi, atan2
from mathutils import Vector, Euler, Matrix
import os

# ---------- nastavení ----------

RES_X, RES_Y = 2400, 1728          # stejný poměr jako ostrov na webu (1000 × 720)
ISLAND = 10.0                       # hrana ostrova v metrech
OBJECT_SCALE = 1.0                  # zvětšení/zmenšení všech objektů naráz

SOURCE = '~/Documents/portfolio/blender/zdroje/Untitled.blend'   # tvůj ostrůvek se stromem
HDRI = '~/Downloads/lakeside_sunrise_4k.exr'  # nebe, kterým je tvůj ostrůvek nasvícený
HDRI_STRENGTH = 0.35                # síla nebe (u tebe 1.0); míň = kratší a slabší stíny od slunce
EXPOSURE = 0.0                      # jas celého obrázku (u tebe -0.43)
SOURCE_GROUND = 0.46                # výška trávy v tvém souboru
K = 2.6                             # zvětšení tvých tvarů (strom, tráva, plátky, jezírko)
LOTUS_SOURCE = '~/Documents/portfolio/blender/zdroje/lekniny.blend'      # tvoje lekníny
LOTUS_GROUND = 1.16                 # výška trávy v souboru s leknínami
LOTUS_CAMERA = (8.65, -32.32)       # kde stojí kamera v souboru s leknínami
LOTUS_SCALE = 0.17                  # zmenšení leknínů (u tebe jsou přes 12 m vysoké)
# rostliny: (části, pozice od středu objektu [doprava, dozadu], pootočení)
PETALS_BIG = tuple(f'Plane.{i:03d}' for i in range(1, 11))
PETALS_SMALL = tuple(f'Plane.{i:03d}' for i in range(11, 21))
LOTUS_LAYOUT = [
    (('Vert', 'Sphere', 'Plane.035', 'Plane.036') + PETALS_BIG, (-0.3, -0.1), 0.0),   # velký květ
    (('Vert.004', 'Sphere.001') + PETALS_SMALL, (0.1, -0.75), 0.0),                # malý květ
    (('Vert.005', 'Circle.008'), (0.3, 0.45), 0.0),                                  # vysoký list
    (('Vert.003', 'Circle.007'), (-0.9, -0.7), 0.0),                                # nízký list
]
GRASS_T, SOIL_T = 0.56, 1.0        # tloušťka trávy a hlíny (jako u tebe, jen větší)
TUFTS, PETALS = 30, 24              # kolik trsů trávy a plátků rozházet

# tvoje materiály → názvy, které používá zbytek skriptu
SOURCE_MATS = {
    'Grass': 'trava', 'Dirt': 'hlina', 'trunk': 'drevo', 'pink': 'ruzova',
    'Material.002': 'listy', 'Material.005': 'modra', 'pettals.001': 'platky',
}

PALETTE = {
    'drevo_tm': ('#9C6534', 0.5),
    'drevo_sv': ('#F0B77A', 0.45),
    'kov':      ('#4A4440', 0.35),
    'ruzova_tm':('#D9688F', 0.0),
    'zluta':    ('#F7D977', 0.1),
    'levandule':('#C9B5F0', 0.1),
    'jantar':   ('#E09A3C', 0.0),
    'cerna':    ('#2A2418', 0.4),
    'bila':     ('#FFF8F0', 0.2),
    'paska':    ('#F6E7A8', 0.6),
    'podlozka': ('#E6E6E6', 0.5),
    'tabule':   ('#4F6F5F', 0.75),
}

# pozice objektů ve stejných souřadnicích jako web (ostrov 1000 × 720, střed 500, 380)
POSITIONS = {
    'story':   (470, 300),
    'zahrada': (730, 335),
    'soucek':  (615, 472),
    'zsv':     (262, 345),
    'umch':    (505, 425),
    'mup':     (418, 505),
    'kontakt': (298, 445),
}
POND = (775, 380)

# ---------- pomocné funkce ----------

def hex_to_linear(h):
    h = h.lstrip('#')
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb) + (1.0,)

MATS = {}

def mat(name):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    if name == 'sklo':
        b.inputs['Base Color'].default_value = (1, 1, 1, 1)
        b.inputs['Roughness'].default_value = 0.03
        b.inputs['Transmission Weight'].default_value = 1.0
        b.inputs['IOR'].default_value = 1.45
    else:
        hex_color, rough = PALETTE[name]
        b.inputs['Base Color'].default_value = hex_to_linear(hex_color)
        b.inputs['Roughness'].default_value = rough
        if name == 'jantar':
            b.inputs['Transmission Weight'].default_value = 0.6
        if name == 'kov':
            b.inputs['Metallic'].default_value = 0.8
    MATS[name] = m
    return m

def web_to_world(px, py):
    """Pozice z webu (1000 × 720) na souřadnice ostrova v Blenderu."""
    half_diag = ISLAND / 2 * sqrt(2)
    u = (px - 500) / 400 * half_diag
    v = -(py - 380) / 200 * half_diag
    return Vector(((u - v) / sqrt(2), (u + v) / sqrt(2), 0))

def collection(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c

def place(obj, coll, material=None, smooth=True, subsurf=2, bevel=0.0):
    for c in obj.users_collection:
        c.objects.unlink(obj)
    coll.objects.link(obj)
    if material:
        obj.data.materials.clear()
        obj.data.materials.append(mat(material))
    if bevel:
        m = obj.modifiers.new('Bevel', 'BEVEL')
        m.width = bevel
        m.segments = 4
        m.limit_method = 'ANGLE'
    if subsurf:
        m = obj.modifiers.new('Subsurf', 'SUBSURF')
        m.levels = subsurf
        m.render_levels = subsurf
    if smooth and obj.type == 'MESH':
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj

def last():
    return bpy.context.active_object

def sphere(loc, r, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=32, ring_count=16)
    o = last(); o.scale = scale
    return o

def cyl(loc, r, depth, verts=32, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, vertices=verts, rotation=rot)
    return last()

def cone(loc, r1, r2, depth, verts=32, rot=(0, 0, 0), fill='NGON'):
    bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=r2, depth=depth, location=loc, vertices=verts, rotation=rot, end_fill_type=fill)
    return last()

def cube(loc, size, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = last(); o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)   # zaoblení pak sedí na všech stranách
    return o

def rod(a, b, r):
    a, b = Vector(a), Vector(b)
    d = b - a
    o = cyl((a + b) / 2, r, d.length, verts=16)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    return o

def text(body, loc, size, rot):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    o = last()
    o.data.body = body
    o.data.size = size
    o.data.extrude = 0.06
    o.data.bevel_depth = 0.015
    font = '/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf'
    if os.path.exists(font):
        o.data.font = bpy.data.fonts.load(font, check_existing=True)
    o.data.align_x = 'CENTER'
    o.data.align_y = 'CENTER'
    return o

FACE = radians(45)                       # natočení „čelem ke kameře“
FRONT = Vector((sin(FACE), -cos(FACE), 0))  # směr ke kameře po zemi

def group(name, build):
    """Postaví objekt v kolekci a posune ho na jeho místo na ostrově."""
    coll = collection(name)
    root = bpy.data.objects.new(name, None)
    coll.objects.link(root)
    before = set(bpy.data.objects)
    build(coll)
    for o in set(bpy.data.objects) - before:
        if o.parent is None and o is not root:
            o.parent = root
    root.location = web_to_world(*POSITIONS[name])
    root.scale = (OBJECT_SCALE,) * 3
    return root

# ---------- úklid ----------

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
for m in list(bpy.data.materials):
    bpy.data.materials.remove(m)

# ---------- tvůj ostrůvek: materiály a tvary ----------

src_path = os.path.expanduser(SOURCE)
if not os.path.exists(src_path):
    raise SystemExit(f'Nenašla jsem {SOURCE}. Uprav cestu v SOURCE nahoře ve skriptu.')
with bpy.data.libraries.load(src_path, link=False) as (src, dst):
    dst.objects = list(src.objects)
    dst.materials = list(src.materials)
    dst.worlds = list(src.worlds)
SRC_OBJECTS = [o for o in dst.objects if o is not None]
for m in dst.materials:
    if m and m.name in SOURCE_MATS:
        MATS[SOURCE_MATS[m.name]] = m
for name, m in MATS.items():
    m.name = name

def src_by(material):
    return [o for o in SRC_OBJECTS if o.type == 'MESH' and o.active_material and o.active_material.name == material]

TREE = src_by('drevo') + src_by('ruzova')
TUFT_SRC = src_by('listy')
POND_SRC = src_by('modra')[0]
pond_min = Vector([min((POND_SRC.matrix_basis @ Vector(c))[i] for c in POND_SRC.bound_box) for i in range(3)])
pond_max = Vector([max((POND_SRC.matrix_basis @ Vector(c))[i] for c in POND_SRC.bound_box) for i in range(3)])
def on_pond(o):
    p = o.matrix_basis.translation
    return pond_min.x <= p.x <= pond_max.x and pond_min.y <= p.y <= pond_max.y and p.z > SOURCE_GROUND + 0.05
PETAL_SRC = [o for o in src_by('platky') + src_by('pettals') if not on_pond(o)]
POND_PETALS = [o for o in src_by('platky') + src_by('pettals') if on_pond(o)]

# tvoje lekníny ze třetího souboru (Zahrada nálad)
lotus_path = os.path.expanduser(LOTUS_SOURCE)
if not os.path.exists(lotus_path):
    raise SystemExit(f'Nenašla jsem {LOTUS_SOURCE}. Uprav cestu v LOTUS_SOURCE nahoře ve skriptu.')
lotus_names = sorted({n for plant, _, _ in LOTUS_LAYOUT for n in plant})
with bpy.data.libraries.load(lotus_path, link=False) as (src, lot):
    lot.objects = list(lotus_names)
LOTUS = dict(zip(lotus_names, lot.objects))   # názvy se při načtení můžou změnit (Plane.001 → Plane.001.001)
SRC_OBJECTS += list(LOTUS.values())
for o in LOTUS.values():
    m = o.active_material
    if m and not m.name.startswith('leknin'):
        m.name = {'Material.002': 'leknin_platky', 'Leaf': 'leknin_list'}.get(m.name, 'leknin_stred')
# natočení tak, aby lekníny byly ke kameře stejnou stranou jako u tebe
_our_view = Euler((radians(60), 0, radians(45))).to_matrix() @ Vector((0, 0, -1))
_her_view = -Vector(LOTUS_CAMERA)
LOTUS_TURN = atan2(_our_view.y, _our_view.x) - atan2(_her_view.y, _her_view.x)

def clone(o, coll, anchor, at=Vector(), turn=0.0, scale=1.0):
    """Zkopíruje tvůj tvar: anchor (bod u tebe) posadí na místo at, otočí a zvětší."""
    c = o.copy()
    coll.objects.link(c)
    c.parent = None
    c.matrix_world = (Matrix.Translation(at) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(K * scale, 4)
                      @ Matrix.Translation(-anchor) @ o.matrix_basis)
    return c

# ---------- ostrov ----------

isl = collection('island')
H = ISLAND / 2
def slab(z, thickness):
    o = cube((0, 0, z), (ISLAND, ISLAND, thickness))
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)   # ať se zaoblení nenatáhne
    return o
top = place(slab(-GRASS_T / 2, GRASS_T), isl, 'trava', subsurf=0, bevel=0.15)
top.name = 'trava'
soil = place(slab(-GRASS_T - SOIL_T / 2 + 0.02, SOIL_T), isl, 'hlina', subsurf=0, bevel=0.2)
soil.name = 'hlina'

# jezírko i s plátky na hladině
pond_anchor = Vector(((pond_min.x + pond_max.x) / 2, (pond_min.y + pond_max.y) / 2, SOURCE_GROUND))
for o in [POND_SRC] + POND_PETALS:
    clone(o, isl, pond_anchor, web_to_world(*POND), turn=FACE).name = 'jezirko' if o is POND_SRC else 'platek_na_vode'

import random
random.seed(7)
occupied = [web_to_world(*p) for p in POSITIONS.values()] + [web_to_world(*POND)]
def free_spot(margin):
    while True:
        p = Vector((random.uniform(-H + 0.5, H - 0.5), random.uniform(-H + 0.5, H - 0.5), 0))
        if all((p - q).length > margin for q in occupied):
            return p

# trsy trávy po dvou až třech, jako u tebe
n = 0
while n < TUFTS:
    spot = free_spot(1.3)
    for _ in range(random.choice((1, 2, 2, 3))):
        o = random.choice(TUFT_SRC)
        anchor = Vector((o.location.x, o.location.y, SOURCE_GROUND))
        at = spot + Vector((random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), 0))
        clone(o, isl, anchor, at, turn=random.uniform(0, 2 * pi), scale=random.uniform(0.8, 1.25)).name = f'trava_chomac_{n}'
        n += 1
for i in range(PETALS):
    o = random.choice(PETAL_SRC)
    anchor = Vector((o.location.x, o.location.y, SOURCE_GROUND))
    clone(o, isl, anchor, free_spot(1.0), turn=random.uniform(0, 2 * pi)).name = f'platek_{i}'

# stínochytač pro samostatné vrstvy: kopie trávy, která chytá jen stíny
catch = collection('catcher')
c_top = top.copy(); c_top.data = top.data.copy(); c_top.name = 'catcher_trava'
catch.objects.link(c_top)
c_top.is_shadow_catcher = True

# zem pod ostrovem jen pro stín celého ostrova
ground_c = collection('ground')
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -GRASS_T - SOIL_T))
gp = last(); gp.name = 'zem_stin'
for c in gp.users_collection: c.objects.unlink(gp)
ground_c.objects.link(gp)
gp.is_shadow_catcher = True
gp.visible_diffuse = False      # odražené světlo projde k podložce pod ním
gp.visible_glossy = False

# bílá podložka jako u tebe: kamera ji nevidí, ale odráží světlo zpátky na ostrov
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -GRASS_T - SOIL_T - 0.01))
bounce = last(); bounce.name = 'podlozka_odraz'
for c in bounce.users_collection: c.objects.unlink(bounce)
ground_c.objects.link(bounce)
catch.objects.link(bounce)
bounce.visible_camera = False
bounce.visible_shadow = False
bounce.data.materials.append(mat('podlozka'))

# ---------- objekty ----------

def build_story(c):
    # tvůj strom: kmen i korunu beru přímo z tvého souboru
    trunk = max(src_by('drevo'), key=lambda o: o.dimensions.z)
    anchor = Vector((trunk.location.x, trunk.location.y, SOURCE_GROUND))
    for o in TREE:
        clone(o, c, anchor)


RIGHT = Vector((cos(FACE), sin(FACE), 0))    # doprava z pohledu kamery

def lathe(name, profile, steps=40):
    """Rotační těleso z profilu [(poloměr, výška), …]."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in profile]
    for i in range(len(vs) - 1):
        bm.edges.new((vs[i], vs[i + 1]))
    bmesh.ops.spin(bm, geom=bm.verts[:] + bm.edges[:], cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * pi, steps=steps, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o

FR = Euler((0, 0, FACE)).to_matrix()          # místní souřadnice objektu: x doprava, −y ke kameře

def segment(name, profile, a0, a1, steps=3):
    """Kus rotačního tělesa mezi úhly a0 a a1 (jedna duška sudu)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new((r * cos(a0), r * sin(a0), z)) for r, z in profile]
    for i in range(len(vs) - 1):
        bm.edges.new((vs[i], vs[i + 1]))
    bmesh.ops.spin(bm, geom=bm.verts[:] + bm.edges[:], cent=(0, 0, 0), axis=(0, 0, 1), angle=a1 - a0, steps=steps)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o

BARREL = [(0.5, 0.0), (0.57, 0.4), (0.61, 0.8), (0.57, 1.2), (0.5, 1.6)]

def barrel_r(z):
    for (r0, z0), (r1, z1) in zip(BARREL, BARREL[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)

def build_soucek(c):
    # sud z dušek se čtyřmi kovovými obručemi
    at = -RIGHT * 0.35
    staves, gap = 20, 0.01
    for i in range(staves):
        a0 = 2 * pi * i / staves
        st = segment(f'duska_{i}', BARREL, a0 + gap / 2, a0 + 2 * pi / staves - gap / 2)
        st.location = at
        st.modifiers.new('Tloustka', 'SOLIDIFY').thickness = 0.08
        place(st, c, 'drevo' if i % 2 else 'drevo_sv', subsurf=0, bevel=0.015)
    core = lathe('sud_vnitrek', [(0, 0.02)] + [(r * 0.93, z) for r, z in BARREL[:-1]] + [(0.45, 1.45), (0, 1.45)])
    core.location = at
    place(core, c, 'drevo_tm', subsurf=1)
    for z in (0.2, 0.45, 1.15, 1.4):
        bpy.ops.mesh.primitive_torus_add(location=at + Vector((0, 0, z)), major_radius=barrel_r(z) + 0.035,
                                         minor_radius=0.05, major_segments=48)
        place(last(), c, 'kov', subsurf=1)
    place(cyl(at + Vector((0, 0, 1.5)), barrel_r(1.5) - 0.03, 0.06, verts=48), c, 'drevo_sv', subsurf=0, bevel=0.01)   # víko
    for dx in (-0.16, 0.0, 0.16):   # spáry mezi prkny víka
        place(cube(at + FR @ Vector((dx, 0, 0)) + Vector((0, 0, 1.53)), (0.015, 0.86, 0.012), rot=(0, 0, FACE)), c, 'drevo_tm', subsurf=0)
    # lahev
    at = RIGHT * 0.7 + FRONT * 0.15
    bottle = lathe('lahev', [(0, 0), (0.27, 0), (0.29, 0.1), (0.29, 1.45), (0.22, 1.65), (0.1, 1.8), (0.1, 2.2), (0, 2.2)])
    bottle.location = at
    place(bottle, c, 'jantar', subsurf=1)
    place(cyl(at + Vector((0, 0, 2.3)), 0.12, 0.22), c, 'ruzova', subsurf=1, bevel=0.03)
    place(cube(at + FRONT * 0.28 + Vector((0, 0, 0.8)), (0.36, 0.03, 0.5), rot=(0, 0, FACE)), c, 'bila', subsurf=0, bevel=0.01)

def bubble(c, center, w, h, color, sign, sign_color, tail_dir):
    d = 0.5
    place(cube(center, (w, d, h), rot=(0, 0, FACE)), c, color, subsurf=2, bevel=0.32)
    base = center + RIGHT * (w * 0.22 * tail_dir) + Vector((0, 0, -h / 2 - 0.12))
    place(cone(base, 0.0, 0.2, 0.36, verts=16, rot=(0, radians(-30 * tail_dir), FACE)), c, color, subsurf=1)
    q = text(sign, center + FRONT * (d / 2 + 0.01) + Vector((0, 0, 0.02)), h * 0.78, (radians(90), 0, FACE))
    place(q, c, sign_color, smooth=False, subsurf=0)

def build_zsv(c):
    # otázka a odpověď: dvě bubliny ve vzduchu
    bubble(c, -RIGHT * 0.4 + Vector((0, 0, 2.6)), 1.5, 1.05, 'ruzova', '?', 'bila', -1)
    bubble(c, RIGHT * 0.55 + FRONT * 0.5 + Vector((0, 0, 1.75)), 1.15, 0.85, 'bila', '!', 'ruzova_tm', 1)
    # pod nimi klíčí kytka
    place(cyl((0, 0, 0.3), 0.035, 0.6, verts=8), c, 'listy', subsurf=0)
    for s in (-1, 1):
        leaf = place(sphere(RIGHT * 0.15 * s + Vector((0, 0, 0.3)), 0.14, (1.6, 0.5, 0.35)), c, 'listy', subsurf=1)
        leaf.rotation_euler = (0, radians(-25 * s), FACE)
    place(sphere((0, 0, 0.66), 0.13, (1, 1, 1.2)), c, 'ruzova', subsurf=1)

def build_umch(c):
    # molekula rozložená do šířky, ať je z kamery vidět každá kulička
    L = lambda x, y, z: FR @ Vector((x, y, 0)) + Vector((0, 0, z))
    atoms = [(L(0, 0, 1.2), 0.5, 'ruzova'), (L(-0.85, 0.1, 1.75), 0.36, 'listy'), (L(0.85, -0.1, 1.6), 0.34, 'modra'),
             (L(0.1, 0.05, 2.2), 0.3, 'zluta'), (L(-1.1, 0.15, 2.55), 0.26, 'levandule')]
    for i, j in [(0, 1), (0, 2), (0, 3), (1, 4)]:
        place(rod(atoms[i][0], atoms[j][0], 0.08), c, 'bila', subsurf=1)
    place(rod(L(0, 0, 0), atoms[0][0], 0.08), c, 'bila', subsurf=1)
    for loc, r, m in atoms:
        place(sphere(loc, r), c, m, subsurf=1)

def build_zahrada(c):
    # tvoje lekníny: každou rostlinu (stonek + květ nebo list) beru zvlášť a sázím je blíž k sobě
    for plant, (x, y), spin in LOTUS_LAYOUT:
        parts = [LOTUS[n] for n in plant]
        stem = parts[0]
        low = min((stem.matrix_basis @ v.co for v in stem.data.vertices), key=lambda p: p.z)
        anchor = Vector((low.x, low.y, LOTUS_GROUND))
        for o in parts:
            clone(o, c, anchor, FR @ Vector((x, y, 0)), turn=LOTUS_TURN + spin, scale=LOTUS_SCALE / K)

def build_mup(c):
    # školní tabule na stojanu: odškrtnuté řádky a pruhy, kolik už kdo umí
    L = lambda x, y, z: FR @ Vector((x, y, 0)) + Vector((0, 0, z))
    turn = (0, 0, FACE)
    for x in (-0.72, 0.72):
        place(rod(L(x, 0.12, 0), L(x * 0.8, 0.06, 2.2), 0.05), c, 'drevo', subsurf=1)
    place(rod(L(0, 0.75, 0), L(0, 0.1, 2.15), 0.045), c, 'drevo', subsurf=1)
    place(cube(L(0, 0.02, 1.5), (1.86, 0.06, 1.3), rot=turn), c, 'drevo_sv', subsurf=0, bevel=0.03)
    place(cube(L(0, -0.02, 1.5), (1.66, 0.04, 1.1), rot=turn), c, 'tabule', subsurf=0, bevel=0.01)
    place(cube(L(0, -0.12, 0.88), (1.7, 0.18, 0.05), rot=turn), c, 'drevo_sv', subsurf=0, bevel=0.02)
    front = -0.05
    rows = [(1.8, 0.95, 'ruzova', True), (1.5, 0.65, 'zluta', True), (1.2, 0.3, 'listy', False)]
    for z, length, color, done in rows:
        if done:
            place(rod(L(-0.66, front, z), L(-0.58, front, z - 0.08), 0.025), c, 'bila', subsurf=0)
            place(rod(L(-0.58, front, z - 0.08), L(-0.44, front, z + 0.1), 0.025), c, 'bila', subsurf=0)
        else:
            place(rod(L(-0.66, front, z), L(-0.46, front, z), 0.025), c, 'bila', subsurf=0)
        place(rod(L(-0.3, front, z), L(-0.3 + length, front, z), 0.045), c, color, subsurf=0)

def build_kontakt(c):
    place(cyl((0, 0, 0.7), 0.1, 1.4, verts=16), c, 'drevo', subsurf=1)
    place(cube((0, 0, 1.75), (1.2, 0.8, 0.85), rot=(0, 0, FACE)), c, 'ruzova', subsurf=2, bevel=0.25)
    place(cube(FRONT * 0.41 + Vector((0, 0, 1.85)), (0.55, 0.06, 0.08), rot=(0, 0, FACE)), c, 'ruzova_tm', subsurf=0, bevel=0.02)
    side = Euler((0, 0, FACE)).to_matrix() @ Vector((0.64, 0, 0))
    place(cyl(side + Vector((0, 0, 2.0)), 0.035, 0.8, verts=8), c, 'ruzova_tm', subsurf=0)
    place(cube(side + Vector((0, 0, 2.28)) + Euler((0, 0, FACE)).to_matrix() @ Vector((0.2, 0, 0)), (0.4, 0.04, 0.26), rot=(0, 0, FACE)), c, 'zluta', subsurf=1, bevel=0.03)

for name, fn in [('story', build_story), ('soucek', build_soucek), ('zsv', build_zsv),
                 ('umch', build_umch), ('zahrada', build_zahrada), ('mup', build_mup), ('kontakt', build_kontakt)]:
    group(name, fn)

# ---------- světlo, kamera, render ----------

scene = bpy.context.scene

cam_rot = Euler((radians(60), 0, radians(45)))
bpy.ops.object.camera_add(rotation=cam_rot)
cam = last(); cam.name = 'Kamera'
view = cam_rot.to_matrix() @ Vector((0, 0, -1))

# jedno bodové světlo skoro shora, trochu zprava: krátké měkké stíny, které se nekříží
LIGHT_FROM_CAMERA = (1.2, 8.0, 4.6)         # doprava, nahoru, ke kameře
SOFTNESS = 3.0                              # kolikrát měkčí stíny než u tebe
src_light = next(o for o in SRC_OBJECTS if o.type == 'LIGHT')
size = ISLAND / 2                            # tvůj ostrůvek má hranu 2 m, tenhle ISLAND
r, u, b = LIGHT_FROM_CAMERA
rot = cam_rot.to_matrix()
bpy.ops.object.light_add(type='POINT', location=(rot @ Vector((r, u, b))) * size)
light = last(); light.name = 'Svetlo'
reach = Vector(LIGHT_FROM_CAMERA).length / Vector((3.31, 6.41, 0.66)).length   # dál než u tebe → silnější
light.data.energy = src_light.data.energy * (size * reach) ** 2
light.data.shadow_soft_size = src_light.data.shadow_soft_size * size * SOFTNESS
light.data.color = src_light.data.color

# nebe (HDRI) z tvého souboru, pootočené tak, aby svítilo ze stejné strany vůči kameře
world = next(w for w in dst.worlds if w is not None)
scene.world = world
env = next(n for n in world.node_tree.nodes if n.type == 'TEX_ENVIRONMENT')
hdri_path = os.path.expanduser(HDRI)
if not os.path.exists(hdri_path):
    raise SystemExit(f'Nenašla jsem {HDRI}. Uprav cestu v HDRI nahoře ve skriptu.')
env.image = bpy.data.images.load(hdri_path, check_existing=True)
# nebe jen jako jemné doplňkové světlo: jeho nízké slunce kreslí dlouhé pruhy stínů přes celý ostrov
next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND').inputs['Strength'].default_value = HDRI_STRENGTH
src_cam = next(o for o in SRC_OBJECTS if o.type == 'CAMERA')
src_view = src_cam.matrix_basis.to_quaternion() @ Vector((0, 0, -1))
turn = atan2(-view.y, -view.x) - atan2(-src_view.y, -src_view.x)
mapping = next(n for n in world.node_tree.nodes if n.type == 'MAPPING')
r_src = Euler(mapping.inputs['Rotation'].default_value).to_matrix()
mapping.inputs['Rotation'].default_value = (r_src @ Matrix.Rotation(-turn, 3, 'Z')).to_euler()
cam.location = -view * 40
cam.data.type = 'ORTHO'
cam.data.ortho_scale = ISLAND * sqrt(2) / 0.8
cam.data.shift_y = 0.02
cam.data.clip_end = 200
scene.camera = cam

scene.render.engine = 'CYCLES'
scene.cycles.samples = 256
scene.cycles.use_denoising = True
scene.render.resolution_x = RES_X
scene.render.resolution_y = RES_Y
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.view_settings.view_transform = 'Filmic'
scene.view_settings.exposure = EXPOSURE

# kopie z tvého souboru, které už nejsou potřeba
for o in SRC_OBJECTS:
    if o.users == 0 or not o.users_collection:
        bpy.data.objects.remove(o)

bpy.context.view_layer.layer_collection.children['catcher'].exclude = True
print('Ostrov postavený. Ulož soubor (Cmd+S) a pak spusť render_vrstvy.py.')
